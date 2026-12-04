"""Tiny fake HEOS CLI server for offline tests (simulation, not a real device).

Response formats follow the HEOS CLI protocol specification. Real payloads may
differ; see docs/HEOS_TEST_RESULTS.md for values observed on real hardware.
"""

from __future__ import annotations

import asyncio
import json
import urllib.parse

SPOTIFY_SONG = {
    "type": "song", "song": "Song A", "album": "Album A", "artist": "Artist A",
    "image_url": "", "album_id": "a1", "mid": "spotify:track:1", "qid": 1, "sid": 4,
}
RADIO = {
    "type": "station", "song": "", "station": "Radio Test", "album": "", "artist": "",
    "image_url": "", "album_id": "", "mid": "s12345", "qid": 1, "sid": 3,
}


class FakeHeos:
    def __init__(self) -> None:
        self.media = dict(SPOTIFY_SONG)
        self.state = "play"
        self.clients: list[asyncio.StreamWriter] = []
        self.registered: set[asyncio.StreamWriter] = set()
        self.emit_events = True
        self.server: asyncio.AbstractServer | None = None

    async def start(self, port: int = 0) -> int:
        self.server = await asyncio.start_server(self._handle, "127.0.0.1", port)
        return self.server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        for w in list(self.clients):
            w.close()
        if self.server:
            self.server.close()
            await self.server.wait_closed()

    def drop_clients(self) -> None:
        """Simulate a network interruption."""
        for w in list(self.clients):
            w.close()

    @staticmethod
    def _send(w: asyncio.StreamWriter, command: str, message: str = "", payload=None,
              result: str = "success") -> None:
        msg: dict = {"heos": {"command": command, "result": result, "message": message}}
        if payload is not None:
            msg["payload"] = payload
        w.write((json.dumps(msg) + "\r\n").encode())

    def _event(self, command: str, message: str) -> None:
        if not self.emit_events:
            return
        for w in list(self.registered):
            w.write((json.dumps({"heos": {"command": command, "message": message}}) + "\r\n").encode())

    def set_media(self, media: dict) -> None:
        self.media = dict(media)
        self._event("event/player_now_playing_changed", "pid=1")

    def set_state(self, state: str) -> None:
        self.state = state
        self._event("event/player_state_changed", f"pid=1&state={state}")

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.clients.append(writer)
        try:
            while True:
                line = await reader.readuntil(b"\r\n")
                uri = urllib.parse.urlparse(line.decode().strip())
                cmd = uri.netloc + uri.path
                q = uri.query
                if cmd == "player/get_players":
                    self._send(writer, cmd, "", [
                        {"name": "Wohnzimmer", "pid": 1, "model": "HEOS 5", "version": "1",
                         "ip": "127.0.0.1", "network": "wifi", "lineout": 0},
                        {"name": "Kueche", "pid": 2, "model": "HEOS 1", "version": "1",
                         "ip": "127.0.0.2", "network": "wifi", "lineout": 0},
                    ])
                elif cmd == "group/get_groups":
                    self._send(writer, cmd, "", [])
                elif cmd == "browse/get_music_sources":
                    self._send(writer, cmd, "", [{"name": "Spotify", "sid": 4, "type": "music_service",
                                                  "available": "true"}])
                elif cmd == "system/register_for_change_events":
                    self.registered.add(writer)
                    self._send(writer, cmd, "enable=on")
                elif cmd == "player/get_now_playing_media":
                    # emulate the 'command under process' interim answer once
                    self._send(writer, cmd, f"command under process&{q}")
                    self._send(writer, cmd, q, self.media)
                elif cmd == "player/get_play_state":
                    self._send(writer, cmd, f"{q}&state={self.state}")
                elif cmd == "system/heart_beat":
                    self._send(writer, cmd)
                else:
                    self._send(writer, cmd, "eid=1&text=unknown command", result="fail")
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            self.registered.discard(writer)
            if writer in self.clients:
                self.clients.remove(writer)
            writer.close()
