import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import campaign_system
import pve_system as pve
import rpg_config


class BossScalingProgressionTests(unittest.TestCase):
    def _spawn_boss(self, campaign=1, stage=5, ng_plus=0, build=None):
        combat = pve.PvECombat(is_idle=False, campaign_id=campaign,
                               stage_id=stage, ng_plus=ng_plus)
        for key, value in (build or {}).items():
            setattr(combat, key, value)
        combat._spawn_single_enemy()
        self.assertEqual(len(combat.enemies), 1)
        return combat, combat.enemies[0]

    def test_boss_hp_is_independent_of_player_damage_sources(self):
        builds = (
            {},
            {"dmg_level": 15, "speed_level": 15, "cannon_count_level": 8,
             "hangar_level": 7},
            {"skill_mods": {"dmg_pct": 4.0, "crit_chance": 0.9,
                             "crit_mult": 8.0, "boss_dmg_pct": 2.0},
             "gear_mods": {"dmg_pct": 3.0, "crit_chance": 0.9,
                           "boss_dmg_pct": 2.0}},
            {"champ_skills": [{"hero": "test", "boss_dmg_pct": 9.0}],
             "dmg_level": 15, "cannon_count_level": 8, "hangar_level": 7},
        )
        for campaign, stage in ((1, 5), (4, 10), (8, 15), (15, 15)):
            with self.subTest(campaign=campaign, stage=stage):
                values = [self._spawn_boss(campaign, stage, build=b)[1].hp
                          for b in builds]
                self.assertEqual(len(set(values)), 1)

    def test_all_45_campaign_encounters_use_regular_hp_and_single_multipliers(self):
        encounters = 0
        for campaign, planet in campaign_system.PLANETS.items():
            for stage, boss_type in planet["bosses"].items():
                with self.subTest(campaign=campaign, stage=stage,
                                  boss=boss_type):
                    cfg = pve.boss_cfg_for(campaign, stage)
                    for ng in (0, 2):
                        expected_hp, expected_damage, _ = pve.encounter_stats_for_stage(stage, campaign, ng)
                        _combat, enemy = self._spawn_boss(campaign, stage, ng)
                        self.assertEqual(enemy.enemy_type, cfg["type"] if cfg else
                                         campaign_system.elite_type_for(campaign, stage))
                        self.assertEqual(enemy.is_elite, cfg is None)
                        self.assertAlmostEqual(enemy.max_hp, expected_hp)
                        self.assertEqual(enemy.damage, round(expected_damage))
                    encounters += 1
        self.assertEqual(encounters, 45)

    def test_ng_plus_multiplier_is_applied_once_to_hp_damage_and_reward(self):
        campaign, stage, ng = 7, 10, 3
        cfg = pve.boss_cfg_for(campaign, stage)
        expected_hp, expected_damage, expected_reward = pve.boss_stats_for_stage(
            stage, campaign, ng)
        _combat, enemy = self._spawn_boss(campaign, stage, ng)
        self.assertAlmostEqual(enemy.max_hp, expected_hp)
        self.assertEqual(enemy.damage, round(expected_damage))
        self.assertEqual(enemy.reward, expected_reward)
        self.assertEqual(enemy.dr, cfg["dr"])

    def test_normal_enemy_stats_do_not_change_with_player_build(self):
        build_a = {}
        build_b = {"dmg_level": 15, "speed_level": 15,
                   "cannon_count_level": 8, "hangar_level": 7,
                   "skill_mods": {"dmg_pct": 3.0, "crit_chance": 0.9},
                   "gear_mods": {"dmg_pct": 2.0}}
        results = []
        for build in (build_a, build_b):
            random.seed(221)
            combat = pve.PvECombat(is_idle=False, campaign_id=3, stage_id=4)
            for key, value in build.items():
                setattr(combat, key, value)
            combat._spawn_single_enemy()
            enemy = combat.enemies[0]
            results.append((enemy.enemy_type, enemy.hp, enemy.damage,
                            enemy.reward))
        self.assertEqual(results[0], results[1])

    def test_boss_can_be_killed_by_simultaneous_high_damage_projectiles_once(self):
        combat, _ = self._spawn_boss(campaign=1, stage=15)
        boss = combat.enemies[0]
        boss.x = pve.BOSS_HOLD_X.get(boss.enemy_type, 440.0)
        boss.y = 270.0
        boss.hp = 1.0
        boss.boss_attack_phase = "fire"
        boss.boss_attack_timer = 0.2
        combat.spawn_queue = 0
        combat.projectiles = [
            pve.Projectile(boss.x, boss.y, 0, 0, 100000,
                           (255, 255, 255), 5, speed=0, kind="player")
            for _ in range(3)
        ]
        before_credits = combat.credits
        combat.update(1 / 60, center=(100, 270), cannon_positions=[])
        self.assertEqual(boss.boss_phase_state, "dying")
        self.assertIn(boss, combat.enemies)
        self.assertEqual(combat.kill_stats["boss"], 0)
        self.assertEqual(combat.credits, before_credits)
        combat.update(boss.boss_phase_duration + .01, center=(100, 270), cannon_positions=[])
        self.assertEqual(combat.enemies, [])
        self.assertTrue(combat.stage_cleared)
        self.assertEqual(combat.kill_stats["boss"], 1)
        self.assertEqual(combat.credits - before_credits,
                         int(boss.reward * pve.BAL_CREDITS * pve.ACTIVE_CREDIT_SCALE))

    def test_final_boss_requires_both_pools_before_rewards(self):
        combat, _ = self._spawn_boss(campaign=8, stage=15)
        boss = combat.enemies[0]
        self.assertEqual(boss.phase_visual, "")
        boss.x = pve.BOSS_HOLD_X[boss.enemy_type]
        boss.max_hp = 100.0
        boss.hp = 49.0
        boss.enraged = False
        boss.boss_attack_phase = "fire"
        boss.boss_attack_timer = 0.2
        combat.spawn_queue = 0
        combat.projectiles = [pve.Projectile(
            boss.x, boss.y, 0, 0, 100000, (255, 255, 255), 5,
            speed=0, kind="player")]
        combat.update(1 / 60, center=(100, 270), cannon_positions=[])
        self.assertEqual(boss.boss_phase_state, "transforming")
        self.assertFalse(combat.stage_cleared)
        self.assertEqual(combat.kill_stats["boss"], 0)
        combat.update(boss.boss_phase_duration, center=(100, 270), cannon_positions=[])
        self.assertTrue(boss.enraged)
        self.assertEqual(boss.visual_type, "void_lurker")
        self.assertEqual(boss.hp, boss.max_hp)
        combat._apply_enemy_damage(boss, 100000)
        self.assertEqual(boss.boss_phase_state, "dying")
        combat.update(boss.boss_phase_duration, center=(100, 270), cannon_positions=[])
        self.assertEqual(combat.enemies, [])
        self.assertTrue(combat.stage_cleared)
        self.assertEqual(combat.kill_stats["boss"], 1)


if __name__ == "__main__":
    unittest.main()
