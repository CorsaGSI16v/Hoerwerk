![Hörwerk](hoerwerk/logo.png)

# Hörwerk für Home Assistant

Lokale Spracherkennung (Deutsch und Französisch) für die Sprachassistenten von Home Assistant, als Alternative zu Whisper. Grundlage ist [TinyASR](https://github.com/dkaraush/tinyasr) von Telegram, angebunden über das Wyoming-Protokoll.

> **Inoffizielles Projekt.** Diese App stammt nicht von Telegram, dem TinyASR-Entwickler oder Home Assistant und wird von ihnen nicht unterstützt.

## Voraussetzungen

- Home Assistant OS mit App-Store (früher Add-on-Store)
- 64-Bit-System: Raspberry Pi mit 64-Bit-System (`aarch64`) oder PC (`amd64`)
- Internet während der Installation, danach nicht mehr
- Ein eingerichteter Sprachassistent

## Installation

1. **Einstellungen → Apps → App-Store** öffnen, oben rechts im Menü **Repositories** wählen und die Adresse dieses GitHub-Repositorys eintragen.
2. **Hörwerk** installieren und starten.
3. Den gefundenen Wyoming-Dienst hinzufügen und im Sprachassistenten auswählen.

Ausführliche Anleitung, Optionen und Hilfe bei Problemen: [hoerwerk/DOCS.md](hoerwerk/DOCS.md)

## Datenschutz

Die Sprache wird nur auf dem eigenen Gerät verarbeitet. Erkannte Sätze stehen im Protokoll der App, das lässt sich in den Optionen abschalten. **Protokolle vor dem Veröffentlichen, z. B. in einem Issue, auf Privates prüfen.**

## Lizenz

Der Code dieses Repositorys steht unter der [Apache-Lizenz 2.0](LICENSE). Bei der Installation werden geladen:

- [TinyASR](https://github.com/dkaraush/tinyasr) samt Modell: Apache-Lizenz 2.0
- [Silero VAD](https://github.com/snakers4/silero-vad): MIT-Lizenz
- [Wyoming](https://github.com/OHF-Voice/wyoming): MIT-Lizenz
