"""Dünne Python-Anbindung an die C-Schnittstelle von TinyASR (include/tinyasr.h)."""
import ctypes as C
import json
import sys
from array import array

SPRACHEN = ("de", "fr")
_FEHLER_LAENGE = 512


class Erkenner:
    def __init__(self, bibliothek: str, modell: str, vad: str, threads: int):
        self._lib = lib = C.CDLL(bibliothek)
        zeiger, text, laenge = C.c_void_p, C.c_char_p, C.c_size_t

        def funktion(name, ergebnis, *argumente):
            f = getattr(lib, name)
            f.restype, f.argtypes = ergebnis, argumente

        funktion("tinyasr_load_file", zeiger, text, text, text, laenge)
        funktion("tinyasr_set_threads", None, zeiger, C.c_uint32)
        funktion("tinyasr_file_new", zeiger, zeiger, text, C.c_uint32, text, laenge)
        funktion("tinyasr_file_set_context", None, zeiger, text, text, text, C.c_float)
        funktion("tinyasr_file_push", None, zeiger, zeiger, laenge)
        funktion("tinyasr_file_finish", None, zeiger)
        funktion("tinyasr_file_next", text, zeiger)
        funktion("tinyasr_file_free", None, zeiger)

        fehler = C.create_string_buffer(_FEHLER_LAENGE)
        self._modell = lib.tinyasr_load_file(modell.encode(), vad.encode(), fehler, _FEHLER_LAENGE)
        if not self._modell:
            raise RuntimeError(f"Modell konnte nicht geladen werden: {fehler.value.decode()}")
        lib.tinyasr_set_threads(self._modell, threads)

    def erkenne(self, pcm16: bytes, sprache: str, suchbreite: int, woerter: str = "") -> str:
        """pcm16: mono, 16 kHz, 16 Bit little-endian. Nicht gleichzeitig aus mehreren Threads aufrufen."""
        werte = array("h")
        werte.frombytes(pcm16[: len(pcm16) // 2 * 2])
        if sys.byteorder == "big":
            werte.byteswap()
        if not werte:
            return ""
        ton = array("f", [w / 32768 for w in werte])

        lib = self._lib
        fehler = C.create_string_buffer(_FEHLER_LAENGE)
        lauf = lib.tinyasr_file_new(self._modell, sprache.encode(), suchbreite, fehler, _FEHLER_LAENGE)
        if not lauf:
            raise RuntimeError(f"Erkennung nicht möglich: {fehler.value.decode()}")
        try:
            if woerter:
                # Als "description": einzelne Wörter, keine zufälligen Zweierpaare wie beim "title".
                lib.tinyasr_file_set_context(lauf, None, woerter.encode(), None, 0.0)
            lib.tinyasr_file_push(lauf, ton.buffer_info()[0], len(ton))
            lib.tinyasr_file_finish(lauf)
            teile = []
            while (stueck := lib.tinyasr_file_next(lauf)) is not None:
                teile += [wort["text"] for wort in json.loads(stueck)]
            return " ".join(" ".join(teile).split())
        finally:
            lib.tinyasr_file_free(lauf)
