import unittest
from types import SimpleNamespace

import pygame
import ui_kit as ui
import main


class VisualFlow(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.game = main.Game.__new__(main.Game)
        self.game.modules = SimpleNamespace(highest_campaign=2, highest_stage=3)
        self.game._nav_active = "btn_stages"
        self.game._summoning_in_interior = lambda: False

    def tearDown(self):
        ui.set_screen(960, 540)

    def test_navigation(self):
        for size in ((360, 640), (640, 360), (540, 960), (960, 540), (1280, 720)):
            ui.set_screen(*size)
            buttons = self.game._layout_menu()
            rects = [b.rect for b in buttons.values()]
            for i, rect in enumerate(rects):
                self.assertTrue(pygame.Rect((0, 0), size).contains(rect))
                self.assertEqual(rect.collidelist(rects[:i]), -1)
            self.assertTrue(buttons["btn_stages"].active)
            self.assertGreaterEqual(buttons["btn_quit"].rect.h, 44)

    def test_map_focus(self):
        import world_map
        chart = world_map.GalaxyMap()
        for size in ((640, 360), (960, 540), (540, 960)):
            ui.set_screen(*size)
            chart.prepare(None)
            for obj in world_map.OBJECTS:
                chart.select(obj["id"])
                pos = chart.to_screen(obj["uv"])
                self.assertEqual(chart.hit(pos), obj["id"])
                self.assertTrue(pygame.Rect((0, 0), size).collidepoint(pos))
