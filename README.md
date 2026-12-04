# CoverMonitor

Automatisches Album-Art-Display für HEOS: Ein Raspberry Pi zeigt das Cover der gerade
laufenden Musik (Spotify, Internetradio, …) auf einer RGB-LED-Matrix an – ohne Bedienung,
unabhängig vom Spotify-Account, komplett lokal.

Inspiriert von [kylejohnsonkj/ft-artwork](https://github.com/kylejohnsonkj/ft-artwork)
(64×64-Matrix, Raspberry Pi). Anders als dort kommen die Daten hier direkt aus der lokalen
HEOS-Schnittstelle statt von einem Desktop-Player.

## Status
Phase 1 (HEOS Proof of Concept). Siehe [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md).

## HEOS-Testprogramm ausführen (Phase 1)
Voraussetzung: Rechner oder Raspberry Pi **im selben Netz wie die HEOS-Geräte**, Python ≥ 3.10.
Keine zusätzlichen Pakete nötig (Pillow optional für Bildgrößen).

```bash
git clone <repo-url> CoverMonitor && cd CoverMonitor
python3 tools/heos_probe.py                # sucht Geräte, fragt nach Player
python3 tools/heos_probe.py --host 192.168.x.y --player "Wohnzimmer"
```

Das Programm ändert **nichts** am HEOS-System, es liest nur. Während es läuft, kann man
eine Notiz tippen + Enter (z. B. `Spotify Account 1`). Alle Rohdaten landen in `logs/`.

## Tests (Simulation)
```bash
python3 -m unittest discover -s tests -v
```

## Dokumentation
- [Implementierungsplan](docs/PROJECT_PLAN.md)
- [Architektur](docs/ARCHITECTURE.md)
- [Hardware](docs/HARDWARE.md)
- [HEOS-Testergebnisse](docs/HEOS_TEST_RESULTS.md)
- [Radiosender](docs/RADIO_SOURCES.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

Installation auf dem Raspberry Pi und Betrieb als systemd-Service folgen in Phase 3/6.
