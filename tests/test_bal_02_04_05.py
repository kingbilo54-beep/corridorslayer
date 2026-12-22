import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pve_system as pve


class LegacyDroneDpsTests(unittest.TestCase):
    def test_sums_individual_firing_rates(self):
        combat = pve.PvECombat(False)
        combat.hangar_level = 7
        combat.dmg_level = 4
        combat.skill_mods = {"drone_rate_mult": 0.8, "crit_chance": 0.2}
        per_shot = (combat.support_cannon_damage
                    * float(pve.PLAYER_DATA.get("drone_damage_mult", 0.5))
                    * combat.hangar_drone_damage_mult())
        expected = per_shot * 1.2 * sum(
            1 / ((1.15 + .18 * (i % 3)) * .8) for i in range(6))
        self.assertAlmostEqual(combat.drone_dps(), expected)

    def test_no_drones_and_one_drone(self):
        combat = pve.PvECombat(False)
        combat.hangar_level = 1
        self.assertEqual(combat.drone_dps(), 0)
        combat.hangar_level = 2
        per_shot = (combat.support_cannon_damage
                    * float(pve.PLAYER_DATA.get("drone_damage_mult", 0.5))
                    * combat.hangar_drone_damage_mult())
        self.assertAlmostEqual(combat.drone_dps(), per_shot * combat.expected_crit_mult() / 1.15)
