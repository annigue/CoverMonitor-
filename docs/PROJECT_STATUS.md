# Projektstatus

Stand: 2026-12-04 – Phase 0 abgeschlossen (bis auf Antworten), Phase 1 begonnen.

## Erledigt
- Recherche: Originalprojekt, HEOS-CLI, Matrix-Bibliotheken (Pi 0–4 vs. Pi 5)
- Projektstruktur und Doku angelegt
- `tools/heos_probe.py` implementiert; **nur simuliert** getestet (Fake-HEOS-Server)

## Offen / Nächste Schritte
1. Antworten der Nutzerin zu Hardware, HEOS-Geräten, Radiosendern, Arbeitsrechner
2. `heos_probe.py` im Heimnetz ausführen, Testszenarien durchspielen, Logs auswerten
3. HEOS_TEST_RESULTS.md mit echten Werten füllen → Phase 2

## Wichtige Erkenntnisse
- Die Claude-Code-Umgebung läuft in der Cloud und erreicht das Heimnetz **nicht**.
  HEOS-Tests müssen auf einem Rechner/Pi im Heimnetz ausgeführt werden; Code kommt über Git.
- Raspberry Pi 5 benötigt andere Matrix-Bibliothek (PioMatter) als Pi 0–4 (hzeller).

## Entscheidungen
Siehe docs/PROJECT_PLAN.md (Tabelle Grundsatzentscheidungen).
