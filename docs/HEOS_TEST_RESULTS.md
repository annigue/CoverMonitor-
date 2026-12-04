# HEOS-Testergebnisse

Stand: Phase 1 – **noch keine Tests am echten System.** Alles unten ist erwartetes Verhalten
laut Spezifikation bzw. simuliert, bis es durch echte Logs ersetzt wird.

## Testumgebung
- HEOS-Geräte / Firmware: offen
- Rechner, von dem getestet wurde: offen
- Werkzeug: `tools/heos_probe.py`, Log-Dateien in `logs/`

## Erwartung laut HEOS-CLI-Spezifikation (ungeprüft)
- `player/get_now_playing_media` liefert `type` (`song`/`station`), `song`, `artist`, `album`,
  `station`, `image_url`, `mid`, `qid`, `sid`, `album_id`.
- Events nach `system/register_for_change_events?enable=on`:
  `player_now_playing_changed`, `player_state_changed` (`state=play|pause|stop`),
  `players_changed`, `groups_changed`, `player_now_playing_progress`.
- `sid=4` Spotify (über HEOS-App), Spotify Connect evtl. anderer/unbekannter `sid` → **zu prüfen**.
- `sid=3` TuneIn; Radio meist `type=station`.

## Testprotokoll (auszufüllen)

| # | Szenario | type | sid | song/artist/album | image_url (Host) | Cover abrufbar? | Events kamen? | Bemerkung |
|---|---|---|---|---|---|---|---|---|
| 1 | Spotify Account 1 (Connect) | | | | | | | |
| 2 | Spotify Account 2 (Connect) | | | | | | | |
| 3 | Titelwechsel (Skip) | | | | | | | |
| 4 | Pause | | | | | | | |
| 5 | Stopp | | | | | | | |
| 6 | Internetradio Sender A | | | | | | | |
| 7 | Wechsel Spotify → Radio | | | | | | | |
| 8 | Gruppierte Player | | | | | | | |
| 9 | WLAN kurz weg / Gerät aus | | | | | | | |

## Simulierte Tests (kein echtes Gerät)
`python3 -m unittest discover -s tests -v` gegen `tests/fake_heos.py`:
Titelwechsel per Event, Pause, Wechsel zu Radio, Poll-Fallback ohne Events, Reconnect – bestanden.
