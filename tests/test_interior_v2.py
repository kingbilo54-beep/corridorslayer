"""Interior V2 access, rendering, navigation and legacy compatibility."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_data = tempfile.TemporaryDirectory(prefix="cs_interior_test_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name

import pygame
pygame.init()
pygame.display.set_mode((960, 540))
import main
import fortress_map as deck
import fortress_interior
import ui_kit
from module_system import FortressModules
from summon_system import SummonSystem


class InteriorV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = main.Game()

    def setUp(self):
        g = self.game
        g.modules = FortressModules(persistence_enabled=False)
        g.summon = SummonSystem()
        g.state = g.RESEARCH
        g._fortress_nav_stack[:] = ["ship"]
        g._summon_from_interior = False
        g._summon_result = g._ceremony = None
        g._ui = {}
        g._ptr = None
        g.rpg.level = 1
        pygame.display.set_mode((960, 540))
        ui_kit.begin_frame()

    def test_exact_unlock_matrix_for_all_hulls(self):
        expected = {
            "central_corridor": 8, "central_junction": 8, "command": 8,
            "hangar_deck": 8, "summoning": 8, "lab": 9, "navigation_center": 9,
            "production": 10, "defense_center": 10, "reactor_chamber": 11,
            "crew_quarters": 11,
        }
        self.assertEqual(set(deck.BY_ID), set(expected))
        self.assertEqual(len(fortress_interior.LOCATIONS), 10)
        for hull in range(1, 13):
            for key, threshold in expected.items():
                with self.subTest(hull=hull, room=key):
                    self.assertEqual(deck.accessible(key, hull, {}), hull >= threshold)
            self.assertEqual(deck.map_available(hull, {}), hull >= 8)

    def test_hull_gate_replaces_player_level_and_blocks_direct_entry(self):
        g = self.game
        g.rpg.level = 99
        g.modules.cosmetic_hull = 7
        self.assertFalse(g._layout_research()["res_rooms"].enabled)
        g._fire("res_rooms")
        g._fire("room_select_command")
        self.assertEqual(g._fortress_nav_stack, ["ship"])
        g.rpg.level = 1
        g.modules.cosmetic_hull = 8
        self.assertTrue(g._layout_research()["res_rooms"].enabled)
        g._fire("res_rooms")
        g._fire("room_select_lab")
        self.assertEqual(g._fortress_nav_stack, ["ship", "junction"])
        g._fire("room_select_command")
        self.assertEqual(g.selected_deck_id, "command")
        g._fire("room_exit")
        self.assertEqual(g._fortress_nav_stack, ["ship", "junction"])
        g._fire("res_back")
        self.assertEqual(g._fortress_nav_stack, ["ship"])
        g._fire("res_back")
        self.assertEqual(g.state, g.MENU)

    def test_repeated_navigation_and_android_back(self):
        g = self.game
        g.modules.cosmetic_hull = 12
        g._fire("res_rooms")
        for room in deck.ROOMS:
            if room.key == "summoning":
                continue
            g._fire(deck.button_id(room.key))
            self.assertTrue(g._room_entered, room.key)
            self.assertEqual(g.selected_deck_id, room.key)
            g._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
            self.assertEqual(g._fortress_nav_stack, ["ship", "junction"])
        g._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        self.assertEqual(g._fortress_nav_stack, ["ship"])
        g._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        self.assertEqual(g.state, g.MENU)

    def test_summoning_uses_existing_system_and_returns_to_map(self):
        g = self.game
        g.modules.cosmetic_hull = 8
        g.modules.data_cores = 20
        g._fire("res_rooms")
        g._fire("deck_select_summoning")
        self.assertEqual(g.state, g.SUMMON)
        self.assertTrue(g._summon_from_interior)
        system = g.summon
        import random
        pull = system.pull
        with mock.patch.object(g, "_save_modules", return_value=True), mock.patch.object(
                system, "pull", side_effect=lambda cores, kind: pull(cores, kind, random.Random(1))):
            g._fire("sm_pull1")
        self.assertIs(g.summon, system)
        self.assertEqual(system.v2.draws, 1)
        self.assertEqual(g.modules.data_cores, 20 - SummonSystem.cost("single"))
        self.assertIsNotNone(g._ceremony)
        g._key(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        self.assertIsNone(g._ceremony)
        self.assertEqual(g.state, g.RESEARCH)
        self.assertEqual(g._fortress_nav_stack, ["ship", "junction"])
        g.state = g.MENU
        self.assertNotIn("btn_summon", g._layout_menu())
        g._fire("btn_summon")
        self.assertEqual(g.state, g.MENU)
        g.modules.cosmetic_hull = 7
        self.assertIn("btn_summon", g._layout_menu())
        g._fire("btn_summon")
        self.assertFalse(g._summon_from_interior)
        g._fire("sm_back")
        self.assertEqual(g.state, g.MENU)

    def test_legacy_loaded_ranks_remain_accessible_and_functional(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.json"
            path.write_text(json.dumps({"cosmetic_hull": 3, "credits": 8000,
                "data_cores": 10, "fortress_rooms": {"command": 2, "lab": 1,
                "production": 3}}), encoding="utf-8")
            original = path.read_bytes()
            g = self.game
            g.modules = FortressModules(save_path=path)
            self.assertTrue(g._interior_available())
            g._fire("res_rooms")
            for key in ("command", "lab", "production"):
                g._fire("room_select_" + key)
                self.assertEqual(g.selected_deck_id, key)
                self.assertGreater(g.modules.fortress_rooms[key], 0)
                g._fire("room_exit")
            g._fire("deck_select_summoning")
            self.assertEqual(g.state, g.RESEARCH)
            self.assertEqual(path.read_bytes(), original)

    def test_room_purchase_respects_access_and_final_rank_at_r12(self):
        m = self.game.modules
        m.credits, m.data_cores, m.highest_campaign = 100000, 100, 99
        m.cosmetic_hull = 7
        with self.assertRaises(ValueError):
            m.upgrade_room("command")
        self.assertEqual(m.fortress_rooms["command"], 0)
        m.cosmetic_hull = 8
        self.assertEqual(m.room_upgrade_quote("command")["hull"], 9)
        m.fortress_rooms["command"] = 2
        self.assertEqual(m.room_upgrade_quote("command")["hull"], 10)
        with self.assertRaises(ValueError):
            m.upgrade_room("command")
        m.cosmetic_hull = 12
        self.assertEqual(m.room_upgrade_quote("command")["hull"], 10)
        m.fortress_rooms["command"] = 4
        self.assertEqual(m.room_upgrade_quote("command")["hull"], 12)
        m.fortress_rooms["command"] = 5
        self.assertIsNone(m.room_upgrade_quote("command"))

    def test_unbuilt_room_cannot_be_upgraded_remotely(self):
        g = self.game
        g.modules.cosmetic_hull = 12
        g.modules.credits, g.modules.data_cores = 100000, 100
        g._fire("res_rooms")
        before = (g.modules.credits, g.modules.data_cores, dict(g.modules.fortress_rooms))
        g._fire("room_upgrade_command")
        g._fire("room_craft")
        self.assertEqual(before, (g.modules.credits, g.modules.data_cores,
                                  g.modules.fortress_rooms))

    def test_map_polygons_hit_and_render_in_all_viewports(self):
        g = self.game
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                pygame.display.set_mode(size)
                ui_kit.begin_frame()
                for hull in range(8, 13):
                    with self.subTest(size=size, hull=hull):
                        g.modules.cosmetic_hull = hull
                        g._fortress_nav_stack[:] = ["ship", "junction"]
                        g._ui = g._layout_fortress_rooms()
                        viewport = pygame.Rect(0, 0, ui_kit.W, ui_kit.H)
                        for room in deck.ROOMS:
                            b = g._ui[deck.button_id(room.key)]
                            self.assertTrue(viewport.contains(b.rect))
                            self.assertEqual(b.enabled, hull >= room.hull)
                            self.assertEqual(b.hit(b.rect.center), b.enabled)
                            if b.enabled:
                                self.assertIs(ui_kit.first_hit(g._ui, b.rect.center), b)
                        g._prev_state = g.RESEARCH
                        g._fade = 0
                        g.draw()
                ui_kit.end_frame()
        finally:
            pygame.display.set_mode((960, 540))
            ui_kit.begin_frame()

    def test_touch_and_mouse_use_the_same_room_targets(self):
        g = self.game
        g.modules.cosmetic_hull = 9
        g._fire("res_rooms")
        for key in ("command", "lab", "summoning"):
            g._ui = g._layout_fortress_rooms()
            b = g._ui[deck.button_id(key)]
            g._press(b.rect.center)
            g._release(b.rect.center)
            if key == "summoning":
                self.assertEqual(g.state, g.SUMMON)
                g._fire("sm_back")
            else:
                self.assertEqual(g.selected_deck_id, key)
                g._fire("room_exit")
        g._ui = g._layout_fortress_rooms()
        self.assertFalse(g._ui[deck.button_id("production")].enabled)

    def test_exterior_anchors_use_hull_coordinates_and_transform(self):
        renderer = main.modular_ships
        for hull in range(8, 13):
            x, y, w, h = renderer.hull_meta(hull)["hull_bounds_px"]
            bounds = pygame.Rect(x, y, w, h)
            for room in deck.ROOMS:
                with self.subTest(hull=hull, room=room.key):
                    p = deck.exterior_anchor(hull, room.key, renderer)
                    self.assertTrue(bounds.collidepoint(p))
                    self.assertEqual(renderer.interior_anchor(hull, room.key, (200, 150), 300, 30),
                                     renderer.hull_coordinate(hull, p, (200, 150), 300, 30))

    def test_existing_art_stages_resolve(self):
        root = Path(main._BASE) / "ship_interiors_10_pngs"
        for key, info in fortress_interior.LOCATIONS.items():
            paths = info.get("paths", (info.get("path"),))
            for path in paths:
                with self.subTest(location=key, path=path):
                    self.assertTrue((root / path).is_file())
        for key in ("command", "lab", "production"):
            self.assertEqual(len(fortress_interior.LOCATIONS[key]["paths"]), 4)


if __name__ == "__main__":
    unittest.main()
