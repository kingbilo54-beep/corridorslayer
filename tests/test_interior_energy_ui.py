"""Exercise room configuration and combat controls with the Pygame renderer."""
import os
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import main
import ui_kit as ui
from module_system import FortressModules
from tests.test_arsenal_v2 import combat, enemy


class EnergyUITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cs_energy_ui_")
        self.addCleanup(self.temp.cleanup)
        env = patch.dict(os.environ, {"CS_DATA_DIR": self.temp.name})
        env.start()
        self.addCleanup(env.stop)
        self.old_size = (ui.W, ui.H)
        self.addCleanup(self.restore_display)
        pygame.init()
        pygame.display.set_mode((960, 540))
        ui.set_screen(960, 540)
        self.game = main.Game()
        self.game.modules = FortressModules(save_path=Path(self.temp.name)/"slot.json")
        self.game.modules.cosmetic_hull = 12
        self.game.modules.highest_campaign = 4
        self.game.modules.credits = 1000000
        self.game.modules.data_cores = 200
        self.game.modules.fortress_rooms.update(reactor_chamber=2, defense_center=3)
        self.game.state = self.game.RESEARCH
        self.game._fortress_navigate("ship")
        self.game._fortress_navigate("junction")

    def restore_display(self):
        pygame.display.set_mode(self.old_size)
        ui.set_screen(*self.old_size)

    def test_room_configuration_render_and_save_at_all_sizes(self):
        for size in ((960,540), (1280,720), (540,960)):
            pygame.display.set_mode(size)
            surface = ui.begin_frame()
            bounds = surface.get_rect()
            for room in ("reactor_chamber", "defense_center"):
                with self.subTest(size=size, room=room):
                    if self.game._room_entered:
                        self.game._fortress_navigate("back")
                    self.game._fire("room_select_"+room)
                    self.game._fire("energy_ui_open")
                    self.game._ui = self.game._layout_fortress_rooms()
                    self.game._energy_room_draw(surface)
                    rects = [b.rect for b in self.game._ui.values()]
                    self.assertTrue(all(bounds.contains(r) for r in rects))
                    self.assertFalse(any(a.colliderect(b) for i,a in enumerate(rects)
                                         for b in rects[i+1:]))
                    if room == "reactor_chamber":
                        self.game._fire("energy_ui_move_0_2")
                    else:
                        self.game._fire("energy_ui_slot_0")
                    self.game._fire("energy_ui_save")
                    self.assertFalse(self.game._energy_room_open)
                    loaded = FortressModules(save_path=self.game.modules.save_path)
                    self.assertEqual(loaded.interior_energy_config,
                                     self.game.modules.interior_energy_config)

    def test_live_hud_render_and_actions(self):
        self.game.state = self.game.PLAYING
        self.game.idle_mode = False
        self.game.pve = combat({}, enemy())
        self.game.pve.configure_interior_energy(2, 3, {"allocation":[3,3,2],
                                                       "defense":["kinetic","beam"]})
        for size in ((960,540), (1280,720), (540,960)):
            pygame.display.set_mode(size)
            surface = ui.begin_frame()
            self.game._fire("hud_energy")
            self.game._ui = self.game._layout_hud()
            self.game._energy_hud_draw(surface)
            self.assertTrue(all(surface.get_rect().contains(b.rect) for b in self.game._ui.values()))
            self.game._fire("hud_energy_close")
            self.assertFalse(self.game._energy_hud)
        self.game._fire("hud_energy_move_1_0")
        self.assertEqual(self.game.pve.energy_room.allocation, [4,2,2])
        self.game._fire("hud_energy_def_kinetic")
        self.assertEqual(self.game.pve.energy_room.charges["kinetic"], 1)


if __name__ == "__main__":
    unittest.main()
