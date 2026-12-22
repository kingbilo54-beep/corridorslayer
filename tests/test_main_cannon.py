import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pve_system as pve


class MainCannonTests(unittest.TestCase):
    def combat(self):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.enemy_attacks_enabled = False
        combat.enemies = [pve.Enemy("target", 1e15, 1e15, 0, 0, 0,
                                    "husk", x=400, y=270)]
        return combat

    def test_upgrades_never_add_mounts_or_extra_timer_events(self):
        for level in range(1, 16):
            combat = self.combat()
            combat.dmg_level = combat.cannon_count_level = level
            combat.skill_mods["cannon_multilauf"] = 2
            combat.update(.01, (100, 270), [(120, 260), (140, 280)] * 4)
            shots = [p for p in combat.projectiles if p.kind == "player"]
            self.assertEqual(combat.cannon_count, 1)
            self.assertEqual(len(shots), 3)
            for shot in shots:
                # The projectile is advanced during the same update.
                self.assertAlmostEqual(shot.x - shot.vx * shot.speed * .01, 120)
                self.assertAlmostEqual(shot.y - shot.vy * shot.speed * .01, 260)
            self.assertEqual(len(combat.muzzle_flashes), 1)
            combat.update(.01, (100, 270), [(120, 260)])
            self.assertEqual(len(combat.projectiles), 3)

    def test_saved_skill_levels_and_legacy_runtime_bonus(self):
        for level in range(3):
            combat = self.combat()
            combat.skill_mods["cannon_multilauf"] = level
            self.assertEqual(len(combat.main_cannon_type.projectile_angles), level + 1)
            combat.skill_mods = {"extra_cannons": level}
            self.assertEqual(len(combat.main_cannon_type.projectile_angles), level + 1)

    def test_drones_are_independent_of_main_cannon(self):
        combat = self.combat()
        combat.hangar_level = 3
        combat.update(.01, (100, 270), [(120, 260)] * 8)
        self.assertEqual(len([p for p in combat.projectiles
                              if p.kind == "player" and not p.is_drone]), 1)
        self.assertEqual(combat.cannon_count, 1)


if __name__ == "__main__":
    unittest.main()
