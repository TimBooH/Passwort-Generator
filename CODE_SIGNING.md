# Windows-Signierung

**Stand der Vorbereitung** Die Signierung mit Authenticode ist deaktiviert.
Windows kann „Unbekannter Herausgeber“ oder eine SmartScreen-Warnung anzeigen.
Bei einer Blockierung die Installation abbrechen und die Schutzfunktionen eingeschaltet lassen.
Sigstore schützt die Update-Prüfung der App. Die SHA-256-Prüfsumme dient dem Dateivergleich.
Beides ersetzt die Windows-Herausgebersignatur nicht.

## Voraussetzungen für eine spätere Aktivierung

1. Der Rechteinhaber entscheidet separat über die Lizenz. Diese Vorbereitung vergibt keine Lizenz.
   Für die SignPath Foundation sind die [Bedingungen](https://signpath.org/terms.html)
   einschließlich einer anerkannten Open-Source-Lizenz zu prüfen. Die technische Kontrolle auf
   eine Datei namens `LICENSE` ersetzt diese Prüfung nicht.
2. Vor dem [Antrag](https://signpath.org/apply) die Rollen für Entwicklung, Prüfung und
   Freigabe, Mehrfaktorauthentifizierung, Datenschutzangaben einschließlich der
   GitHub-Updateprüfung und den geforderten Anbieterhinweis klären. Nach Zulassung diese
   Angaben und den tatsächlichen Herausgeber hier und in beiden READMEs dokumentieren.
3. Den [GitHub-Connector](https://docs.signpath.io/trusted-build-systems/github)
   für dieses Repository einrichten. Die Herkunft je Richtlinie auf den passenden
   Workflow und Branch beschränken. Nur geprüfte Commits freigeben. Änderungen an
   Workflows, Variablen und Secrets vor unbefugtem Zugriff schützen.

## GitHub Actions

Die folgenden Einstellungen sind für den späteren Betrieb vorgesehen.

| Einstellung | Wert |
| --- | --- |
| Secret `SIGNPATH_API_TOKEN` | Token mit Berechtigung zum Einreichen, ohne Freigaberecht |
| `SIGNPATH_ORG_ID`, `SIGNPATH_PROJECT` | Organisations-ID und Projekt-Slug |
| `SIGNPATH_UNSTABLE_POLICY`, `SIGNPATH_STABLE_POLICY` | Richtlinien-Slugs für unstable und main |
| `SIGNPATH_APP_CONFIG`, `SIGNPATH_SETUP_CONFIG` | Konfigurationen für je eine EXE im Stammverzeichnis eines ZIP-Archivs |
| `SIGNPATH_CERT_SHA256` | Geprüfter SHA-256-Fingerabdruck des Herausgeberzertifikats, 64 Hexzeichen ohne Trennzeichen |
| `SIGNPATH_MODE` | Zuletzt auf `required` setzen. Ohne Wert bleibt die Signierung aus. |

Vor dem produktiven Einsatz die Zertifikatszuordnung und einen vollständigen Testlauf
auf unstable prüfen. Bei Zertifikatswechsel den Fingerabdruck unabhängig bestätigen.
Die Einstellungen gelten jeweils für die Branches, die diese Integration enthalten.

## Ablauf bei aktivierter Signierung

Zuerst wird PasswortGenerator.exe zur Freigabe eingereicht. Danach baut Inno Setup
den Installer mit der geprüften App. Für den Installer folgt eine zweite Freigabe.
Je Anfrage wartet der Build bis zu einer Stunde. Die Eingabearchive sind separate
GitHub-Aktionsartefakte mit einem Tag Aufbewahrung. Fremde DLLs werden nicht separat signiert.

Für beide Dateien prüft der Build Dateiname, Produktname, Version, gültige Authenticode-Signatur,
Zeitstempelzertifikat und Herausgeberzertifikat. Bei Fehlern stoppt der Windows-Build.
Erst danach folgen Prüfsumme und Sigstore für den fertigen Installer.
Auch signierte Dateien können SmartScreen-Warnungen auslösen.
