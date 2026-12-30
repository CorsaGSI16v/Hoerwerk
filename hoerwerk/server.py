"""Wyoming-Server: macht TinyASR in Home Assistant als Sprache-zu-Text-Dienst verfügbar."""
import asyncio
import json
import logging
import os
import re
import socket
import time
import urllib.request
from functools import partial
from pathlib import Path

from wyoming.asr import Transcribe, Transcript
from wyoming.audio import AudioChunk, AudioChunkConverter, AudioStart, AudioStop
from wyoming.error import Error
from wyoming.event import Event
from wyoming.info import AsrModel, AsrProgram, Attribution, Describe, Info
from wyoming.server import AsyncEventHandler, AsyncServer

from erkenner import SPRACHEN, Erkenner

LOG = logging.getLogger("hoerwerk")
PORT = 10300
MAX_SEKUNDEN = 120
MAX_BYTES = MAX_SEKUNDEN * 16000 * 2
STANDARD = {
    "sprache": "de",
    "suchbreite": 4,
    "eigene_woerter": [],
    "korrekturen": [],
    "satzzeichen_entfernen": True,
    "texte_protokollieren": True,
}


def lade_optionen(pfad: Path) -> dict:
    optionen = dict(STANDARD)
    if pfad.exists():
        optionen.update(json.loads(pfad.read_text(encoding="utf-8")))
    return optionen


def baue_nachbearbeitung(optionen: dict):
    regeln = []
    for eintrag in optionen["korrekturen"]:
        falsch, _, richtig = eintrag.partition("=")
        if falsch.strip():
            muster = re.compile(rf"(?<!\w){re.escape(falsch.strip())}(?!\w)", re.IGNORECASE)
            regeln.append((muster, richtig.strip()))

    def nachbearbeiten(text: str) -> str:
        for muster, richtig in regeln:
            text = muster.sub(lambda _: richtig, text)
        text = " ".join(text.split())
        if optionen["satzzeichen_entfernen"]:
            text = text.rstrip(" .!?…")
        return text

    return nachbearbeiten


def baue_info() -> Info:
    quelle = Attribution(name="Telegram / Dmytro Karaush", url="https://github.com/dkaraush/tinyasr")
    return Info(
        asr=[
            AsrProgram(
                name="Hörwerk",
                description="Hörwerk (TinyASR)",
                attribution=quelle,
                installed=True,
                version="1.0.0",
                models=[
                    AsrModel(
                        name="fr-de",
                        description="TinyASR Deutsch/Französisch",
                        attribution=quelle,
                        installed=True,
                        version="1.0.0",
                        languages=list(SPRACHEN),
                    )
                ],
            )
        ]
    )


class Verbindung(AsyncEventHandler):
    def __init__(self, erkenner, optionen, sperre, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.erkenner = erkenner
        self.optionen = optionen
        self.sperre = sperre
        self.nachbearbeiten = baue_nachbearbeitung(optionen)
        self.sprache = optionen["sprache"]
        self._neu()

    def _neu(self):
        self.ton = bytearray()
        self.wandler = AudioChunkConverter(rate=16000, width=2, channels=1)

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(baue_info().event())
        elif Transcribe.is_type(event.type):
            gewuenscht = re.split("[-_]", (Transcribe.from_event(event).language or "").lower())[0]
            self.sprache = gewuenscht if gewuenscht in SPRACHEN else self.optionen["sprache"]
        elif AudioStart.is_type(event.type):
            self._neu()
        elif AudioChunk.is_type(event.type):
            if len(self.ton) < MAX_BYTES:
                self.ton += self.wandler.convert(AudioChunk.from_event(event)).audio
        elif AudioStop.is_type(event.type):
            await self._auswerten()
            return False
        return True

    async def _auswerten(self):
        o = self.optionen
        try:
            async with self.sperre:
                start = time.monotonic()
                roh = await asyncio.to_thread(
                    self.erkenner.erkenne,
                    bytes(self.ton),
                    self.sprache,
                    o["suchbreite"],
                    " ".join(o["eigene_woerter"]),
                )
                dauer = time.monotonic() - start
        except Exception as fehler:
            LOG.exception("Erkennung fehlgeschlagen")
            await self.write_event(Error(text=str(fehler), code="hoerwerk").event())
            return
        text = self.nachbearbeiten(roh)
        if o["texte_protokollieren"]:
            LOG.info("%.1f s Ton in %.0f ms: %r", len(self.ton) / 32000, dauer * 1000, text)
        await self.write_event(Transcript(text=text, language=self.sprache).event())


def melde_bei_home_assistant():
    """Meldet den Dienst beim Supervisor, damit Home Assistant ihn von selbst findet."""
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        LOG.info("Kein Supervisor gefunden, automatische Erkennung entfällt")
        return
    daten = {"service": "wyoming", "config": {"uri": f"tcp://{socket.gethostname()}:{PORT}"}}
    anfrage = urllib.request.Request(
        "http://supervisor/discovery",
        data=json.dumps(daten).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(anfrage, timeout=10):
            LOG.info("Bei Home Assistant angemeldet")
    except OSError as fehler:
        LOG.warning("Anmeldung bei Home Assistant fehlgeschlagen: %s", fehler)


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ordner = Path(os.environ.get("TINYASR_ORDNER", "/app"))
    optionen = lade_optionen(Path(os.environ.get("TINYASR_OPTIONEN", "/data/options.json")))
    threads = min(4, os.cpu_count() or 1)

    start = time.monotonic()
    erkenner = Erkenner(
        str(ordner / "libtinyasr.so"),
        str(ordner / "models/fr-de.tzf"),
        str(ordner / "models/silero_vad.onnx"),
        threads,
    )
    LOG.info("Modell geladen in %.1f s (%d Threads)", time.monotonic() - start, threads)
    if len(" ".join(optionen["eigene_woerter"]).split()) > 32:
        LOG.warning("Mehr als 32 eigene Wörter: TinyASR verwendet nur die 32 seltensten")

    server = AsyncServer.from_uri(f"tcp://0.0.0.0:{PORT}")
    await server.start(partial(Verbindung, erkenner, optionen, asyncio.Lock()))
    LOG.info("Bereit auf Port %d", PORT)
    await asyncio.to_thread(melde_bei_home_assistant)
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
