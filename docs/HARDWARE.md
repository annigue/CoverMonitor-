# Hardware

Stand: Phase 0. **Hardware noch nicht identifiziert → noch KEINE Anschlussanweisungen.**

## Vorhandene Hardware (bitte ergänzen / wird nach Rückmeldung ausgefüllt)

| Komponente | Modell / Daten | Status |
|---|---|---|
| Raspberry Pi | Raspberry Pi 4 Model B (RAM offen) | bestätigt |
| SD-Karte / Betriebssystem | ? | offen |
| LED-Matrix | Eckstein CP02019 „32*32 Dot Matrix Module LED Display Drive Module MAX7219“ (EAN 4060137005817). Mehrere 8×8-Blöcke sichtbar; Anzahl Module, LED-Farbe, Pinleiste noch offen | teilweise |
| Matrix-Adapter | keiner | bestätigt |
| Netzteil Matrix | ? (Spannung, Ampere) | offen |
| Netzteil Pi | ? | offen |
| Kabel | Flachbandkabel (IDC 16-pol), Stromkabel der Matrix | offen |

## ⚠️ Befund Phase 0: MAX7219 ist keine RGB-Matrix

Laut Etikett handelt es sich um **MAX7219-Module** (Treiber-IC für 8×8-LED-Matrizen, Ansteuerung per SPI).
Folgen:
- **Nur eine Farbe** (meist Rot), keine Farbdarstellung möglich.
- **Pixel nur an/aus** – Helligkeit nur global (16 Stufen) für das ganze Modul, keine Graustufen pro Pixel.
- Vermutlich bezeichnet „32*32“ die Platinengröße (32×32 mm je 8×8-Modul), nicht 32×32 Pixel.
  Erst 16 kaskadierte Module ergäben 32×32 Pixel.
- Albumcover sind damit nur als einfarbige, gerasterte Silhouette darstellbar (Vorschau: `docs/img/matrix_comparison.png`).

Die Projektanforderungen (farbige Cover, korrekte Farbdarstellung) erfüllt nur eine **HUB75-RGB-Matrix**
(z. B. 64×64) mit passendem Adapter (z. B. Adafruit RGB Matrix Bonnet für Pi 4) und eigenem 5-V-Netzteil.
**Entscheidung der Nutzerin ausstehend** (Kauf nur nach Zustimmung).

Software-Seite: Für MAX7219 wäre `luma.led_matrix` (SPI) die passende Bibliothek, für HUB75 auf dem Pi 4
`hzeller/rpi-rgb-led-matrix`. Die Anwendung bleibt dank austauschbarem Display-Backend für beide offen.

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
