import unittest
from pathlib import Path


class TechnicalChecks(unittest.TestCase):
    def test_asset_roots(self):
        import main
        import pve_system
        import shield_gfx
        root = Path(main.__file__).resolve().parent
        for path in (main.ENEMY_FOLDER, main.MODULE_FOLDER, main.KANONEN_FOLDER,
                     pve_system.ENEMY_FOLDER, *shield_gfx._SEARCH_DIRS):
            self.assertTrue(Path(path).resolve().is_relative_to(root))
        self.assertEqual(main.ENEMY_FOLDER, pve_system.ENEMY_FOLDER)
        self.assertTrue(Path(main.BOSS_ART_FOLDER).is_dir())

    def test_hud_names(self):
        import pve_system as pve
        import campaign_system as campaign
        seen = set()
        for sector in range(1, 16):
            for stage in (5, 10, 15):
                c = pve.PvECombat(is_idle=False, campaign_id=sector, stage_id=stage)
                c._spawn_single_enemy()
                kind = campaign.boss_type_for(sector, stage)
                if kind is None:
                    self.assertTrue(c.enemies[-1].is_elite)
                    self.assertIsNone(c.boss_ref)
                    continue
                seen.add(kind)
                self.assertEqual(c.boss_ref.name, pve.BOSS_NAMES[kind])
                self.assertEqual(c.boss_name, c.boss_ref.name)
                self.assertNotIn("_", c.boss_name)
        self.assertEqual(seen, set(pve.BOSS_NAMES))

    def test_runtime_manifest(self):
        from tools.check_runtime_files import required
        paths = required()
        self.assertEqual(len([x for x in paths if x.suffix == ".bgpack"]), 45)
        for path in paths:
            self.assertTrue(path.is_file(), str(path))

    def test_docs(self):
        from collections import Counter
        import re
        root = Path(__file__).resolve().parents[1]
        for doc in ("MASTER_ROADMAP.md", "README.md", "ROADMAP_2_BACKLOG.md", "reports/TEC_01_08.md"):
            path = root / doc
            text = path.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)#]+)", text):
                if not link.startswith(("https://", "http://")):
                    self.assertTrue((path.parent / link).exists(), link)
        text = (root / "MASTER_ROADMAP.md").read_text(encoding="utf-8")
        rows = re.findall(r"^- \*\*([A-Z]+-\d+):.*? — (.*?) ·", text, re.M)
        self.assertEqual(len(set(identifier for identifier, _ in rows)), len(rows))
        for status, n in Counter(value for _, value in rows).items():
            self.assertIn(f"| {status} | {n} |", text)

    def test_audio_worker(self):
        import pygame
        import threading
        import time
        from unittest.mock import patch
        import corridor_score
        from corridor_fm import Radio
        pygame.mixer.init()
        radio = Radio()
        original = corridor_score.render
        ids = []
        def check(*args):
            ids.append(threading.get_ident())
            return original(*args)
        try:
            with patch.object(corridor_score, "render", check):
                deadline = time.monotonic()+2
                while radio.blocks < 2 and time.monotonic() < deadline:
                    radio.update()
                    time.sleep(.002)
                self.assertGreaterEqual(radio.blocks, 2)
                self.assertNotIn(threading.get_ident(), ids)
                self.assertLessEqual(len(radio._meter), 2)
        finally:
            radio.close()
        self.assertIsNone(radio._worker)

    def test_video_and_menu_stream(self):
        import main
        import pygame
        from animated_gif import MenuGif
        root = Path(main.__file__).resolve().parent
        stream = main.load_video_frames(str(root/"intro2.mp4"))
        if stream:
            self.assertIsNone(stream.decoder)
            frame = stream[0]
            self.assertIs(frame, stream[0])
            self.assertIsNot(frame, stream[1])
            stream.close()
            self.assertIsNone(stream.cached)
        gif = MenuGif(root/"Bruecke_Hyperlapse_Loop.gif")
        try:
            first = gif.surface_at(0, (640, 360))[1]
            self.assertEqual(first.get_size(), (640, 360))
            self.assertNotEqual(pygame.image.tobytes(first, "RGB"),
                                pygame.image.tobytes(gif.surface_at(.8, (640, 360))[1], "RGB"))
        finally:
            gif.close()

    def test_android_paths(self):
        import os
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import save_store
        import modular_ship_renderer
        with TemporaryDirectory() as root, patch.dict(os.environ, {
                "ANDROID_PRIVATE": root, "XDG_DATA_HOME": str(Path(root)/"old")}, clear=True):
            self.assertTrue(modular_ship_renderer.mobile_default())
            self.assertEqual(save_store.user_data_dir(), Path(root)/"corridor-slayer")
            old = Path(root)/"old"/"corridor-slayer"
            old.mkdir(parents=True)
            self.assertEqual(save_store.user_data_dir(), old)
            os.environ["CS_DATA_DIR"] = str(Path(root)/"explicit")
            self.assertEqual(save_store.user_data_dir(), Path(root)/"explicit")

    def test_mobile_touch(self):
        import pygame
        import main
        import ui_kit as ui
        from unittest.mock import patch, Mock
        game = main.Game.__new__(main.Game)
        game._active_finger = None
        game.elapsed = 1.
        game._press = Mock()
        game._release = Mock()
        pygame.init()
        old = ui._ROTATE
        try:
            for size in ((640, 360), (360, 640), (720, 1280), (1080, 2340), (1920, 1080)):
                for rotation in (-90, 90):
                    ui._ROTATE = rotation
                    pygame.display.set_mode(size)
                    ui.begin_frame()
                    game._press.reset_mock()
                    game._release.reset_mock()
                    def event(kind, ident):
                        return pygame.event.Event(kind, x=1., y=1., finger_id=ident, touch_id=1)
                    events = [event(pygame.FINGERDOWN, 1), event(pygame.FINGERDOWN, 2),
                              event(pygame.FINGERUP, 2), event(pygame.FINGERUP, 1),
                              pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(0, 0), button=1, touch=True)]
                    with patch("pygame.event.get", return_value=events):
                        game.handle_events()
                    game._press.assert_called_once()
                    game._release.assert_called_once_with(*game._press.call_args.args)
                    self.assertTrue(pygame.Rect(0, 0, ui.W, ui.H).collidepoint(game._press.call_args.args[0]))
                    self.assertIsNone(game._active_finger)
                    ui.end_frame()
        finally:
            ui._ROTATE = old
            pygame.display.set_mode((960, 540))
            ui.begin_frame()
