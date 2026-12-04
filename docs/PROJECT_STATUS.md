# Projektstatus

> **PAUSIERT am 2026-12-04 auf Wunsch der Nutzerin.** Letzter Stand: Phase 0 abgeschlossen,
> HEOS-Testprogramm fertig (nur simuliert getestet), Hardware-Entscheidung (RGB-Matrix kaufen vs. MAX7219) offen.
> Zum Fortsetzen: offene Fragen unten beantworten und `tools/heos_probe.py` im Heimnetz ausführen.

Stand: 2026-12-04 – Phase 0 abgeschlossen (bis auf Antworten), Phase 1 begonnen.

## Erledigt
- Recherche: Originalprojekt, HEOS-CLI, Matrix-Bibliotheken (Pi 0–4 vs. Pi 5)
- Projektstruktur und Doku angelegt
- `tools/heos_probe.py` implementiert; **nur simuliert** getestet (Fake-HEOS-Server)

## Antworten der Nutzerin (2026-12-04)
- Raspberry Pi 4 Model B; Arbeitsrechner Linux mit Python
- Matrix: Eckstein CP02019, MAX7219 (einfarbig!), kein Adapter
- HEOS: mehrere Lautsprecher, Gruppen bleiben dauerhaft gleich
- Radio: BBC Radio 6 Music, radioeins (rbb)

## ⚠️ Blockierende Entscheidung
MAX7219 kann keine farbigen Cover darstellen (siehe docs/HARDWARE.md). Option A: HUB75-RGB-Matrix kaufen,
Option B: einfarbige Darstellung akzeptieren. Software (Phase 2) ist davon unabhängig.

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
