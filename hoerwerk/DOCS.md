# Hörwerk

Lokale Spracherkennung für die Sprachassistenten von Home Assistant, als Alternative zu Whisper oder Speech-to-Phrase. Grundlage ist TinyASR von Telegram. Nach der Installation läuft alles ohne Internet.

> Inoffizielle App: Sie stammt nicht von Telegram, dem TinyASR-Entwickler oder Home Assistant.

## Installation

### 1. App in den Store bringen

**Über GitHub:** Im App-Store oben rechts im Menü **Repositories** wählen und die Adresse des Repositorys eintragen.

**Oder lokal:** Den Ordner `hoerwerk` per Samba in die Freigabe `addons` kopieren, sodass `addons/hoerwerk/config.yaml` existiert. Danach im App-Store **Nach Updates suchen**.

### 2. Installieren und starten

1. **Hörwerk** öffnen und installieren. Das Gerät lädt dabei Quellcode und Modell herunter und übersetzt die Bibliothek selbst. Das dauert einige Minuten, bitte nicht abbrechen.
2. App starten. Im Protokoll muss `Bereit auf Port 10300` stehen.

### 3. Mit dem Sprachassistenten verbinden

1. Unter **Einstellungen → Geräte & Dienste** den gefundenen Wyoming-Dienst hinzufügen.
2. Unter **Einstellungen → Sprachassistenten** einen Assistenten öffnen und bei **Sprache-zu-Text** `Hörwerk` wählen.
3. Einen Satz sprechen. Der erkannte Text steht im Protokoll der App.

Tipp: Zuerst einen zweiten Assistenten zum Testen anlegen, dann bleibt der bisherige unverändert.

## Optionen

| Option | Bedeutung |
| --- | --- |
| Sprache | `de` oder `fr`, falls Home Assistant keine passende Sprache mitschickt |
| Suchbreite | 4 = Standard, 1 = am schnellsten, höher = etwas genauer und langsamer |
| Eigene Wörter | Namen, die das Modell bevorzugen soll, z. B. `Denon` oder `Poolpumpe`. Es zählen höchstens 32 Wörter. |
| Korrekturen | Feste Ersetzungen ganzer Wörter: `Rolladen=Rollladen` |
| Satzzeichen am Ende entfernen | Entfernt `.`, `!` und `?` am Satzende |
| Erkannte Texte protokollieren | Schreibt jeden erkannten Text ins Protokoll |

Nach einer Änderung die App neu starten.

## Schreibweise der Ergebnisse

TinyASR schreibt Zahlen als Ziffern: „fünfzig Prozent“ wird `50%`, „fünfzehn Uhr dreißig“ wird `15:30 Uhr`. Eigene Satzvorlagen müssen das berücksichtigen, z. B. `{wert}[ ](%|Prozent)`.

## Hilfe bei Problemen

| Problem | Lösung |
| --- | --- |
| App erscheint nicht im Store | **Nach Updates suchen** und die Seite neu laden. Bei lokaler Installation prüfen, ob die `config.yaml` direkt im Ordner `hoerwerk` liegt. |
| Installation bricht ab | Internetverbindung und freien Speicherplatz prüfen, dann erneut versuchen. Die Ursache steht im Protokoll des Supervisors. |
| Wyoming-Dienst wird nicht gefunden | App neu starten. Sonst die Integration **Wyoming Protocol** von Hand hinzufügen: in den Optionen der App unter Netzwerk den Port 10300 freigeben, dann als Host die IP-Adresse von Home Assistant und als Port 10300 eintragen. |
| Ein Name wird falsch verstanden | Den Namen bei **Eigene Wörter** eintragen. Hilft das nicht, eine **Korrektur** anlegen. |
| Text stimmt, aber es passiert nichts | Die Satzvorlage passt nicht, oft wegen Ziffern (siehe oben). |
| Ergebnis ist leer | Es wurde keine Sprache erkannt. Mikrofon und Lautstärke prüfen. |

## Datenschutz

Die Sprache wird nur auf dem eigenen Gerät verarbeitet. Erkannte Sätze stehen im Protokoll der App. Vor dem Weitergeben eines Protokolls Privates entfernen oder **Erkannte Texte protokollieren** abschalten.

## Lizenz

TinyASR und das Modell stehen unter der Apache-Lizenz 2.0 (Telegram / Dmytro Karaush, https://github.com/dkaraush/tinyasr), Silero VAD unter MIT.
