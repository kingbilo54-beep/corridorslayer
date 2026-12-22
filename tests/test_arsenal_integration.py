"""Exercise the actual ship renderer and Arsenal phase lifecycle."""
import os
import math
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import main
import pve_system as pve
from fortress_2d import Fortress
from combat_tactics import BossDefenseState
from skilltree_v2 import arsenal
from tests.test_arsenal_v2 import combat, enemy, step


class ArsenalIntegrationTests(unittest.TestCase):
    def test_actual_muzzle_for_all_twelve_hulls(self):
        pygame.display.init()
        pygame.display.get_surface() or pygame.display.set_mode((960, 540))
        game = main.Game.__new__(main.Game)
        game.fortress = Fortress(100, 270)
        game._weapon_recoil = {}
        for hull in range(1, 13):
            with self.subTest(hull=hull):
                c = combat(arsenal.PRESETS[36], enemy(),
                           loadout=arsenal.Loadout(hull=hull, cannon=hull))
                poses = game._weapon_mount_poses(c, (100, 270), 0.0)
                self.assertEqual(len(poses), 1)
                self.assertTrue(all(math.isfinite(v) for v in poses[0]["muzzle_world"]))
                self.assertTrue(poses[0]["hardpoint"]["id"].startswith("h" + str(hull) + "_"))
                with patch.object(pve.SFX, "play"):
                    c.update(1/60, (100, 270), [poses[0]["muzzle_world"]])
                self.assertEqual(c.arsenal_runtime.muzzle, poses[0]["muzzle_world"])
                self.assertGreaterEqual(len(c.projectiles), 3)
                for shot in c.projectiles:
                    if shot.arsenal_salvo:
                        self.assertEqual(shot.size, 4)

    def test_real_phase_transition_has_no_overflow(self):
        boss = enemy(350, boss=True, kind="dreadmaw_behemoth", hp=10)
        c = combat(arsenal.PRESETS[36], boss)
        with patch.object(pve.SFX, "play"):
            c._fire_arsenal_salvo((155, 270), [boss], 100)
            shot = c.projectiles[0]
            c._arsenal_hit(shot, boss, None, 350, 270, set(), None)
            self.assertEqual(boss.boss_phase_state, "transforming")
            self.assertEqual(boss.hp, 0)
            self.assertFalse(c._arsenal_hit(c.projectiles[1], boss, None, 350, 270, set(), None))
            self.assertEqual(boss.hp, 0)
            c.main_fire_enabled = False
            step(c, boss.boss_phase_duration + 0.2)
            self.assertEqual(boss.boss_phase, 2)
            self.assertEqual(boss.hp, boss.max_hp)

    def test_lyra_and_overdrive_do_not_modify_drone_base(self):
        c = combat(arsenal.PRESETS[36], enemy(),
                   loadout=arsenal.Loadout(cannon=5, reactor=5, hangar=4))
        before = c.drone_dps()
        c.activate_overdrive()
        self.assertAlmostEqual(c.drone_dps(), before)
        c.crit_buff_t, c.crit_buff_pct = 1, .2
        self.assertGreater(c.drone_dps(), before)
        self.assertAlmostEqual(c.support_cannon_damage, c.arsenal_runtime.stats.support_damage)


if __name__ == "__main__":
    unittest.main()
