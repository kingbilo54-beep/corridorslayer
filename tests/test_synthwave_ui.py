"""Checks for the shared visual styles and menu frame cache."""
import hashlib
import json
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main
import ui_kit
from animated_gif import AnimatedGifBackground


class SynthwaveUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.font.init()
        if not pygame.display.get_surface():
            pygame.display.set_mode((960, 540))

    def tearDown(self):
        ui_kit.set_screen(960, 540)

    def test_bundled_font_and_license_hashes(self):
        root = Path(ui_kit.__file__).resolve().parent / "ui_fonts"
        sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
        for name, info in sources.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(),
                                 info["sha256"])
        for role, path in ui_kit._DISPLAY_FILES.items():
            self.assertTrue(path.is_file())
            self.assertGreater(ui_kit.display_font(role, 18).get_height(), 0)

    def test_glass_states_are_cached_and_distinct(self):
        args = (130, 48, ui_kit.NEON_PINK)
        idle = ui_kit._neon_skin(*args, "idle", 16, 9)
        self.assertIs(idle, ui_kit._neon_skin(*args, "idle", 16, 9))
        disabled = ui_kit._neon_skin(*args, "disabled", 16, 9)
        self.assertNotEqual(pygame.image.tobytes(idle, "RGBA"),
                            pygame.image.tobytes(disabled, "RGBA"))

    def test_two_line_labels_fit_at_supported_scales(self):
        for size in ((960, 540), (1280, 720), (960, 540)):
            with self.subTest(size=size):
                ui_kit.set_screen(*size)
                rect = pygame.Rect(10, 10, ui_kit.u(220), ui_kit.u(52))
                surface = pygame.Surface((rect.right + 10, rect.bottom + 10))
                label, sub = ui_kit._draw_stacked_button_labels(
                    surface, rect, "FORTRESS-INNENAUSBAU", "Räume und Upgrades",
                    rect.w - ui_kit.u(12), 15, 10, ui_kit.WHITE, ui_kit.MUTED)
                self.assertTrue(rect.contains(label))
                self.assertTrue(rect.contains(sub))
                self.assertLessEqual(label.bottom, sub.top)

    def test_text_cache_survives_frames_and_invalidates_on_resize(self):
        ui_kit.set_screen(960, 540)
        font = pygame.font.Font(None, 20)
        target = pygame.Surface((160, 90))
        ui_kit.text(target, "Pilot", font, (255, 255, 255), (0, 0))
        ui_kit.set_screen(960, 540)
        ui_kit.text(target, "Pilot", font, (255, 255, 255), (0, 0))
        self.assertGreater(ui_kit._label_image.cache_info().hits, 0)
        ui_kit.set_screen(540, 960)
        self.assertEqual(ui_kit._label_image.cache_info().currsize, 0)
        ui_kit.set_screen(960, 540)

    def test_menu_cache_matches_alpha_composite_and_is_bounded(self):
        ui_kit.set_screen(160, 90)
        target = pygame.Surface((160, 90)).convert()
        frames = []
        for color in ((220, 40, 100, 120), (20, 180, 90, 180), (70, 30, 240, 80)):
            frame = pygame.Surface((160, 90), pygame.SRCALPHA)
            frame.fill(color)
            frames.append(frame)
        game = main.Game.__new__(main.Game)
        game._menu_gif_path = "test.gif"
        game.menu_gif = AnimatedGifBackground(frames, [1, 1, 1])
        game._menu_backdrop_cache = main.OrderedDict()
        game._motes = []
        with mock.patch.object(main, "SCREEN", target):
            for idx in range(3):
                game.elapsed = idx + 0.1
                expected = pygame.Surface((160, 90)).convert()
                expected.fill(main.VOID)
                _, frame = game.menu_gif.surface_at(game.elapsed, (160, 90))
                expected.blit(frame, (0, 0))
                ui_kit.overlay(expected, 96)
                game._draw_menu_backdrop()
                self.assertEqual(pygame.image.tobytes(target, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))
            self.assertEqual(len(game._menu_backdrop_cache), 2)


if __name__ == "__main__":
    unittest.main()
