#!/usr/bin/env python3
"""HEOS Proof of Concept / probe tool (Phase 1).

Read-only: this tool never changes any setting of the HEOS system. It only
sends query commands and subscribes (for this TCP connection only) to change
events.

What it does:
  1. Discovers HEOS devices via SSDP (or uses --host).
  2. Connects to the HEOS CLI (TCP port 1255).
  3. Lists players, groups and music sources.
  4. Prints now-playing data + play state of the selected player.
  5. Checks whether the cover URL (image_url) can be downloaded.
  6. Listens for change events (track change, play/pause/stop, groups) and
     additionally polls as fallback, reporting changes the events missed.
  7. Reconnects automatically after network interruptions.
  8. Writes every raw message to a JSONL log file for later analysis.

Only the Python standard library is required (Python >= 3.10).
Pillow is used optionally to report cover image dimensions.

Usage:
  python3 heos_probe.py                 # discover, choose player interactively
  python3 heos_probe.py --host 192.168.1.50
  python3 heos_probe.py --host 192.168.1.50 --player "Wohnzimmer"
  python3 heos_probe.py --discover-only

While running you can type a note + Enter (e.g. "Spotify Account 1 gestartet").
The note is written to the log file so test steps can be matched later.
Stop with Ctrl+C.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import io
import json
import re
import socket
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

HEOS_PORT = 1255
SSDP_ADDR = ("239.255.255.250", 1900)
SSDP_ST = "urn:schemas-denon-com:device:ACT-Denon:1"
CMD_TIMEOUT = 10.0
HEARTBEAT_INTERVAL = 30.0

# Music source ids as documented in the HEOS CLI spec / pyheos.
SOURCE_NAMES = {
    0: "Connect (Spotify/TIDAL Connect?)",
    1: "Pandora", 2: "Rhapsody", 3: "TuneIn", 4: "Spotify", 5: "Deezer",
    6: "Napster", 7: "iHeartRadio", 8: "SiriusXM", 9: "SoundCloud",
    10: "TIDAL", 12: "Rdio", 13: "Amazon Music", 15: "Moodmix", 16: "Juke",
    18: "QQMusic", 1024: "Local Music / USB / DLNA", 1025: "HEOS Playlists",
    1026: "HEOS History", 1027: "AUX Input", 1028: "HEOS Favorites",
}

LOG_FILE: Path | None = None


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def now() -> str:
    return dt.datetime.now().strftime("%H:%M:%S")


def log_raw(kind: str, data) -> None:
    """Append one record to the JSONL log file."""
    if LOG_FILE is None:
        return
    rec = {"ts": dt.datetime.now().isoformat(timespec="milliseconds"), "kind": kind, "data": data}
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def out(msg: str) -> None:
    print(f"[{now()}] {msg}", flush=True)


def parse_message(msg: str) -> dict[str, str]:
    """HEOS 'message' field: 'pid=1&state=play' with %-encoded values."""
    result: dict[str, str] = {}
    if not msg:
        return result
    for part in msg.split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            result[k] = urllib.parse.unquote(v)
        else:
            result[part] = ""
    return result


def source_name(sid) -> str:
    try:
        return SOURCE_NAMES.get(int(sid), f"unknown sid {sid}")
    except (TypeError, ValueError):
        return f"unknown sid {sid!r}"


# --------------------------------------------------------------------------
# discovery
# --------------------------------------------------------------------------

def ssdp_discover(timeout: float = 4.0) -> list[dict]:
    """Send SSDP M-SEARCH for HEOS devices and return [{ip, location, server}]."""
    req = (
        "M-SEARCH * HTTP/1.1\r\n"
        f"HOST: {SSDP_ADDR[0]}:{SSDP_ADDR[1]}\r\n"
        'MAN: "ssdp:discover"\r\n'
        "MX: 3\r\n"
        f"ST: {SSDP_ST}\r\n\r\n"
    ).encode()
    found: dict[str, dict] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    sock.settimeout(0.5)
    try:
        for _ in range(2):  # send twice, UDP may get lost
            sock.sendto(req, SSDP_ADDR)
        end = time.time() + timeout
        while time.time() < end:
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            text = data.decode(errors="replace")
            if SSDP_ST.lower() not in text.lower():
                continue
            headers = {}
            for line in text.split("\r\n")[1:]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    headers[k.strip().lower()] = v.strip()
            found[addr[0]] = {"ip": addr[0], "location": headers.get("location", ""),
                              "server": headers.get("server", "")}
    finally:
        sock.close()
    for dev in found.values():
        dev.update(fetch_device_description(dev["location"]))
    return list(found.values())


def fetch_device_description(location: str) -> dict:
    """Read friendlyName / modelName from the UPnP description XML."""
    if not location:
        return {}
    try:
        with urllib.request.urlopen(location, timeout=3) as resp:
            xml = resp.read().decode(errors="replace")
    except Exception:
        return {}
    info = {}
    for tag in ("friendlyName", "modelName", "manufacturer"):
        m = re.search(rf"<{tag}>(.*?)</{tag}>", xml, re.S)
        if m:
            info[tag] = m.group(1).strip()
    return info


# --------------------------------------------------------------------------
# HEOS connection
# --------------------------------------------------------------------------

class HeosError(Exception):
    pass


class HeosConnection:
    """Minimal async HEOS CLI client: one command at a time, events in a queue."""

    def __init__(self, host: str):
        self.host = host
        self.reader: asyncio.StreamReader | None = None
        self.writer: asyncio.StreamWriter | None = None
        self.events: asyncio.Queue = asyncio.Queue()
        self._lock = asyncio.Lock()
        self._pending: tuple[str, asyncio.Future] | None = None
        self._reader_task: asyncio.Task | None = None
        self.last_activity = time.monotonic()
        self.closed = asyncio.Event()

    async def connect(self) -> None:
        self.reader, self.writer = await asyncio.wait_for(
            asyncio.open_connection(self.host, HEOS_PORT), timeout=CMD_TIMEOUT)
        self.closed.clear()
        self._reader_task = asyncio.create_task(self._read_loop())

    async def close(self) -> None:
        if self._reader_task:
            self._reader_task.cancel()
        if self.writer:
            self.writer.close()
            try:
                await self.writer.wait_closed()
            except Exception:
                pass
        self.closed.set()

    async def _read_loop(self) -> None:
        assert self.reader
        try:
            while True:
                line = await self.reader.readuntil(b"\r\n")
                self.last_activity = time.monotonic()
                text = line.decode("utf-8", errors="replace").strip()
                if not text:
                    continue
                try:
                    msg = json.loads(text)
                except json.JSONDecodeError:
                    log_raw("unparsable", text)
                    out(f"WARN unparsable line: {text[:200]}")
                    continue
                heos = msg.get("heos", {})
                command = heos.get("command", "")
                if command.startswith("event/"):
                    log_raw("event", msg)
                    await self.events.put(msg)
                    continue
                log_raw("response", msg)
                if "command under process" in heos.get("message", ""):
                    continue  # the real answer follows later
                if self._pending and self._pending[0] == command and not self._pending[1].done():
                    self._pending[1].set_result(msg)
                else:
                    out(f"WARN unexpected response for {command}")
        except (asyncio.IncompleteReadError, ConnectionError, OSError) as exc:
            out(f"Verbindung getrennt: {exc!r}")
        except asyncio.CancelledError:
            pass
        finally:
            if self._pending and not self._pending[1].done():
                self._pending[1].set_exception(HeosError("connection closed"))
            self.closed.set()

    async def command(self, command: str, **params) -> dict:
        query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        uri = f"heos://{command}" + (f"?{query}" if query else "")
        async with self._lock:
            if self.closed.is_set() or not self.writer:
                raise HeosError("not connected")
            fut = asyncio.get_running_loop().create_future()
            self._pending = (command, fut)
            log_raw("request", uri)
            self.writer.write((uri + "\r\n").encode())
            await self.writer.drain()
            try:
                msg = await asyncio.wait_for(fut, timeout=CMD_TIMEOUT)
            finally:
                self._pending = None
        heos = msg.get("heos", {})
        if heos.get("result") != "success":
            raise HeosError(f"{command} failed: {heos.get('message')}")
        return msg


# --------------------------------------------------------------------------
# probe logic
# --------------------------------------------------------------------------

def check_image_url(url: str) -> str:
    """Try to download the cover and describe the result (runs in a thread)."""
    if not url:
        return "keine image_url vorhanden"
    t0 = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CoverMonitor-probe/0.1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read(10_000_000)
            ctype = resp.headers.get("Content-Type", "?")
            status = resp.status
    except Exception as exc:
        return f"FEHLER beim Laden: {exc!r}"
    ms = int((time.monotonic() - t0) * 1000)
    desc = f"HTTP {status}, {ctype}, {len(data)} Bytes, {ms} ms"
    try:
        from PIL import Image  # optional
        with Image.open(io.BytesIO(data)) as img:
            desc += f", {img.width}x{img.height} px, mode {img.mode}"
    except ImportError:
        desc += " (Pillow nicht installiert -> keine Bildgroesse)"
    except Exception as exc:
        desc += f", kein lesbares Bild: {exc!r}"
    return desc


def summarize_media(p: dict) -> str:
    t = p.get("type", "?")
    sid = p.get("sid")
    base = f"type={t} sid={sid} ({source_name(sid)})"
    if t == "station":
        return (f"{base} | station={p.get('station')!r} song={p.get('song')!r} "
                f"artist={p.get('artist')!r} album={p.get('album')!r}")
    return f"{base} | song={p.get('song')!r} artist={p.get('artist')!r} album={p.get('album')!r}"


def media_signature(p: dict) -> tuple:
    return (p.get("type"), p.get("sid"), p.get("mid"), p.get("song"),
            p.get("artist"), p.get("album"), p.get("station"), p.get("image_url"))


class Probe:
    def __init__(self, host: str, player_name: str | None, poll_interval: float,
                 check_images: bool):
        self.host = host
        self.player_name = player_name
        self.poll_interval = poll_interval
        self.check_images = check_images
        self.pid: int | None = None
        self.players: list[dict] = []
        self.last_sig: tuple | None = None
        self.last_state: str | None = None
        self.checked_urls: set[str] = set()
        self._refresh_lock = asyncio.Lock()

    # ---- session ---------------------------------------------------------

    async def run_forever(self) -> None:
        backoff = 2
        while True:
            conn = HeosConnection(self.host)
            try:
                out(f"Verbinde mit {self.host}:{HEOS_PORT} ...")
                await conn.connect()
                out("Verbunden.")
                backoff = 2
                await self.session(conn)
            except (OSError, asyncio.TimeoutError, HeosError) as exc:
                out(f"Verbindungsproblem: {exc!r}")
                log_raw("connection_error", repr(exc))
            finally:
                await conn.close()
            out(f"Neuer Verbindungsversuch in {backoff} s ...")
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)

    async def session(self, conn: HeosConnection) -> None:
        await self.load_topology(conn, initial=self.pid is None)
        await conn.command("system/register_for_change_events", enable="on")
        out("Change-Events aktiviert (gilt nur fuer diese Verbindung).")
        await self.refresh(conn, reason="start")

        tasks = [
            asyncio.create_task(self.event_loop(conn)),
            asyncio.create_task(self.poll_loop(conn)),
            asyncio.create_task(self.heartbeat_loop(conn)),
            asyncio.create_task(conn.closed.wait()),
        ]
        try:
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for t in done:
                if t.exception():
                    raise t.exception()
        finally:
            for t in tasks:
                t.cancel()

    # ---- topology --------------------------------------------------------

    async def load_topology(self, conn: HeosConnection, initial: bool) -> None:
        msg = await conn.command("player/get_players")
        self.players = msg.get("payload", [])
        print("\n=== Player ===")
        for p in self.players:
            print(f"  pid={p.get('pid')}  name={p.get('name')!r}  model={p.get('model')!r}  "
                  f"ip={p.get('ip')}  version={p.get('version')}  network={p.get('network')}  "
                  f"gid={p.get('gid', '-')}")
        try:
            gmsg = await conn.command("group/get_groups")
            groups = gmsg.get("payload", [])
        except HeosError as exc:
            groups = []
            out(f"get_groups: {exc}")
        print("=== Gruppen ===")
        if not groups:
            print("  (keine Gruppen)")
        for g in groups:
            members = ", ".join(f"{m.get('name')}[{m.get('pid')}, {m.get('role')}]"
                                for m in g.get("players", []))
            print(f"  gid={g.get('gid')}  name={g.get('name')!r}  -> {members}")
        if initial:
            try:
                smsg = await conn.command("browse/get_music_sources")
                print("=== Musikquellen ===")
                for s in smsg.get("payload", []):
                    print(f"  sid={s.get('sid')}  name={s.get('name')!r}  type={s.get('type')}  "
                          f"available={s.get('available')}")
            except HeosError as exc:
                out(f"get_music_sources: {exc}")
            self.pid = self.choose_player()
            # keyboard notes only after the interactive player choice
            threading.Thread(target=stdin_notes, daemon=True).start()
        print()
        sel = next((p for p in self.players if p.get("pid") == self.pid), None)
        if sel is None:
            out(f"WARN ausgewaehlter Player pid={self.pid} nicht mehr vorhanden!")
        else:
            out(f"Ueberwache Player {sel.get('name')!r} (pid={self.pid})"
                + (f", Mitglied der Gruppe gid={sel.get('gid')}" if sel.get("gid") else ""))

    def choose_player(self) -> int:
        if not self.players:
            raise HeosError("keine Player gefunden")
        if self.player_name:
            for p in self.players:
                if self.player_name.lower() in str(p.get("name", "")).lower() \
                        or self.player_name == str(p.get("pid")):
                    return p["pid"]
            out(f"Player {self.player_name!r} nicht gefunden.")
        if len(self.players) == 1:
            return self.players[0]["pid"]
        for i, p in enumerate(self.players, 1):
            print(f"  [{i}] {p.get('name')} (pid={p.get('pid')})")
        while True:
            choice = input("Welchen Player ueberwachen? Nummer eingeben: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(self.players):
                return self.players[int(choice) - 1]["pid"]

    # ---- now playing -----------------------------------------------------

    async def refresh(self, conn: HeosConnection, reason: str) -> None:
        async with self._refresh_lock:
            await self._refresh(conn, reason)

    async def _refresh(self, conn: HeosConnection, reason: str) -> None:
        nmsg = await conn.command("player/get_now_playing_media", pid=self.pid)
        smsg = await conn.command("player/get_play_state", pid=self.pid)
        payload = nmsg.get("payload", {}) or {}
        options = nmsg.get("options")
        state = parse_message(smsg["heos"].get("message", "")).get("state")
        sig = media_signature(payload)

        changed_media = sig != self.last_sig
        changed_state = state != self.last_state
        if reason == "poll" and (changed_media or changed_state):
            out("!!! POLL hat eine Aenderung gefunden, die per Event NICHT gemeldet wurde")
            log_raw("poll_detected_missed_change", {"payload": payload, "state": state})
        if changed_state:
            out(f"WIEDERGABE-STATUS: {self.last_state} -> {state}")
        if changed_media:
            out(f"TITELWECHSEL ({reason}): {summarize_media(payload)}")
            print("  raw payload: " + json.dumps(payload, ensure_ascii=False))
            if options:
                print("  options: " + json.dumps(options, ensure_ascii=False))
            url = payload.get("image_url", "")
            print(f"  image_url: {url or '(leer)'}")
            if self.check_images and url and url not in self.checked_urls:
                self.checked_urls.add(url)
                res = await asyncio.to_thread(check_image_url, url)
                print(f"  Cover-Abruf: {res}")
                log_raw("image_check", {"url": url, "result": res})
        elif reason not in ("poll",):
            out(f"(keine Aenderung nach {reason})")
        self.last_sig = sig
        self.last_state = state

    # ---- loops -----------------------------------------------------------

    async def event_loop(self, conn: HeosConnection) -> None:
        while True:
            msg = await conn.events.get()
            heos = msg["heos"]
            ev = heos["command"]
            params = parse_message(heos.get("message", ""))
            if ev == "event/player_now_playing_progress":
                continue  # too noisy, logged only
            out(f"EVENT {ev} {params}")
            pid = params.get("pid")
            if ev in ("event/player_now_playing_changed", "event/player_state_changed") \
                    and pid == str(self.pid):
                await self.refresh(conn, reason=ev.split("/")[1])
            elif ev in ("event/players_changed", "event/groups_changed"):
                await self.load_topology(conn, initial=False)

    async def poll_loop(self, conn: HeosConnection) -> None:
        while True:
            await asyncio.sleep(self.poll_interval)
            await self.refresh(conn, reason="poll")

    async def heartbeat_loop(self, conn: HeosConnection) -> None:
        while True:
            await asyncio.sleep(HEARTBEAT_INTERVAL)
            await conn.command("system/heart_beat")


def stdin_notes() -> None:
    """Read notes from the keyboard and write them into the log."""
    while True:
        try:
            line = input()
        except (EOFError, KeyboardInterrupt):
            return
        if line.strip():
            log_raw("note", line.strip())
            out(f"Notiz gespeichert: {line.strip()}")


def main() -> int:
    global LOG_FILE, HEOS_PORT
    ap = argparse.ArgumentParser(description="HEOS probe (read-only)")
    ap.add_argument("--host", help="IP of any HEOS device (skips discovery)")
    ap.add_argument("--player", help="player name (part of it) or pid to monitor")
    ap.add_argument("--poll", type=float, default=15.0, help="poll fallback interval in s")
    ap.add_argument("--no-image-check", action="store_true", help="do not download covers")
    ap.add_argument("--discover-only", action="store_true")
    ap.add_argument("--port", type=int, default=HEOS_PORT, help=argparse.SUPPRESS)
    ap.add_argument("--log-dir", default="logs")
    args = ap.parse_args()

    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    LOG_FILE = log_dir / f"heos_probe_{dt.datetime.now():%Y%m%d_%H%M%S}.jsonl"
    out(f"Log-Datei: {LOG_FILE}")

    host = args.host
    if not host or args.discover_only:
        out("Suche HEOS-Geraete per SSDP (ca. 4 s) ...")
        devices = ssdp_discover()
        log_raw("discovery", devices)
        if not devices:
            out("Keine Geraete gefunden. Tipp: IP des Geraets in der HEOS-App unter "
                "Einstellungen > Meine Geraete > (Geraet) > Erweitert nachsehen und --host nutzen.")
            return 1
        for d in devices:
            print(f"  {d['ip']:15}  {d.get('friendlyName', '?')!r}  model={d.get('modelName', '?')!r}")
        if args.discover_only:
            return 0
        host = host or devices[0]["ip"]

    HEOS_PORT = args.port
    probe = Probe(host, args.player, args.poll, not args.no_image_check)
    try:
        asyncio.run(probe.run_forever())
    except KeyboardInterrupt:
        out("Beendet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
