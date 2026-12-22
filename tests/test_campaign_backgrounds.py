import os
import gc
from pathlib import Path
import tempfile
import time
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from PIL import Image

import campaign_system as campaign
from campaign_bg_pack import read_index, read_frame
from campaign_backgrounds import CampaignBackgroundRenderer, FRAME_CACHE_BYTES
from tools.build_campaign_bg_packs import build_one


ROOT = Path(__file__).resolve().parents[1]


class CampaignBackgroundTests(unittest.TestCase):
    def test_all_stages_use_their_own_pack_and_original(self):
        sources, packs = set(), set()
        for sector in range(1, 16):
            for stage in range(1, 16):
                source = ROOT / campaign.planet_background_path(sector, stage)
                pack = ROOT / campaign.planet_background_pack_path(sector, stage)
                self.assertTrue(source.is_file(), source)
                self.assertTrue(pack.is_file(), pack)
                self.assertNotEqual(source.name, "bg_world.jpg")
                with pack.open("rb") as stream:
                    info = read_index(stream)
                    self.assertGreater(len(info.frames), 1)
                    self.assertEqual(info.source_size, source.stat().st_size)
                    self.assertTrue(read_frame(stream, info, 0).startswith(b"\xff\xd8"))
                sources.add(source)
                packs.add(pack)
        self.assertEqual(len(sources), 45)
        self.assertEqual(len(packs), 45)

    def test_timing_resize_switch_and_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, pack, fallback = root / "source.gif", root / "a.bgpack", root / "fallback.jpg"
            frames = [Image.new("RGB", (32, 18), c) for c in ("red", "green", "blue")]
            frames[0].save(source, save_all=True, append_images=frames[1:],
                           duration=[40, 80, 120], loop=0)
            frames[0].save(fallback)
            build_one((1, 1, str(source), str(pack)))
            renderer = CampaignBackgroundRenderer()
            try:
                first = renderer.surface(pack, fallback, 10.0, (64, 36), source)
                self.assertEqual(first.get_size(), (64, 36))
                playback = renderer.playback
                self.assertEqual([playback.index_at(ms) for ms in (0, 39, 40, 119, 120, 239, 240)],
                                 [0, 0, 1, 1, 2, 2, 0])
                deadline = time.monotonic() + 2
                while len(playback.cache) < 3 and time.monotonic() < deadline:
                    time.sleep(.005)
                second = renderer.surface(pack, fallback, 10.05, (64, 36), source)
                self.assertGreater(second.get_at((10, 10)).g, 70)
                renderer.surface(pack, fallback, 10.13, (80, 45), source)
                self.assertEqual(renderer.started, 10.0)
                self.assertTrue(playback.stopped)
                self.assertLessEqual(renderer.playback.peak_bytes, FRAME_CACHE_BYTES)
                renderer.surface(root / "missing.bgpack", fallback, 11, (64, 36))
                self.assertIsNone(renderer.playback)
                self.assertIsNotNone(renderer.fallback_surface)
            finally:
                renderer.close()

    def test_missing_and_invalid_stage_never_use_world_map(self):
        self.assertIsNone(campaign.planet_background_path(0, 1))
        self.assertIsNone(campaign.planet_background_path(1, 16))
        self.assertIn("ozean_welt_bg", campaign.planet_background_path(13, 1))

    def test_corrupt_first_frame_uses_local_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, pack, fallback = root / "source.gif", root / "bad.bgpack", root / "fallback.jpg"
            frames = [Image.new("RGB", (16, 9), c) for c in ("red", "blue")]
            frames[0].save(source, save_all=True, append_images=frames[1:], duration=50, loop=0)
            frames[0].save(fallback)
            build_one((1, 1, str(source), str(pack)))
            with pack.open("r+b") as stream:
                info = read_index(stream)
                stream.seek(info.frames[0].offset)
                stream.write(b"invalid jpeg")
            renderer = CampaignBackgroundRenderer()
            try:
                surface = renderer.surface(pack, fallback, 0, (32, 18), source)
                self.assertIsNone(renderer.playback)
                self.assertEqual(surface.get_size(), (32, 18))
                self.assertGreater(surface.get_at((8, 8)).r, 200)
            finally:
                renderer.close()

    def test_discarded_renderer_stops_prefetch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, pack = root / "source.gif", root / "test.bgpack"
            frames = [Image.new("RGB", (16, 9), c) for c in ("red", "blue")]
            frames[0].save(source, save_all=True, append_images=frames[1:], duration=50, loop=0)
            build_one((1, 1, str(source), str(pack)))
            renderer = CampaignBackgroundRenderer()
            renderer.surface(pack, source, 0, (32, 18))
            playback = renderer.playback
            del renderer
            gc.collect()
            playback.worker.join(timeout=1)
            self.assertTrue(playback.stopped)
            self.assertFalse(playback.worker.is_alive())


if __name__ == "__main__":
    unittest.main()
