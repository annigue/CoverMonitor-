# Implementierungsplan

Stand: Phase 0 (2026-12-04). Wird nach jeder Phase aktualisiert.

## Grundsatzentscheidungen (vorläufig)

| Thema | Entscheidung | Begründung |
|---|---|---|
| Sprache | Python ≥ 3.11, asyncio | Wunsch; Pi OS Bookworm (3.11) und Trixie (3.13) passen |
| HEOS | Eigener schlanker CLI-Client (TCP 1255, ~200 Zeilen) | Wir brauchen nur ~6 Befehle + Events und wollen rohe Felder sehen (z. B. unbekannte `sid` bei Spotify Connect). `pyheos` (gepflegt, von Home Assistant genutzt) bleibt Alternative/Referenz. Entscheidung nach Phase-1-Tests. |
| Discovery | SSDP `urn:schemas-denon-com:device:ACT-Denon:1`, Fallback feste IP | Standard laut HEOS-Spezifikation |
| Matrix (Pi 0–4) | `hzeller/rpi-rgb-led-matrix` (Python-Bindings) | De-facto-Standard |
| Matrix (Pi 5) | Adafruit **PioMatter** | hzeller-Bibliothek unterstützt den Pi 5 (RP1) nicht |
| Bildverarbeitung | Pillow | etabliert, reicht völlig |
| HTTP-Client + Weboberfläche + Simulator | `aiohttp` | eine Abhängigkeit für alles, async |
| Konfiguration | YAML (`PyYAML`) | lesbar, Web-UI schreibt dieselbe Datei |
| Cover-Suche Radio | iTunes Search API → MusicBrainz/Cover Art Archive | kostenlos, ohne Schlüssel |
| Betrieb | systemd-Service, `Restart=always` | Autostart + Absturz-Neustart |

## Phasen

### Phase 0 – Bestandsaufnahme ✅ (bis auf offene Fragen an Nutzerin)
Recherche Originalprojekt, HEOS-CLI, Bibliotheken, Risiken. Projektstruktur + Doku.

### Phase 1 – HEOS Proof of Concept (läuft)
- `tools/heos_probe.py`: Discovery, Verbindung, Player/Gruppen/Quellen, Now-Playing,
  Cover-URL-Abruf, Events + Poll-Fallback, Reconnect, Rohdaten-Log. ✅ implementiert, ✅ simuliert getestet
- **Offen:** Test am echten HEOS (Spotify Acc. 1/2, Radio, Pause, Stopp, Wechsel, Gruppe)
- Ergebnis → `docs/HEOS_TEST_RESULTS.md`, Entscheidung Quellerkennung

### Phase 2 – Kernsoftware + virtuelle Matrix
Paketstruktur (siehe ARCHITECTURE.md), `PlaybackState`, HEOS-Monitor, Quellen-Klassifikation,
Cover-Download + Cache (LRU, Größenlimit), Bildpipeline, Display-Backends
`simulator` (Browser + PNG) und Hardware-Stub, Zustandsautomat, Unit-Tests mit Fake-HEOS.
Visueller Vergleich Skalierungsverfahren (Lanczos/Box/Area, Schärfen, Sättigung, Gamma).

### Phase 3 – Hardware
Nach eindeutiger Identifikation der Hardware: Pi-Setup, sicherer Anschluss, Bibliothek,
Testbild, Deployment, Kalibrierung (Helligkeit, Farbbalance, `gpio_slowdown`, Panel-Typ).

### Phase 4 – Internetradio
Pro Sender ein Provider-Modul mit gemeinsamer Schnittstelle:
HEOS-Metadaten → ICY-Stream-Metadaten → Sender-API → Playlist → Fallback Senderlogo.
Konfigurierbarer Zeitversatz pro Sender. Cover-Matching mit Ähnlichkeitsprüfung.

### Phase 5 – Komfort
Uhr/Aus im Leerlauf, Nachtmodus, zeitabhängige Helligkeit, Überblendung, Web-UI.

### Phase 6 – Betrieb
systemd, Netzwerkausfall-/Neustarttests, Ressourcenmessung, Doku, QS.

## Erstes Ziel
Zuverlässige automatische Coveranzeige für HEOS + Spotify. Alles andere danach.
