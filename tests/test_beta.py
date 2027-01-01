"""Beta data isolation and first-run checks without production profiles."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import beta_launcher
from beta_diagnostics import Diagnostics
from save_slots import SaveSlots


class BetaTests(unittest.TestCase):
    def test_lich_dragon_arena_art_is_packaged(self):
        from tools.build_beta import assets
        path = Path("enemys/eney_lich_dragon/boss_lich_dragon_idle_8frames_1024x420.png")
        for platform in ("windows", "android"):
            self.assertIn(path, assets(platform))

    def test_mobile_enemy_canvas_matches_runtime(self):
        import pygame
        import normal_enemy_assets as art
        from tools.build_beta import mobile_enemies

        kind = "lancer"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / art.ROOT.name
            (root / ("enemy_" + kind)).mkdir(parents=True)
            with patch.dict(art.PROFILES, {kind: art.PROFILES[kind]}, clear=True):
                mobile_enemies(Path(tmp))
                for state in ("idle", "move", "attack", "hurt", "death"):
                    expected = art.clip(kind, state)
                    with patch.object(art, "ROOT", root):
                        actual = art.clip.__wrapped__(kind, state)
                    self.assertEqual(len(expected), len(actual))
                    for a, b in zip(expected, actual):
                        self.assertEqual(a.get_size(), b.get_size())
                        self.assertEqual(pygame.image.tobytes(a, "RGBA"), pygame.image.tobytes(b, "RGBA"))

    def test_mobile_motion_cells_keep_anchor_and_frame_order(self):
        from PIL import Image
        from tools.build_beta import mobile_poses

        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            folder = game / "boss_battle_spritesheets/bosses_V3_motion_poses/sample"
            folder.mkdir(parents=True)
            manifest = folder / "test_manifest.json"
            clip = {"frame_count": 2, "frame_size": [800, 400], "anchor_px": [200, 320],
                    "scale_width": 600, "sheet": "poses.png"}
            manifest.write_text(json.dumps({"walk": clip}), encoding="utf-8")
            sheet = Image.new("RGBA", (1600, 400), "red")
            sheet.paste("blue", (800, 0, 1600, 400))
            sheet.save(folder / "poses.png")
            mobile_poses(game)
            result = json.loads(manifest.read_text(encoding="utf-8"))["walk"]
            self.assertEqual(result["frame_size"], [640, 320])
            self.assertEqual(result["anchor_px"], [160, 256])
            self.assertEqual(result["scale_width"], 480)
            with Image.open(folder / "poses.png") as reduced:
                self.assertEqual(reduced.size, (1280, 320))
                self.assertEqual(reduced.getpixel((639, 100)), (255, 0, 0, 255))
                self.assertEqual(reduced.getpixel((640, 100)), (0, 0, 255, 255))

    def test_large_enemy_resample_uses_mobile_path_once(self):
        import pygame
        import mobile_assets
        import normal_enemy_assets as art

        art._scaled_frame.cache_clear()
        self.addCleanup(art._scaled_frame.cache_clear)
        sprite = pygame.Surface((314, 368), pygame.SRCALPHA)
        with patch.object(art, "clip", return_value=(sprite,)), \
                patch.object(mobile_assets, "APK", "test"), \
                patch.object(mobile_assets, "resize", wraps=mobile_assets.resize) as resize:
            first = art.scaled_frame("lancer", "move", 0, False, .875)
            second = art.scaled_frame("lancer", "move", 0, False, .875)
            self.assertIs(first, second)
            self.assertEqual(first.get_size(), (274, 322))
            resize.assert_called_once()

    def test_shield_pulse_cache_survives_menu_cache_eviction(self):
        import pygame
        import main
        import mobile_assets
        from collections import OrderedDict

        game = main.Game.__new__(main.Game)
        game._fit_cache = {}
        game._shield_cache = OrderedDict()
        image = pygame.Surface((96, 96), pygame.SRCALPHA)
        with patch.object(main.shield_gfx, "image_for", return_value=image), \
                patch.object(mobile_assets, "resize", wraps=mobile_assets.resize) as resize:
            for _ in range(2):
                for size in range(240, 254):
                    game._fit_cache.clear()
                    result = game._shgfx_scaled(15, size)
                    self.assertEqual(result.get_size(), (size, size))
                    self.assertEqual(result.get_alpha(), 200)
            self.assertEqual(resize.call_count, 14)
            for size in range(254, 260):
                game._shgfx_scaled(15, size)
            self.assertEqual(len(game._shield_cache), 16)

    def test_mobile_background_overlay_matches_sdl(self):
        import pygame
        from io import BytesIO
        from PIL import Image
        import mobile_assets
        from campaign_backgrounds import _decode

        data = BytesIO()
        Image.new("RGB", (37, 19), (37, 128, 233)).save(data, "JPEG")
        with patch.object(mobile_assets, "APK", "test"), \
                patch("campaign_backgrounds.read_frame", return_value=data.getvalue()):
            for size in ((37, 19), (19, 37)):
                raw = _decode(None, None, 0, size)
                self.assertEqual(raw.get_bitsize(), 32)
                for alpha in (28, 42, 96, 112):
                    expected = pygame.Surface(size)
                    expected.blit(raw, (0, 0))
                    overlay = pygame.Surface(size, pygame.SRCALPHA)
                    overlay.fill((0, 0, 0, alpha))
                    expected.blit(overlay, (0, 0))
                    actual = _decode(None, None, 0, size, alpha)
                    self.assertEqual(pygame.image.tobytes(expected, "RGB"),
                                     pygame.image.tobytes(actual, "RGB"))

    def test_mobile_gif_pack_preserves_timing_and_uses_apk(self):
        import time
        import zipfile
        from PIL import Image
        import mobile_assets
        from animated_gif import PackedGif
        from tools.build_beta import mobile_animation

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = [Image.new("RGB", (32, 18), color) for color in ("red", "green", "blue")]
            gif = root / "cycle.gif"
            frames[0].save(gif, save_all=True, append_images=frames[1:], duration=[40, 100, 60])
            pack = root / "cycle.bgpack"
            mobile_animation(gif, pack)
            apk = root / "assets.apk"
            with zipfile.ZipFile(apk, "w") as archive:
                archive.write(pack, "assets/cs/cycle.bgpack")
            pack.write_bytes(b"")
            with patch.object(mobile_assets, "ROOT", root), patch.object(mobile_assets, "APK", apk):
                player = PackedGif(pack)
                try:
                    player.surface_at(0, (32, 18))
                    self.assertEqual(player.worker.info.ends_ms, (40, 140, 200))
                    limit = time.monotonic() + 2
                    while player.worker.decoded < 3 and time.monotonic() < limit:
                        time.sleep(.005)
                    self.assertEqual(player.worker.decoded, 3)
                    for elapsed, index in ((0, 0), (.04, 1), (.14, 2), (.2, 0)):
                        current, image = player.surface_at(elapsed, (32, 18))
                        self.assertEqual(current, index)
                        self.assertEqual(image.get_size(), (32, 18))
                    self.assertEqual(player.worker.decoded, 3)
                finally:
                    playback = player.worker
                    player.close()
                    if playback is not None:
                        playback.worker.join(timeout=5)
                        self.assertFalse(playback.worker.is_alive())
                    mobile_assets._archive().close()
                    mobile_assets._archive.cache_clear()

    def test_isolated_directories(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                "CS_DATA_DIR": str(Path(tmp) / "production"), "LOCALAPPDATA": tmp}, clear=True):
            self.assertEqual(beta_launcher.beta_directory(), Path(tmp) / "Corridor Slayer Beta")
            os.environ["ANDROID_PRIVATE"] = tmp
            self.assertEqual(beta_launcher.beta_directory(), Path(tmp) / "corridor-slayer-beta")

    def test_profiles_are_seeded_only_once(self):
        from module_system import FortressModules
        from skilltree_v2 import live_profile
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = Path(tmp)
            with patch.dict(os.environ, {"CS_DATA_DIR": str(root), "CS_BETA": "1"}):
                beta_launcher.prepare(root)
                slots = SaveSlots(root, root)
                for slot, hull in enumerate((1, 8, 12), 1):
                    modules = FortressModules(save_path=slots.paths(slot)[0])
                    self.assertIsNone(modules.load_error)
                    self.assertEqual(modules.ship_hull_level, hull)
                    live_profile.load_state(modules.skilltree_state)
                modules.credits += 34
                self.assertTrue(modules.save())
                before = slots.paths(3)[0].read_bytes()
                slots.delete(2, confirmed=True)
                beta_launcher.prepare(root)
                self.assertFalse(slots.exists(2))
                self.assertEqual(before, slots.paths(3)[0].read_bytes())

    def test_android_slow_frame_keeps_elapsed_time_in_small_steps(self):
        import main
        game = main.Game.__new__(main.Game)
        game.elapsed = game.message_timer = game._fade = 0.
        steps = []
        game.update = steps.append
        with patch.object(main, "IS_ANDROID", True):
            for _ in range(5):
                game._advance_frame(.2)
        self.assertAlmostEqual(game.elapsed, 1.)
        self.assertAlmostEqual(sum(steps), 1.)
        self.assertLessEqual(max(steps), 1 / 30)
        self.assertEqual(len(steps), 30)

    def test_diagnostics_do_not_use_the_debug_mode(self):
        with patch.dict(os.environ, {"CS_DIAGNOSTICS": "0"}):
            diagnostics = Diagnostics()
            self.assertFalse(diagnostics.enabled)
            diagnostics.toggle()
            self.assertTrue(diagnostics.enabled)
            diagnostics.samples.append(16.7)
            diagnostics.toggle()
            self.assertFalse(diagnostics.enabled)
            self.assertFalse(diagnostics.samples)
