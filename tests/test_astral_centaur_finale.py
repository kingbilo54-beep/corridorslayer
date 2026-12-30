"""The finale tuning must stay local to the Astral Centaur encounter."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import boss_progression
import enemy_damage_balance as balance
import pve_system as pve


class AstralCentaurFinaleTests(unittest.TestCase):
    def spawn(self, campaign=15, stage=15, ng=0):
        combat = pve.PvECombat(is_idle=False, campaign_id=campaign,
                               stage_id=stage, ng_plus=ng)
        combat._spawn_single_enemy()
        return combat, combat.boss_ref

    def test_only_finale_stats_are_overridden(self):
        self.assertEqual(pve.boss_stats_for_stage(15, 15, 0)[:2], (383126, 1919))
        for campaign, stage, ng in ((13, 5, 0), (15, 10, 0), (13, 5, 1), (14, 15, 0)):
            with self.subTest(campaign=campaign, stage=stage, ng=ng):
                self.assertEqual(pve.boss_stats_for_stage(stage, campaign, ng)[:2],
                                 boss_progression.stats(campaign, stage, ng))
        self.assertFalse(pve.is_astral_centaur_finale(15, 15, 0, "obsidian_mantis"))

    def test_ng_floors_and_rewards(self):
        for ng, hp, damage in ((0, 383126, 1919), (1, 386957.26, 1926.676),
                               (10, 421438.6, 1995.76), (20, 459751.2, 2072.52),
                               (50, 482738.76, 2101.305)):
            with self.subTest(ng=ng):
                actual_hp, actual_damage, reward = pve.boss_stats_for_stage(15, 15, ng)
                self.assertAlmostEqual(actual_hp, hp)
                self.assertAlmostEqual(actual_damage, damage)
                self.assertEqual(reward, round(7931 * pve.ng_reward_mult(ng)))
        with patch.object(boss_progression, "stats", return_value=(600000, 3000)):
            self.assertEqual(pve.boss_stats_for_stage(15, 15, 1)[:2], (600000, 3000))

    def test_regular_spawn_and_transformation_use_both_pools(self):
        for ng in (0, 1, 10):
            with self.subTest(ng=ng):
                combat, boss = self.spawn(ng=ng)
                hp, damage, _ = pve.boss_stats_for_stage(15, 15, ng)
                self.assertEqual(boss.enemy_type, "astral_centaur")
                self.assertEqual((boss.boss_phase, boss.hp, boss.max_hp), (1, hp, hp))
                self.assertEqual(boss.damage, round(damage))
                combat._apply_enemy_damage(boss, 1e9)
                self.assertEqual(boss.boss_phase_state, "transforming")
                combat._advance_boss_phases(boss.boss_phase_duration + .01)
                self.assertEqual((boss.boss_phase, boss.hp, boss.max_hp), (2, hp, hp))

    def test_charge_damage_in_both_forms_and_other_encounters(self):
        for campaign, stage, ng, factor in ((15, 15, 0, 1.85), (13, 5, 0, 1),
                                            (15, 15, 1, 1.85), (15, 15, 10, 1.85)):
            for phase in (1, 2):
                for cursor, key, attack_factor in ((1, "centaur_charge", factor),
                                                    (2, "centaur_sweep", 1)):
                    with self.subTest(campaign=campaign, stage=stage, ng=ng,
                                      phase=phase, attack=key):
                        combat, boss = self.spawn(campaign, stage, ng)
                        self.assertEqual(boss.enemy_type, "astral_centaur")
                        if phase == 2:
                            combat._apply_enemy_damage(boss, 1e9)
                            combat._advance_boss_phases(boss.boss_phase_duration + .01)
                        boss.x, boss.y = 390., 270.
                        boss.boss_sequence_wait = 0.
                        boss.boss_sequence_cursor = cursor
                        with patch.object(pve.hit_geometry, "bodies_touch", return_value=True), \
                                patch.object(combat, "_apply_player_damage", return_value=0.) as hit:
                            combat._update_authored_boss(boss, 100., 270., .7)
                        self.assertEqual(boss.boss_sequence_key, key)
                        hit.assert_called_once()
                        expected = boss.damage * balance.boss_hit_scale("contact", key) * attack_factor
                        self.assertAlmostEqual(hit.call_args.args[0], expected)


if __name__ == "__main__":
    unittest.main()

