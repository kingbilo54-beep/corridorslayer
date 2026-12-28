"""Regression coverage for modular shipyard presentation and preview isolation."""
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main as app
from modular_ship_renderer import renderer as ships
import shipyard_preview as preview
import ui_kit
from skilltree_v2 import live_profile


class ShipyardFinalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="cs_shp07_", ignore_cleanup_errors=True)
        cls.env = patch.dict(os.environ, {"CS_DATA_DIR": cls.temp.name})
        cls.env.start()
        pygame.init()
        pygame.display.set_mode((960, 540))
        cls.game = app.Game()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.temp.cleanup()

    def setUp(self):
        game = self.game
        game.modules.skilltree_state = live_profile.new_state("shp07-test")
        game.modules.skilltree_state_present = True
        game.skill_v2_profile = live_profile.load_state(game.modules.skilltree_state)
        game.modules.cosmetic_hull = 1
        for module in game.modules.modules.values():
            module.level = 1
        game.modules.credits = 0
        game.modules.data_cores = 0
        game.modules.completed_stages = []
        game.rpg.level = 1
        game.state = game.RESEARCH
        game._prev_state = game.RESEARCH
        game._fade = 0
        game._upgrade_panel = None
        game._shipyard_comparison_cache = None
        game.sel_module = "ship"
        pygame.display.set_mode((960, 540))
        ui_kit.begin_frame()

    def test_preview_does_not_change_live_v2_drones_or_runtime(self):
        game = self.game
        game.skill_v2_profile = live_profile.load_state(live_profile.new_state("shp07-test"))
        game._sync_modules_to_combat(new_round=True, prepare_visuals=False)
        pve_drones, idle_drones = [object()], [object()]
        game.pve.drones, game.idle_combat.drones = pve_drones, idle_drones
        pve_runtime, idle_runtime = game.pve.arsenal_runtime, game.idle_combat.arsenal_runtime
        hp = game.pve.player_hp
        preview.comparison(game, "module", "kanonen")
        self.assertIs(game.pve.drones, pve_drones)
        self.assertIs(game.idle_combat.drones, idle_drones)
        self.assertEqual((len(pve_drones), len(idle_drones)), (1, 1))
        self.assertIs(game.pve.arsenal_runtime, pve_runtime)
        self.assertIs(game.idle_combat.arsenal_runtime, idle_runtime)
        self.assertEqual(game.pve.player_hp, hp)
        game.skill_v2_profile = None

    def test_comparison_reuses_and_invalidates_on_equipment_change(self):
        game = self.game
        with patch.object(preview, "_combat_view", wraps=preview._combat_view) as render:
            first = preview.comparison(game, "module", "kanonen")
            self.assertIs(first, preview.comparison(game, "module", "kanonen"))
            self.assertEqual(render.call_count, 2)
            game.modules.get("kanonen").level = 2
            second = preview.comparison(game, "module", "kanonen")
            self.assertEqual(render.call_count, 4)
            self.assertGreater(second[0].current, first[0].current)

    def test_lower_fire_interval_is_marked_as_improvement(self):
        metric = preview.Metric("Feuerintervall", 1.0, .9, "s", 3)
        self.assertTrue(metric.improved(metric.following - metric.current))
        self.assertFalse(metric.improved(.1))

    def test_panel_rows_do_not_overlap_at_supported_sizes(self):
        game = self.game
        for size in ((960, 540), (1280, 720), (540, 960)):
            pygame.display.set_mode(size)
            ui_kit.begin_frame()
            for key in (*game.modules.modules, "ship"):
                with self.subTest(size=size, key=key):
                    game.sel_module = key
                    buttons = game._layout_research()
                    panel, action = game._werft_panel, buttons["res_upgrade"].rect
                    layout = preview.panel_layout(panel, action, 3, 6, True, True, True, app.u)
                    rows = [layout["title"], layout["status"], layout["columns"],
                            *layout["metrics"], *layout["costs"], layout["requirements_heading"],
                            *layout["requirements"], layout["visual"]]
                    for i, row in enumerate(rows):
                        self.assertTrue(panel.contains(row), (size, key, row))
                        self.assertLessEqual(row.bottom, action.top)
                        for other in rows[i + 1:]:
                            self.assertFalse(row.colliderect(other), (size, key, row, other))
            ui_kit.end_frame()

    def test_all_hulls_and_preview_configurations_use_modular_renderer(self):
        game = self.game
        for hull in range(1, 13):
            game.modules.cosmetic_hull = hull
            gun = min(15, 1 + (hull - 1) * 14 // 11)
            game.modules.get("kanonen").level = gun
            game.modules.get("antrieb").level = gun
            self.assertTrue(ships.ready(hull, gun, gun))
            if gun < 15:
                with patch.object(app.modular_ships, "draw", wraps=ships.draw) as draw:
                    game._draw_shipyard_comparison_art(pygame.Rect(500, 300, 400, 140),
                                                       "kanonen", gun + 1)
                self.assertEqual([call.kwargs["gun"] for call in draw.call_args_list], [gun, gun + 1])
                self.assertEqual([call.kwargs["hull"] for call in draw.call_args_list], [hull, hull])

    def test_maximum_and_locked_quotes_remain_authoritative(self):
        game = self.game
        game.sel_module = "kanonen"
        self.assertTrue(game._layout_research()["res_upgrade"].enabled)
        self.assertFalse(game.modules.upgrade_quote("module", "kanonen").ready)
        with patch.object(app.SFX, "play"):
            game._fire("res_upgrade")
        self.assertEqual(game._upgrade_panel, ("module", "kanonen"))
        game._upgrade_panel = None
        game.modules.get("kanonen").level = game.modules.get("kanonen").max_level
        self.assertIsNone(game.modules.upgrade_quote("module", "kanonen"))
        self.assertFalse(game._layout_research()["res_upgrade"].enabled)
        self.assertTrue(all(m.following is None for m in preview.comparison(game, "module", "kanonen")))


if __name__ == "__main__":
    unittest.main()
