"""Shipyard previews, purchase paths and responsive layouts."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main
import module_system
import shipyard_preview
import ui_kit


class ShipyardComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((960, 540))
        cls.temp = tempfile.TemporaryDirectory(prefix="cs_shipyard_", ignore_cleanup_errors=True)
        cls.env = patch.dict(os.environ, {"CS_DATA_DIR": cls.temp.name})
        cls.env.start()
        cls.game = main.Game()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.temp.cleanup()

    def setUp(self):
        game = self.game
        game.modules = module_system.FortressModules(persistence_enabled=False)
        game.modules.credits = 10**9
        game.modules.data_cores = 100
        game.modules.completed_stages = [(1, stage) for stage in range(1, 4)]
        game.modules.rpg_raw = {"progress": {"level": 50}}
        game.skills.levels = {"tec_synergie": 2, "waffen_rate": 2, "ener_taktik": 1}
        game.sel_module = "kanonen"
        game.state = game.RESEARCH
        game._fortress_nav_stack = ["ship"]
        game._upgrade_panel = None
        game._sync_modules_to_combat(new_round=True)
        ui_kit.set_screen(960, 540)

    def tearDown(self):
        pygame.display.set_mode((960, 540))
        ui_kit.begin_frame()

    def test_preview_matches_each_real_purchase_without_mutating_live_state(self):
        game = self.game
        game.modules.cosmetic_hull = 2  # All level-two modules fit this hull.
        for key in game.modules.modules:
            with self.subTest(module=key):
                original_level = game.modules.get(key).level
                before_credits = game.modules.credits
                before_hp = game.pve.player_hp
                before_gear = dict(game.pve.gear_mods)
                metrics = shipyard_preview.comparison(game, "module", key)
                self.assertEqual(game.modules.get(key).level, original_level)
                self.assertEqual(game.modules.credits, before_credits)
                self.assertEqual(game.pve.player_hp, before_hp)
                self.assertEqual(game.pve.gear_mods, before_gear)
                game._fire("mod_" + key)
                self.assertEqual(game.sel_module, key)
                with patch.object(main.SFX, "play"):
                    game._fire("res_upgrade")
                self.assertEqual(game.modules.get(key).level, original_level + 1)
                actual = shipyard_preview._values(game.pve, "module", key)
                for metric, (_, value, _, _) in zip(metrics, actual):
                    self.assertAlmostEqual(metric.following, value)

    def test_late_preview_shows_new_hull_and_weapon_values(self):
        game = self.game
        from skilltree_v2 import live_profile
        self.addCleanup(setattr, game, "skill_v2_profile", game.skill_v2_profile)
        game.skill_v2_profile = live_profile.load_state(live_profile.new_state("tec11-preview"))
        game.modules.cosmetic_hull = 12
        for key in game.modules.modules:
            game.modules.get(key).level = 15
        game.modules.get("huelle").level = 26
        game.modules.get("kanonen").level = 14
        game._sync_modules_to_combat(new_round=True, prepare_visuals=False)
        hull = shipyard_preview.comparison(game, "module", "huelle")[0]
        cannon, _, drones = shipyard_preview.comparison(game, "module", "kanonen")
        self.assertAlmostEqual(hull.current, game.pve.max_player_hp)
        self.assertAlmostEqual(cannon.current, game.pve.cannon_damage)
        self.assertAlmostEqual(drones.current, game.pve.drone_dps())
        self.assertAlmostEqual(cannon.following / cannon.current, 1.45)
        self.assertAlmostEqual(drones.following / drones.current, 1.65)
        game.modules.get("huelle").level = 27
        game.modules.get("kanonen").level = 15
        game._sync_modules_to_combat(new_round=True, prepare_visuals=False)
        self.assertAlmostEqual(hull.following, game.pve.max_player_hp)
        self.assertAlmostEqual(cannon.following, game.pve.cannon_damage)
        self.assertAlmostEqual(drones.following, game.pve.drone_dps())

    def test_ship_selection_previews_before_purchase(self):
        game = self.game
        game.modules.get("antrieb").level = 2
        game.modules.get("huelle").level = 2
        game._sync_modules_to_combat(new_round=True)
        with patch.object(main.SFX, "play"):
            game._fire("res_ship")
        self.assertEqual(game.modules.ship_hull_level, 1)
        metrics = shipyard_preview.comparison(game, "ship")
        with patch.object(main.SFX, "play"):
            game._fire("res_upgrade")
        self.assertEqual(game.modules.ship_hull_level, 2)
        for metric, (_, value, _, _) in zip(metrics, shipyard_preview._values(game.pve, "ship", None)):
            self.assertAlmostEqual(metric.following, value)

    def test_locked_and_maximum_paths_never_purchase(self):
        game = self.game
        game.modules.credits = 0
        self.assertTrue(game._layout_research()["res_upgrade"].enabled)
        self.assertFalse(game.modules.upgrade_quote("module", "kanonen").ready)
        with patch.object(main.SFX, "play"):
            game._fire("res_upgrade")
        self.assertEqual(game.modules.get("kanonen").level, 1)
        game._upgrade_panel = None
        game.modules.get("kanonen").level = game.modules.get("kanonen").max_level
        self.assertFalse(game._layout_research()["res_upgrade"].enabled)
        self.assertTrue(all(m.following is None for m in
                            shipyard_preview.comparison(game, "module", "kanonen")))

    def test_rendered_layouts_fit_landscape_and_rotated_portrait(self):
        game = self.game
        for size in ((960, 540), (1280, 720), (540, 960)):
            with self.subTest(size=size):
                pygame.display.set_mode(size)
                surface = ui_kit.begin_frame()
                with patch.object(main, "SCREEN", surface):
                    for key in (*game.modules.modules, "ship"):
                        game.sel_module = key
                        game.draw_research()
                        bounds = surface.get_rect()
                        for button in game._ui.values():
                            self.assertTrue(bounds.contains(button.rect), button.id)
                        self.assertFalse(game._werft_stage.colliderect(game._werft_panel))
                        buttons = list(game._ui.values())
                        for i, button in enumerate(buttons):
                            for other in buttons[i + 1:]:
                                self.assertFalse(button.rect.colliderect(other.rect),
                                                 (button.id, other.id))
                ui_kit.end_frame()


if __name__ == "__main__":
    unittest.main()
