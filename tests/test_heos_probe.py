"""Simulated tests for tools/heos_probe.py against the fake HEOS server.

Run: python3 -m unittest discover -s tests -v
These tests do NOT prove behaviour on a real HEOS device.
"""

from __future__ import annotations

import asyncio
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import heos_probe  # noqa: E402
from fake_heos import RADIO, FakeHeos  # noqa: E402


class ParseTests(unittest.TestCase):
    def test_parse_message(self):
        self.assertEqual(heos_probe.parse_message("pid=1&state=play"), {"pid": "1", "state": "play"})
        self.assertEqual(heos_probe.parse_message("name=A%26B%3DC"), {"name": "A&B=C"})
        self.assertEqual(heos_probe.parse_message(""), {})

    def test_source_name(self):
        self.assertEqual(heos_probe.source_name(4), "Spotify")
        self.assertIn("unknown", heos_probe.source_name(999))


class ProbeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.fake = FakeHeos()
        heos_probe.HEOS_PORT = await self.fake.start()
        heos_probe.LOG_FILE = None
        heos_probe.HEARTBEAT_INTERVAL = 0.2
        self.buf = io.StringIO()
        self.probe = heos_probe.Probe("127.0.0.1", "Wohnzimmer", poll_interval=0.3, check_images=False)

    async def asyncTearDown(self):
        await self.fake.stop()

    async def run_probe(self, actions, seconds):
        with contextlib.redirect_stdout(self.buf):
            task = asyncio.create_task(self.probe.run_forever())
            await asyncio.sleep(0.3)
            for act in actions:
                act()
                await asyncio.sleep(0.4)
            await asyncio.sleep(seconds)
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        return self.buf.getvalue()

    async def test_events_title_and_state(self):
        text = await self.run_probe([
            lambda: self.fake.set_media({**self.fake.media, "song": "Song B", "mid": "spotify:track:2"}),
            lambda: self.fake.set_state("pause"),
            lambda: self.fake.set_media(RADIO),
        ], 0.2)
        self.assertEqual(self.probe.pid, 1)
        self.assertIn("'Song B'", text)
        self.assertIn("play -> pause", text)
        self.assertIn("station='Radio Test'", text)
        self.assertNotIn("NICHT gemeldet", text)

    async def test_poll_fallback_detects_missed_change(self):
        self.fake.emit_events = False
        text = await self.run_probe([
            lambda: self.fake.set_media({**self.fake.media, "song": "Silent Change"}),
        ], 0.5)
        self.assertIn("'Silent Change'", text)
        self.assertIn("NICHT gemeldet", text)

    async def test_reconnect(self):
        heos_probe_sleep = asyncio.sleep

        async def fast_sleep(s, *a, **k):
            return await heos_probe_sleep(min(s, 0.1), *a, **k)

        heos_probe.asyncio.sleep = fast_sleep
        try:
            text = await self.run_probe([self.fake.drop_clients], 0.5)
        finally:
            heos_probe.asyncio.sleep = heos_probe_sleep
        self.assertGreaterEqual(text.count("Verbunden."), 2)


if __name__ == "__main__":
    unittest.main()
