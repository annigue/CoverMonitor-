# Architektur

Stand: Entwurf Phase 0. Wird in Phase 2 umgesetzt und hier präzisiert.

## Überblick

```
          HEOS-Gerät (TCP 1255, Events)
                    │
            heos/client.py  ── Reconnect, Heartbeat, Poll-Fallback
                    │ rohe Now-Playing-Daten + Play-State
            sources/classify.py  ── Spotify / Radio / andere / Pause / Stopp
                    │
   ┌────────────────┼──────────────────┐
   │ Musikdienst     │ Radio (station)   │
   │ image_url       │ radio/providers/* │ ── ICY, Sender-API, Playlist
   │                 │ artwork/lookup.py │ ── iTunes, MusicBrainz/CAA
   └────────────────┬──────────────────┘
                    ▼
            state.PlaybackState   (gemeinsame, quellenunabhängige Struktur)
                    │
            app.py – Zustandsautomat (Playing / Paused / Idle / Offline …)
                    │
       artwork/cache.py → imaging/pipeline.py (Zuschnitt, Skalierung, Farbe)
                    │
            display/base.py  (Interface: show(image), set_brightness, off)
            ├─ display/simulator.py  (Browser-Vorschau + PNG, ohne Hardware)
            ├─ display/rgbmatrix.py  (hzeller, Pi 0–4)
            └─ display/piomatter.py  (Adafruit, Pi 5)

   web/  – Konfiguration & Status (aiohttp, nur LAN)
   config.py – YAML laden/validieren/speichern
```

## Geplante Paketstruktur

```
covermonitor/
  __main__.py, app.py, state.py, config.py, logging_setup.py
  heos/        client.py, discovery.py, monitor.py
  sources/     classify.py
  radio/       base.py, providers/
  artwork/     fetch.py, cache.py, lookup.py, match.py
  imaging/     pipeline.py
  display/     base.py, simulator.py, rgbmatrix.py, piomatter.py
  web/         server.py, static/
tools/         heos_probe.py (Phase 1)
tests/
deploy/        covermonitor.service
```

## PlaybackState (Entwurf)

```python
@dataclass(frozen=True)
class PlaybackState:
    status: Literal["playing","paused","stopped","idle","heos_offline","no_internet"]
    source: Literal["spotify","radio","other","none"]
    source_detail: str        # z. B. "Spotify", "TuneIn", sid
    title: str | None
    artist: str | None
    album: str | None
    station: str | None
    artwork_url: str | None   # direkte Cover-URL
    artwork_kind: Literal["album","station_logo","none"]
    track_key: str            # stabile ID für Wechsel-Erkennung (mid oder Hash)
```

## Prinzipien
- Display-Backend austauschbar; gesamte Logik ohne Hardware testbar.
- Event-basiert, Polling nur als Fallback (Standard 15 s).
- Bild nur neu rendern, wenn sich `track_key`/Cover ändert → kaum CPU-Last.
- Externe Abfragen nur für Radio-Titel, mit Rate-Limit und Cache.
- Keine Schreibbefehle an HEOS.
