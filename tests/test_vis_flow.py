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

    def test_mission_sheet(self):
        g = self.game
        g.selected_sector = 1
        g.modules.ship_hull_level = 1
        g.modules.completed_stages = []
        for size in ((640, 360), (960, 540), (540, 960)):
            ui.set_screen(*size)
            cells = [b.rect for k, b in g._layout_stages().items() if k.startswith("stage_")]
            self.assertEqual(len(cells), 15)
            for i, rect in enumerate(cells):
                self.assertEqual(rect.collidelist(cells[:i]), -1)
                self.assertTrue(g._stage_sheet_rect.contains(rect))

    def test_combat_controls(self):
        from pve_system import PvECombat
        g = self.game
        g.idle_mode = False
        g.modules.fortress_rooms = {"lab": 1}
        g.modules.repair_cells = 1
        g.pve = PvECombat(is_idle=False)
        g.pve.repair_uses_left = 1
        g.pve.champ_skills = [{"key": "nova"}] * 5
        g.pve.champ_cd = [0.] * 5
        for size in ((640, 360), (960, 540), (540, 960)):
            ui.set_screen(*size)
            controls = g._layout_hud()
            rects = [b.rect for b in controls.values()]
            for i, rect in enumerate(rects):
                self.assertEqual(rect.collidelist(rects[:i]), -1)
                self.assertTrue(pygame.Rect((0, 0), size).contains(rect))

    def test_status_font(self):
        for size in ((640, 360), (960, 540), (1280, 720)):
            ui.set_screen(*size)
            text = "HÜLLE 100,0 % · 55.781.899 / 55.781.899"
            font = ui.fit_font_box(text, 12, size[0]//2, 20)
            self.assertLessEqual(font.size(text)[0], size[0]//2)
            self.assertLessEqual(font.get_height(), 20)

    def test_audio(self):
        from unittest.mock import Mock, patch
        from sound_system import SoundSystem
        audio = SoundSystem()
        audio._built = True
        effect = Mock()
        audio.sounds["click"] = [effect]
        with patch("pygame.mixer.get_init", return_value=None):
            audio.set_volume(40)
            self.assertTrue(audio.play("click", .5))
            effect.set_volume.assert_called_once_with(.2)
            audio.set_volume(-1)
            self.assertFalse(audio.play("click"))
            audio.set_volume(120)
            self.assertEqual(audio.volume, 100)
            audio.toggle_mute()
            self.assertFalse(audio.play("click"))

    def test_motion(self):
        g = self.game
        g.prefs = {}
        self.assertEqual(g._menu_transition(g.MENU), 1)
        self.assertEqual(g._menu_transition(g.PLAYING), 0)
        self.assertEqual(g._menu_transition(g.PAUSED), 0)
        g.prefs["reduce_motion"] = True
        self.assertEqual(g._menu_transition(g.STAGES), 0)

    def test_tutorial(self):
        g = self.game
        g._tutorial_page = 0
        for _ in range(6):
            g._tutorial_action("tutorial_next")
        self.assertEqual(g._tutorial_page, 3)
        g._tutorial_action("tutorial_previous")
        self.assertEqual(g._tutorial_page, 2)
        g._tutorial_action("tutorial_close")
        self.assertIsNone(g._tutorial_page)

    def test_story_coverage(self):
        import campaign_system as campaign
        import endgame
        self.assertTrue(all(campaign.planet_profile(i)["story"] for i in range(1, 16)))
        self.assertEqual(len(endgame.STORIES), len(endgame.AREAS))
        self.assertEqual(len(endgame.ROUTES), len(endgame.AREAS))
        self.assertIn("Thronmond", endgame.STORIES[0])

    def test_tutorial_offer_keeps_navigation_available(self):
        g = self.game
        g._tutorial_offer = True
        g.modules.completed_stages = []
        ui.set_screen(640, 360)
        buttons = g._layout_menu()
        self.assertIn("btn_skills", buttons)
        self.assertIn("menu_help", buttons)
        self.assertFalse(buttons["menu_help"].rect.colliderect(buttons["menu_campaign"].rect))
