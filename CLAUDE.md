# CLAUDE.md – Projektanweisungen CoverMonitor

## Projekt
Album-Art-Display: Raspberry Pi + RGB-LED-Matrix zeigt Cover der aktuellen HEOS-Wiedergabe.
Vollständige Anforderungen und Phasen: docs/PROJECT_PLAN.md. Aktueller Stand: docs/PROJECT_STATUS.md
(zuerst lesen, am Ende jeder Sitzung aktualisieren).

## Arbeitsumgebung
- Claude Code läuft ggf. in der Cloud und erreicht das Heimnetz (HEOS, Pi) NICHT.
  Tests am echten System führt die Nutzerin aus; Code wird per Git übertragen.
- Entwicklungsbranch: siehe Sitzungsvorgaben; keine Veröffentlichung ohne Zustimmung.

## Regeln
- Kommunikation und Doku auf Deutsch; Code, Bezeichner, Kommentare auf Englisch.
- Python ≥ 3.11 (Hauptanwendung), asyncio. tools/heos_probe.py: nur Standardbibliothek, ≥ 3.10.
- Wenige, etablierte Abhängigkeiten (geplant: aiohttp, Pillow, PyYAML, Matrix-Lib).
- **Niemals Schreibbefehle an HEOS** (nur get_*, register_for_change_events, heart_beat),
  außer die Nutzerin stimmt ausdrücklich zu.
- Keine Zugangsdaten im Repo; config.yaml ist gitignored, nur config.example.yaml committen.
- Weboberfläche nur im LAN, keine Internetfreigabe.
- Keine kostenpflichtigen APIs, keine Hardwarekäufe ohne Rücksprache.
- Keine konkreten Anschlussanweisungen, solange Hardware nicht eindeutig identifiziert ist (docs/HARDWARE.md).
- Simulierte Tests klar von Tests auf echter Hardware unterscheiden; nie „getestet“ behaupten, wenn nur implementiert.
- Echte HEOS-Rückgabewerte in docs/HEOS_TEST_RESULTS.md dokumentieren, keine Annahmen als Fakten.

## Befehle
- Tests: `python3 -m unittest discover -s tests -v`
- HEOS-Probe: `python3 tools/heos_probe.py [--host IP] [--player NAME]`

## Statusmeldung nach jeder Phase
1. Umgesetzt 2. Erfolgreich getestet (simuliert/real) 3. Probleme 4. Nächster Schritt 5. Aufgaben für Nutzerin
