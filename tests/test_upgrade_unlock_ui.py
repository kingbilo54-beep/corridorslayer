import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main
import ui_kit
from module_system import FortressModules


class UpgradeUnlockUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.font.init()
        if not pygame.display.get_surface():
            pygame.display.set_mode((960, 540))

    def tearDown(self):
        ui_kit.set_screen(960, 540)

    def test_locked_requirements_render_and_do_not_purchase(self):
        game = main.Game.__new__(main.Game)
        game.modules = FortressModules(persistence_enabled=False)
        game.modules.cosmetic_hull = 11
        game.state = game.RESEARCH
        game._ptr = None
        game._upgrade_panel = ("ship", None)
        quote = game.modules.upgrade_quote("ship")
        for width, height in ((960, 540), (1280, 720)):
            with self.subTest(size=(width, height)):
                ui_kit.set_screen(width, height)
                surface = pygame.Surface((width, height))
                drawn = []
                original_text = main.text

                def record_text(surface, value, font, color, pos, *args, **kwargs):
                    drawn.append((value, color, pos[1] + font.get_height()))
                    return original_text(surface, value, font, color, pos, *args, **kwargs)

                with mock.patch.object(main, "SCREEN", surface), \
                        mock.patch.object(main, "text", side_effect=record_text):
                    game._draw_upgrade_requirements()
                for row in quote.requirements:
                    matches = [entry for entry in drawn if entry[0] == row.text()]
                    self.assertEqual(len(matches), 1)
                    self.assertEqual(matches[0][1], main.GREEN if row.met else main.RED)
                    self.assertLessEqual(matches[0][2], game._ui["req_buy"].rect.top)
                self.assertFalse(game._ui["req_buy"].enabled)
                with mock.patch.object(main.SFX, "play"):
                    game._fire("req_buy")
                self.assertEqual(game.modules.ship_hull_level, 11)
                self.assertIsNotNone(game._upgrade_panel)
        with mock.patch.object(main.SFX, "play"):
            center = game._ui["req_close"].rect.center
            game._press(center)
            game._release(center)
        self.assertIsNone(game._upgrade_panel)

    def test_shipyard_requirement_heading_does_not_overlap_cost(self):
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.dict(os.environ, {"CS_DATA_DIR": directory}):
            game = main.Game()
            game.state = game.RESEARCH
            ui_kit.set_screen(960, 540)
            surface = pygame.Surface((960, 540))
            drawn = []
            original_text = main.text

            def record_text(surface, value, font, color, pos, *args, **kwargs):
                drawn.append((value, pos[1], pos[1] + font.get_height()))
                return original_text(surface, value, font, color, pos, *args, **kwargs)

            with mock.patch.object(main, "SCREEN", surface), \
                    mock.patch.object(main, "text", side_effect=record_text):
                game.draw_research()
            cost = next(item for item in drawn if item[0].startswith("Kosten:"))
            heading = next(item for item in drawn if item[0] == "VORAUSSETZUNGEN")
            self.assertLessEqual(cost[2], heading[1])
            self.assertTrue(any(item[0] == "Spielerlevel: 1 / 1" for item in drawn))


if __name__ == "__main__":
    unittest.main()
