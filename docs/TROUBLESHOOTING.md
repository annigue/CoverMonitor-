# Troubleshooting

## heos_probe findet keine Geräte
- Rechner im selben WLAN/Netz wie HEOS? (Gast-WLAN isoliert Geräte)
- Manche Router/Mesh-Systeme filtern Multicast (SSDP). Dann IP direkt angeben:
  `python3 tools/heos_probe.py --host <IP>`. IP steht in der HEOS-App unter
  Einstellungen → Meine Geräte → Gerät → Erweitert (bzw. „Über“) oder in der Router-Oberfläche.
- Firewall auf dem Rechner kann UDP-Antworten blockieren.

## Verbindung zu Port 1255 schlägt fehl
- Gerät im Standby/Netzwerk-Standby aus? HEOS-App öffnen und Gerät aufwecken.
- HEOS erlaubt nur eine begrenzte Anzahl CLI-Verbindungen; andere Tools (z. B. Home Assistant) beenden zum Test.
