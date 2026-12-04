# Radiosender und Datenquellen

Stand: Phase 0. Senderliste wird nach Rückmeldung ergänzt; Integration in Phase 4.

## Strategie (Priorität)
1. Metadaten direkt von HEOS (`song`/`artist` bei `type=station`) – Phase 1 prüft, ob vorhanden
2. ICY-Metadaten des Original-Streams (`Icy-MetaData: 1`, Feld `StreamTitle`)
3. Offizielle Now-Playing-API des Senders
4. Öffentliche Live-Playlist des Senders
5. Andere freie Quellen (z. B. radio-browser.info für Stream-URL und Logo)

Stream-URL ermitteln: über TuneIn-Station-ID (`mid`, z. B. `s12345`) oder radio-browser.info.
Zeitversatz: HEOS puffert; externe Daten können vor- oder nachlaufen → Offset pro Sender konfigurierbar.

## Cover-Suche (Phase 4, vorläufige Bewertung – vor Umsetzung erneut prüfen)
| Quelle | Kosten | Limit | Hinweis |
|---|---|---|---|
| iTunes Search API | kostenlos, kein Key | ca. 20 Anfragen/min | gute Cover-Qualität, URL-Größe anpassbar |
| MusicBrainz + Cover Art Archive | kostenlos | 1 Anfrage/s, User-Agent Pflicht | präzises Matching über Release-IDs |

Matching: Normalisierung (Klammerzusätze, „feat.“, Remix-Kennungen), Ähnlichkeitsscore für
Interpret UND Titel, unter Schwelle → Senderlogo statt falschem Cover.

## Sender
| Sender | HEOS-Quelle | HEOS-Metadaten? | ICY? | API? | Status |
|---|---|---|---|---|---|
| BBC Radio 6 Music | offen (TuneIn?) | Phase 1 prüft | BBC-Streams meist HLS/DASH, ICY fraglich | BBC hat eine inoffizielle, öffentliche „RMS“-Now-Playing-Schnittstelle – zu prüfen | recherchiert, ungeprüft |
| radioeins (rbb) | offen (TuneIn?) | Phase 1 prüft | MP3-Stream, ICY wahrscheinlich | rbb-Playlist auf radioeins.de – zu prüfen | recherchiert, ungeprüft |

Hinweis: Aus der Cloud-Entwicklungsumgebung sind die Sender-Server gesperrt; Prüfung erfolgt in Phase 4
per Testskript im Heimnetz.
