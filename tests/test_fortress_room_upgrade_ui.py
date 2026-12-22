"""Functional UI checks for the three existing Fortress room upgrades."""
import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_data_dir = tempfile.TemporaryDirectory(prefix="cs_room_upgrade_ui_")
os.environ["CS_DATA_DIR"] = _data_dir.name

import pygame
pygame.init()
pygame.display.set_mode((960, 540))

import main
import fortress_interior
import fortress_room_system
import ui_kit


ROOM_LOCATION = {
    "navigation_center": "navigation_center",
    "crew_quarters": "crew_quarters",
    "reactor_chamber": "reactor_chamber",
    "defense_center": "defense_center",
    "command": "command",
    "lab": "lab",
    "production": "production",
}


class FortressRoomUpgradeUITests(unittest.TestCase):
    def setUp(self):
        data_dir = tempfile.TemporaryDirectory(prefix="cs_room_slot_")
        self.addCleanup(data_dir.cleanup)
        env = mock.patch.dict(os.environ, {"CS_DATA_DIR": data_dir.name})
        env.start()
        self.addCleanup(env.stop)
        ui_kit.set_screen(960, 540)
        self.game = main.Game()
        self.game.state = self.game.TITLE
        self.game._fire("slot_new")
        self.game._fire("slot_choose_1")
        self.assertEqual(self.game.active_slot, 1)
        self.game.state = self.game.RESEARCH
        self.game.modules.cosmetic_hull = 12
        self.game._fire("res_rooms")
        self.modules = self.game.modules
        self.modules.fortress_rooms = {key: 0
                                       for key in fortress_room_system.ROOMS}
        self.modules.credits = 1_000_000
        self.modules.data_cores = 100
        self.modules.cosmetic_hull = 12
        self.modules.highest_campaign = 99

    def _enter(self, room_id):
        if self.game._room_entered:
            self.game._fortress_navigate("back")
        self.assertEqual(self.game.selected_deck_id, "central_junction")
        self.game._fire(f"room_select_{room_id}")
        self.assertTrue(self.game._room_entered)
        self.assertEqual(self.game.selected_deck_id, ROOM_LOCATION[room_id])
        self.game._ui = self.game._layout_fortress_rooms()

    def _click(self, button):
        center = button.rect.center
        self.game._press(center)
        self.game._release(center)

    def test_room_ui_exposes_current_next_costs_and_unlock_requirements(self):
        for room_id in fortress_room_system.ROOMS:
            with self.subTest(room=room_id):
                self.modules.fortress_rooms[room_id] = 0
                self._enter(room_id)
                state = self.game._room_upgrade_display_state(room_id)
                quote = self.modules.room_upgrade_quote(room_id)
                self.assertEqual(state["current"], "Nicht gebaut")
                self.assertEqual(state["next"], quote["effect"])
                self.assertIn(f"{quote['credits']:,}", state["resource_line"])
                self.assertIn("VERFÜGBAR", state["resource_line"])
                self.assertTrue(state["enabled"])

    def test_actual_button_upgrades_each_room_exactly_once_and_keeps_navigation(self):
        for room_id in fortress_room_system.ROOMS:
            with self.subTest(room=room_id):
                self.modules.fortress_rooms = {key: 0
                                               for key in fortress_room_system.ROOMS}
                self._enter(room_id)
                before_credits, before_cores = (self.modules.credits,
                                                self.modules.data_cores)
                quote = self.modules.room_upgrade_quote(room_id)
                art_before = pygame.image.tostring(
                    fortress_interior.location_image(room_id, 0), "RGBA")
                button = self.game._ui[f"room_upgrade_{room_id}"]
                self.assertTrue(button.enabled)
                self._click(button)
                expected_rank = quote["rank"] if room_id == "command" else 1
                self.assertEqual(self.modules.fortress_rooms[room_id], expected_rank)
                self.assertEqual(self.modules.credits,
                                 before_credits - quote["credits"])
                self.assertEqual(self.modules.data_cores,
                                 before_cores - quote["cores"])
                art_after = pygame.image.tostring(
                    fortress_interior.location_image(room_id,
                        self.modules.fortress_rooms[room_id]), "RGBA")
                if room_id == "crew_quarters":
                    # The crew room currently uses one existing illustration for both ranks.
                    self.assertEqual(art_before, art_after)
                else:
                    self.assertNotEqual(art_before, art_after)
                # The pre-redraw button object cannot process a second release.
                self._click(button)
                self.assertEqual(self.modules.fortress_rooms[room_id], expected_rank)
                self.assertEqual(self.modules.credits,
                                 before_credits - quote["credits"])
                self.assertEqual(self.game.selected_deck_id, ROOM_LOCATION[room_id])
                self.game._ui = self.game._layout_fortress_rooms()
                display = self.game._room_upgrade_display_state(room_id)
                self.assertEqual(display["current"], quote["effect"])
                self.assertEqual(display["next"],
                                 self.modules.room_upgrade_quote(room_id)["effect"])
                self.game._fortress_navigate("back")
                self.game._fire(f"room_select_{room_id}")
                self.assertEqual(self.modules.fortress_rooms[room_id], expected_rank)
                self.assertEqual(self.game.selected_deck_id, ROOM_LOCATION[room_id])

    def test_insufficient_resources_and_unlock_gates_explain_disabled_upgrade(self):
        self._enter("command")
        quote = self.modules.room_upgrade_quote("command")
        # Rank 2 carries the higher existing hull and campaign requirements.
        self.modules.fortress_rooms["command"] = 1
        quote = self.modules.room_upgrade_quote("command")
        self.modules.credits = quote["credits"] - 1
        self.modules.data_cores = quote["cores"] - 1
        self.modules.cosmetic_hull = 1
        self.modules.highest_campaign = 1
        self.game._ui = self.game._layout_fortress_rooms()
        button = self.game._ui["room_upgrade_command"]
        state = self.game._room_upgrade_display_state("command")
        self.assertFalse(button.enabled)
        self.assertIn("CR", state["requirement_line"])
        self.assertIn("CORE", state["requirement_line"])
        self.assertIn("RUMPF", state["requirement_line"])
        self.assertIn("KAMPAGNE", state["requirement_line"])
        before = (self.modules.credits, self.modules.data_cores,
                  self.modules.fortress_rooms["command"])
        self._click(button)
        self.assertEqual(before, (self.modules.credits, self.modules.data_cores,
                                  self.modules.fortress_rooms["command"]))

    def test_maximum_rank_disables_purchase_and_uses_final_art(self):
        self.modules.fortress_rooms["lab"] = 0
        self._enter("lab")
        self.modules.fortress_rooms["lab"] = fortress_room_system.MAX_ROOM_LEVEL
        self.game._ui = self.game._layout_fortress_rooms()
        button = self.game._ui["room_upgrade_lab"]
        state = self.game._room_upgrade_display_state("lab")
        self.assertFalse(button.enabled)
        self.assertIsNone(state["quote"])
        self.assertIn("MAXIMALSTUFE", state["resource_line"])
        final_img = fortress_interior.location_image("lab", 3)
        self.assertIsNotNone(final_img)
        self.assertIs(fortress_interior.location_image("lab", 99), final_img)

    def test_upgrade_roundtrip_and_legacy_default_in_isolated_save_directory(self):
        self._enter("production")
        quote = self.modules.room_upgrade_quote("production")
        self._click(self.game._ui["room_upgrade_production"])
        self.assertEqual(self.modules.fortress_rooms["production"], 1)
        loaded = type(self.modules)(save_path=self.modules.save_path)
        self.assertEqual(loaded.fortress_rooms["production"], 1)
        self.assertEqual(loaded.credits, self.modules.credits)
        self.assertEqual(loaded.data_cores, self.modules.data_cores)
        self.assertEqual(loaded.room_upgrade_quote("production")["effect"],
                         fortress_room_system.next_rank("production", 1)["effect"])
        self.assertEqual(quote["effect"], fortress_room_system.room_effect(
            self.modules.fortress_rooms, "production"))

    def test_ui_layout_and_render_fit_landscape_and_rotated_portrait(self):
        old_size = (ui_kit.W, ui_kit.H)
        try:
            for size in ((960, 540), (1280, 720), (540, 960)):
                with self.subTest(size=size):
                    pygame.display.set_mode(size)
                    surface = ui_kit.begin_frame()
                    self._enter("command")
                    self.game.draw_fortress_rooms()
                    actual_bounds = pygame.Rect(0, 0, *surface.get_size())
                    self.assertTrue(actual_bounds.contains(
                        self.game._ui["room_upgrade_command"].rect))
                    self.assertTrue(actual_bounds.contains(
                        self.game._ui["room_exit"].rect))
                    if size[0] < size[1]:
                        self.assertEqual(surface.get_size(), (960, 540))
                    pygame.display.set_mode((960, 540))
                    ui_kit.set_screen(960, 540)
        finally:
            pygame.display.set_mode((960, 540))
            ui_kit.set_screen(*old_size)


if __name__ == "__main__":
    unittest.main()
