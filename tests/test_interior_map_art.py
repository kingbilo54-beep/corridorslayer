"""Regression checks for the authored Interior cutaways."""
import os
import tempfile
import unittest
from itertools import combinations
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_data = tempfile.TemporaryDirectory(prefix="cs_map_art_test_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name

import pygame
pygame.init()
pygame.display.set_mode((960, 540))
import fortress_map as deck
import main
import ui_kit
from fortress_map_art import SIZES, OUTLINES
from module_system import FortressModules


def masks(size, polygons):
    result = {}
    for key, polygon in polygons.items():
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.polygon(surface, (255, 255, 255, 255), polygon)
        result[key] = pygame.mask.from_surface(surface)
    return result


class InteriorMapArtTests(unittest.TestCase):
    def tearDown(self):
        pygame.display.set_mode((960, 540))
        ui_kit.begin_frame()

    def test_source_canvases_and_room_inventory(self):
        for hull in range(8, 13):
            with self.subTest(hull=hull):
                image = deck._art_image(hull)
                self.assertIsNotNone(image)
                self.assertEqual(image.get_size(), SIZES[hull])
                self.assertEqual(image.get_at((0, 0)).a, 0)
                self.assertEqual(set(OUTLINES[hull]),
                                 {r.key for r in deck.ROOMS if r.hull <= hull})
                for polygon in OUTLINES[hull].values():
                    self.assertTrue(all(0 <= x < image.get_width() and
                                        0 <= y < image.get_height() for x, y in polygon))

    def test_native_and_display_hit_regions_never_overlap(self):
        for hull in range(8, 13):
            native = masks(SIZES[hull], OUTLINES[hull])
            for a, b in combinations(native, 2):
                self.assertIsNone(native[a].overlap(native[b], (0, 0)), (hull, a, b))
            for size in ((960, 540), (1280, 720), (540, 960)):
                pygame.display.set_mode(size)
                ui_kit.begin_frame()
                area = pygame.Rect(18, 82, ui_kit.W-36, ui_kit.H-124)
                rect, dock, _ = deck.map_layout(hull, area)
                buttons = deck.buttons(rect, hull, {}, area)
                self.assertEqual(len(buttons), len(deck.ROOMS))
                self.assertTrue(area.contains(rect))
                self.assertTrue(dock is None or not dock.colliderect(rect))
                shapes = {b.room_id: b.polygon for b in buttons.values()
                          if isinstance(b, deck.MapButton)}
                scaled = masks((ui_kit.W, ui_kit.H), shapes)
                for a, b in combinations(scaled, 2):
                    self.assertIsNone(scaled[a].overlap(scaled[b], (0, 0)), (hull, size, a, b))
                for button in buttons.values():
                    self.assertTrue(area.contains(button.rect))
                    self.assertEqual(button.hit(button.rect.center), button.enabled,
                                     (hull, size, button.room_id))
                    if button.enabled:
                        self.assertIs(ui_kit.first_hit(buttons, button.rect.center), button)

    def test_rotated_touch_and_navigation(self):
        pygame.display.set_mode((540, 960))
        ui_kit.begin_frame()
        game = main.Game()
        game.modules = FortressModules(persistence_enabled=False)
        game.modules.cosmetic_hull = 12
        game.state = game.RESEARCH
        game._fortress_navigate("ship")
        game._fortress_navigate("junction")
        for room in deck.ROOMS:
            buttons = game._layout_fortress_rooms()
            game._ui = buttons
            x, y = buttons[deck.button_id(room.key)].rect.center
            physical = ((y, ui_kit.W-1-x) if ui_kit._ROTATE == 90
                        else (ui_kit.H-1-y, x))
            virtual = ui_kit.map_pos(physical)
            self.assertEqual(virtual, (x, y))
            game._press(virtual)
            game._release(virtual)
            if room.key == "summoning":
                self.assertEqual(game.state, game.SUMMON)
                game._exit_summoning()
            else:
                self.assertEqual(game.selected_deck_id, room.key)
                game._fortress_navigate("back")
            self.assertEqual(game._fortress_nav_stack, ["ship", "junction"])

    def test_legacy_and_missing_art_keep_access(self):
        area = pygame.Rect(18, 82, 924, 416)
        levels = {"lab": 1, "production": 2}
        rect, dock, _ = deck.map_layout(3, area)
        self.assertIsNotNone(dock)
        buttons = deck.buttons(rect, 3, levels, area)
        self.assertTrue(buttons[deck.button_id("lab")].enabled)
        self.assertTrue(buttons[deck.button_id("production")].enabled)
        self.assertFalse(buttons[deck.button_id("summoning")].enabled)
        with mock.patch.object(deck, "_art_image", return_value=None):
            rect, dock, missing = deck.map_layout(12, area)
            self.assertEqual(len(missing), 11)
            buttons = deck.buttons(rect, 12, levels, area)
            self.assertTrue(all(b.enabled for b in buttons.values()))
            self.assertTrue(all(dock.contains(b.rect) for b in buttons.values()))

    def test_hover_detects_locked_room_without_activating(self):
        area = pygame.Rect(18, 82, 924, 416)
        rect, _, _ = deck.map_layout(8, area)
        buttons = deck.buttons(rect, 8, {}, area)
        button = buttons[deck.button_id("lab")]
        self.assertFalse(button.hit(button.rect.center))
        self.assertEqual(deck.room_at(rect, 8, {}, area, button.rect.center).key, "lab")
        corridor = buttons[deck.button_id("central_corridor")]
        self.assertTrue(corridor.hit(corridor.shortcut.center))
        self.assertEqual(deck.room_at(rect, 8, {}, area, corridor.shortcut.center).key,
                         "central_corridor")


if __name__ == "__main__":
    unittest.main()
