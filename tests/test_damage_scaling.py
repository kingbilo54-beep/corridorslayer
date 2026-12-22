import unittest

import pve_system as pve


class DamageScalingTests(unittest.TestCase):
    def test_drone_dps_includes_same_expected_crit_used_by_projectile_hits(self):
        combat = pve.PvECombat(is_idle=False)
        combat.dmg_level = 4
        combat.hangar_level = 3
        combat.skill_mods = {"crit_chance": 0.5, "crit_mult": 3.0}

        drone_damage = (combat.support_cannon_damage
                        * float(pve.PLAYER_DATA.get("drone_damage_mult", 0.5)))
        # Each drone fires independently at its own interval.
        expected_without_crit = drone_damage * (1 / 1.15 + 1 / 1.33)
        self.assertAlmostEqual(combat.expected_crit_mult(), 2.0)
        self.assertAlmostEqual(combat.drone_dps(), expected_without_crit * 2.0)

    def test_zero_critical_chance_leaves_drone_dps_unchanged(self):
        combat = pve.PvECombat(is_idle=False)
        combat.hangar_level = 2
        combat.skill_mods = {"crit_chance": 0.0, "crit_mult": 3.0}
        drone_damage = (combat.support_cannon_damage
                        * float(pve.PLAYER_DATA.get("drone_damage_mult", 0.5)))
        self.assertAlmostEqual(combat.drone_dps(), drone_damage / 1.15)


if __name__ == "__main__":
    unittest.main()
