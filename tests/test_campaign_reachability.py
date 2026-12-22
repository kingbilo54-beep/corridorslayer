import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pve_system as pve
import enemy_damage_balance as balance
from tools.simulate_campaign_reachability import simulate


class CampaignReachabilityTests(unittest.TestCase):
    def test_wave_adjustments_remain_separate_from_boss_curves(self):
        self.assertEqual(pve.CAMPAIGN_WAVE_HP_SCALES, {
            (1, 7): .50, (1, 9): .40, (1, 12): .50,
            (1, 13): .40, (1, 14): .40, (2, 14): .82})
        self.assertEqual(pve.CAMPAIGN_WAVE_DAMAGE_SCALES, {(1, 13): .45})
        self.assertEqual(balance.boss_base_scale(2, 5), 4.0)
        self.assertEqual(balance.boss_base_scale(1, 15), 4.0)

    def test_new_save_can_defeat_first_boss_without_farming(self):
        with tempfile.TemporaryDirectory() as data, mock.patch.dict(os.environ, {"CS_DATA_DIR": data}), \
             mock.patch("quest_system.day_key", return_value="2026-12-16"), \
             mock.patch("quest_system.week_key", return_value="2026-W51"):
            for seed in (1901, 1902, 1903):
                with self.subTest(seed=seed):
                    result = simulate(seed=seed, sectors=1, minutes=5.5, stop_after=(1, 5))
                    boss = result["bosses"][0]
                    self.assertTrue(boss["won"])
                    self.assertGreater(boss["hp"], 0)
                    self.assertEqual(result["repeats"], 0)
                    self.assertLessEqual(boss["loadout"]["modules"]["kanonen"], 2)

    def test_wave_adjustment_changes_only_hp_in_affected_stage(self):
        def spawn(sector, stage):
            combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage, ship_level=15)
            with mock.patch.object(pve.random, "choices", return_value=["skitter"]):
                combat._spawn_single_enemy()
            return combat.enemies[0]

        for sector, stage, factor in ((1, 7, .50), (1, 9, .40), (1, 12, .50),
                                      (1, 14, .40), (2, 14, .82)):
            with self.subTest(sector=sector, stage=stage):
                with mock.patch.dict(pve.CAMPAIGN_WAVE_HP_SCALES, {}, clear=True):
                    original = spawn(sector, stage)
                adjusted = spawn(sector, stage)
                self.assertAlmostEqual(adjusted.max_hp, original.max_hp * factor)
                self.assertEqual(adjusted.damage, original.damage)


    def test_wave_damage_scale_is_local(self):
        def spawn(sector, stage):
            combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage, ship_level=15)
            with mock.patch.object(pve.random, "choices", return_value=["lancer"]):
                combat._spawn_single_enemy()
            return combat.enemies[0]

        for sector, stage in ((1, 13), (1, 12), (1, 14), (2, 13)):
            with self.subTest(sector=sector, stage=stage):
                with mock.patch.dict(pve.CAMPAIGN_WAVE_DAMAGE_SCALES, {}, clear=True):
                    original = spawn(sector, stage)
                adjusted = spawn(sector, stage)
                scale = .45 if (sector, stage) == (1, 13) else 1.0
                self.assertAlmostEqual(adjusted.max_hp, original.max_hp)
                self.assertEqual(adjusted.damage, max(1, round(original.damage * scale)))

    def test_boss_rewards_remain_independent_of_new_curves(self):
        for sector, planet in pve.campaign_system.PLANETS.items():
            for stage in planet["bosses"]:
                _, _, reward = pve.encounter_stats_for_stage(stage, sector)
                cfg = pve.boss_cfg_for(sector, stage) or pve.BOSS_DATA[stage]
                self.assertEqual(reward, round(cfg["reward"] * pve.campaign_reward_mult(sector)))

if __name__ == "__main__":
    unittest.main()
