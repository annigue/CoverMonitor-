# Hardware

Stand: Phase 0. **Hardware noch nicht identifiziert → noch KEINE Anschlussanweisungen.**

## Vorhandene Hardware (bitte ergänzen / wird nach Rückmeldung ausgefüllt)

| Komponente | Modell / Daten | Status |
|---|---|---|
| Raspberry Pi | ? (Modell, RAM) | offen |
| SD-Karte / Betriebssystem | ? | offen |
| LED-Matrix | ? (Pixel z. B. 64×64, Pixelabstand z. B. P3, Anschluss HUB75?, Scan-Rate z. B. 1/32) | offen |
| Matrix-Adapter | ? (z. B. Adafruit RGB Matrix Bonnet/HAT, Electrodragon, selbst verdrahtet) | offen |
| Netzteil Matrix | ? (Spannung, Ampere) | offen |
| Netzteil Pi | ? | offen |
| Kabel | Flachbandkabel (IDC 16-pol), Stromkabel der Matrix | offen |

## Prüfliste vor dem ersten Anschluss
- [ ] Versorgungsspannung der Matrix (HUB75-Panels: fast immer **5 V**) – Aufkleber auf der Rückseite
- [ ] Strombedarf: grob bis zu ~4 A für 64×64 bei Vollweiß und voller Helligkeit; Albumcover deutlich weniger. Exakter Wert nach Identifikation.
- [ ] Netzteil liefert 5 V mit ausreichender Reserve (Ampere ≥ Bedarf)
- [ ] Adapter kompatibel mit Pi-Modell (Pi 5 → nur PioMatter-Bibliothek)
- [ ] Adressleitung E vorhanden/gesetzt (nötig für 64×64-Panels mit 1/32 Scan)
- [ ] Datenrichtung: Kabel an **Eingang** (Pfeile auf Platine zeigen vom Eingang weg)
- [ ] Gemeinsame Masse von Pi und Matrix (über Adapter)
- [ ] Pi nie über die Matrix-Versorgung „rückspeisen“, außer der Adapter ist dafür ausgelegt
- [ ] Alles stromlos verkabeln

## Software-Kompatibilität
| Pi-Modell | Bibliothek |
|---|---|
| Zero 2 W, 3, 4 | hzeller `rpi-rgb-led-matrix` (Python-Bindings) |
| 5 | Adafruit `Adafruit-Blinka-Raspberry-Pi5-Piomatter` |

Hinweis hzeller: Onboard-Audio deaktivieren (stört das Timing), `isolcpus=3` optional für ruhigeres Bild.

## Anschlussanleitung
Folgt in Phase 3, sobald die Hardware eindeutig identifiziert ist.
