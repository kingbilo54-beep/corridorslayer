"""Shared production curves and the fixed finale reference."""
import unittest

import hull_progression as hull
import module_system
import pve_system as pve
import rpg_config as cfg
from skilltree_v2 import arsenal


class CombatProgressionTests(unittest.TestCase):
    def test_cannon_purchase_boundary_and_support_curve(self):
        self.assertAlmostEqual(cfg.cannon_base_damage(1, 12, 1.2), 19.2)
        for level in range(1, 15):
            ratio = cfg.cannon_base_damage(level + 1, 12, 1.2) / cfg.cannon_base_damage(level, 12, 1.2)
            self.assertAlmostEqual(ratio, 1.22 if level < 4 else 1.94 if level < 11 else 1.45)
        self.assertAlmostEqual(cfg.support_cannon_base_damage(11, 12, 1.2), 19.2 * 1.2**10)

    def test_armor_breakpoints_and_maximum(self):
        for level, bonus in ((15, 119929), (16, 143915), (18, 207237), (19, 227961),
                             (23, 333757), (27, 488654)):
            self.assertEqual(hull.armor_bonus(level), bonus)
        self.assertEqual(hull.armor_bonus(28), hull.armor_bonus(27))
        self.assertEqual(round(hull.maximum_hp(12, 27, .472) * 1.12), 857136)

    def test_late_drone_growth_is_independent_of_support_and_arsenal(self):
        for level in (1, 10, 11, 12, 15):
            loadout = arsenal.Loadout(cannon=level, hangar=15, reactor=15, hull=12, player=60)
            def stats(ranks, drones):
                return arsenal.resolve(ranks, loadout, base_damage=12, cannon_mult=1.2,
                                       base_interval=.704, drone_ranks=drones)
            base = stats({}, {})
            skilled = stats({}, {"D1": 3})
            self.assertEqual(skilled.drone, stats(arsenal.PRESETS[36], {"D1": 3}).drone)
            self.assertEqual(base.support_damage, skilled.support_damage)
            expected = 19.2 * 1.2**(level-1) * (1 + .33 + .354)
            self.assertAlmostEqual(base.support_damage, expected)
            self.assertAlmostEqual(base.drone.damage, .5 * expected * 1.32 * 1.84 *
                                   (1.65/1.2)**max(0, level-11))
            self.assertAlmostEqual(skilled.drone.damage / base.drone.damage,
                                   (1.99 / 1.84) * (1 + .9 * max(0, level-11)/4))
            self.assertEqual(base.drone.count, 6)
            self.assertEqual(base.drone.interval(0), skilled.drone.interval(0))

    def test_reference_hull_and_main_damage(self):
        self.assertEqual(round(hull.maximum_hp(12, 10, cfg.player_level_bonuses(52)["hp_pct"])), 59894)
        for cannon, expected in ((11, 5494), (12, 7967)):
            with self.subTest(cannon=cannon):
                combat = pve.PvECombat(is_idle=False, campaign_id=15, stage_id=15)
                loadout = arsenal.Loadout(cannon=cannon, drive=10, hull=12, reactor=10,
                    player=52, hangar=10, shield=9, hull_module=10, repair=10, radar=10)
                combat.enable_arsenal(arsenal.PRESETS[6], loadout)
                # The displayed normal hit applies the target's armor and truncates.
                combat._spawn_single_enemy()
                boss = combat.boss_ref
                self.assertEqual(boss.enemy_type, "astral_centaur")
                self.assertEqual(combat._apply_enemy_damage(boss, combat.cannon_damage), expected)
                self.assertEqual(round(combat.max_player_hp), 59894)

    def test_shipyard_uses_the_same_curve(self):
        for level in (1, 4, 11, 12, 15):
            value = cfg.cannon_base_damage(level, 12, 1.2)
            self.assertEqual(module_system.module_effect_values("kanonen", level)[0],
                             f"Grundschaden: {value:.2f}".replace(".", ","))


if __name__ == "__main__":
    unittest.main()
