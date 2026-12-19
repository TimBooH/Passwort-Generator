# PasswortGenerator

**Sprache / Language:** **Deutsch** | [English](README.en.md)

**Sichere Passwörter und Passphrasen für Windows und Linux – mit einem einheitlichen Ocean-Glass-Design.**

[![Release](https://img.shields.io/github/v/release/TimBooH/Passwort-Generator?label=Version)](https://github.com/TimBooH/Passwort-Generator/releases/latest)
[![Linux](https://img.shields.io/github/actions/workflow/status/TimBooH/Passwort-Generator/build-and-release.yml?label=Linux)](https://github.com/TimBooH/Passwort-Generator/actions/workflows/build-and-release.yml)
[![Windows](https://img.shields.io/github/actions/workflow/status/TimBooH/Passwort-Generator/build-windows.yml?label=Windows)](https://github.com/TimBooH/Passwort-Generator/actions/workflows/build-windows.yml)

## Download

| Windows 10/11 (64-Bit) | Linux (x86_64, z. B. CachyOS) |
| --- | --- |
| [**Windows-Installer (.exe)**](https://github.com/TimBooH/Passwort-Generator/releases/latest/download/PasswortGenerator-Setup-x64.exe) | [**Linux-AppImage**](https://github.com/TimBooH/Passwort-Generator/releases/latest/download/PasswortGenerator-x86_64.AppImage) |

[Alle Versionen und Installationsskripte](https://github.com/TimBooH/Passwort-Generator/releases/latest)

## Vorschau

![Original-Screenshot des PasswortGenerators unter Linux mit Glass-Design](assets/screenshots/passwort-generator-live.png)

*Originalaufnahme der laufenden Linux-Version (Qt/PySide6) im neuen Ocean-Glass-Standarddesign. Das angezeigte Passwort wurde nur für die Vorschau zufällig generiert.*

## Funktionen

- **Passwörter:** 8–128 Zeichen, Profile und erweiterte Regeln für Mindestzahlen, Sonderzeichen und ausgeschlossene Zeichen.
- **Passphrasen:** 4–10 Wörter, deutsche oder englische Wortlisten unabhängig von der Programmsprache, Trennzeichen und optionale zweistellige Zufallszahl.
- **Standarddesign Ocean Glass:** Blau-cyanfarbene Navigation, gläserne Kacheln für **Optionen** und **Passwortlänge**, kleine Ein-/Aus-Switches statt Häkchen, ein durchgehender Generieren-Button und ein fließender blauer Hintergrund. Das Design ist fest vorgegeben; eine Erscheinungsbild- oder Hintergrundauswahl gibt es nicht mehr. Mitgelieferte Schrift und gezeichnete Icons sorgen unter Linux und Windows für eine einheitliche Darstellung.
- **Sprache:** Eigene Glaskachel **„Sprache“** in den Einstellungen; Deutsch/Englisch gilt weiterhin für das ganze Programm und wird gespeichert.
- **Updates** · Ab v0.26.0 prüft der integrierte Updater SHA-256 und ein mit Sigstore signiertes Manifest für Kanal, Version, Dateiname, Größe und Prüfsumme. Nur der zugehörige GitHub-Actions-Workflow auf dem richtigen Branch wird akzeptiert. Ältere unsignierte Releases wie Stable v0.23.0 müssen separat installiert werden. Die lokale AppImage-Sicherung bleibt erhalten.
- **Sicherheitsprofile** · Öffne Einstellungen → Sicherheitsprofile. Standard, Hoch und Maximal setzen 20, 32 oder 64 Zeichen und verbergen den Inhalt nach 10, 5 oder 3 Sekunden. Die Ergebnisanzeige wird nach 1, 5, 15 oder 30 Minuten geleert. Der verdeckte Sitzungsverlauf behält höchstens 20 Einträge für jeweils 15 Minuten. Bei Hoch ist er optional, bei Maximal aus.
- **Zwischenablage** · 10, 15, 30, 60 oder 120 Sekunden mit Countdown. Vorhandene Einstellungen bleiben erhalten. KDE und Windows erhalten Hinweise zum Ausschluss aus dem Verlauf. Andere Programme können diese Hinweise ignorieren.
- **Bedienung:** Tastenkombinationen (Strg+G, Strg+Umschalt+C, Strg+H, Strg+1–4), Sitzungsverlauf, grafische Anleitung und gespeicherte Fenstergröße/-position. Navigation: Passwort → Update → Einstellungen → Info.

Passwörter werden lokal mit Python `secrets` erzeugt, nicht an einen Server gesendet und nicht dauerhaft gespeichert.

## Installation

**Windows:** Installer herunterladen und starten. Die Installation erfolgt mit Administratorbestätigung unter `C:\Program Files\PasswortGenerator`. Der Installer ist nicht digital signiert; Windows SmartScreen kann eine Warnung anzeigen.

**Linux mit Menüeintrag:** `install.sh` aus dem [aktuellen Release](https://github.com/TimBooH/Passwort-Generator/releases/latest) herunterladen und im Downloadordner ausführen:

```bash
bash install.sh
```

**Linux ohne Installation:** Heruntergeladenes AppImage direkt starten:

```bash
chmod +x PasswortGenerator-x86_64.AppImage
./PasswortGenerator-x86_64.AppImage
```

Updates werden **nur nach Bestätigung** installiert. Unter Linux bleibt bei einer regulären Menü-Installation die vorherige AppImage-Version als Sicherung erhalten. Für die Updateprüfung wird eine Internetverbindung benötigt, nicht für die Passworterzeugung.

## Entwicklung

Das Projekt basiert auf **Python und PySide6 (Qt 6)**. Lokal starten und testen:

```bash
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```

Windows-Installer und Linux-AppImage werden über [GitHub Actions](https://github.com/TimBooH/Passwort-Generator/actions) erstellt.

[Aktuelle Stable-Version](https://github.com/TimBooH/Passwort-Generator/releases/latest)
[Änderungen](RELEASE_NOTES.md) · [Releases](https://github.com/TimBooH/Passwort-Generator/releases)

*Made by Jon Bovi*

