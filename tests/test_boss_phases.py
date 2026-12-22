import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pve_system as pve
from boss_phases import BOSS_PHASES, BossPhaseConfig


class BossPhaseTests(unittest.TestCase):
    def encounter(self, kind="astral_centaur"):
        combat = pve.PvECombat(is_idle=False, stage_id=15)
        boss = pve.Enemy(kind, 100, 100, 20, 30, 50, kind,
                         x=440, y=270, is_boss=True)
        boss.visual_type = kind
        combat.enemies = [boss]
        combat.boss_ref = boss
        combat.spawn_queue = 0
        return combat, boss

    def test_no_threshold_and_no_overflow_across_pools(self):
        combat, boss = self.encounter()
        combat._apply_enemy_damage(boss, 60)
        combat.update(.01, cannon_positions=[])
        self.assertEqual((boss.boss_phase, boss.boss_phase_state, boss.hp),
                         (1, "combat", 40))
        combat._apply_enemy_damage(boss, 1000000)
        self.assertEqual((boss.boss_phase_state, boss.hp), ("transforming", 0))
        self.assertEqual(combat._apply_enemy_damage(boss, 1000000), 0)
        self.assertEqual(combat.kill_stats["boss"], 0)
        combat.update(boss.boss_phase_duration / 2, cannon_positions=[])
        self.assertEqual(boss.boss_phase_state, "transforming")
        combat.update(boss.boss_phase_duration, cannon_positions=[])
        self.assertEqual((boss.boss_phase, boss.hp, boss.max_hp), (2, 100, 100))
        self.assertEqual(combat.kill_stats["boss"], 0)

    def test_transformation_suspends_attacks_and_module_damage(self):
        combat, boss = self.encounter()
        combat._apply_enemy_damage(boss, 1000)
        x = boss.x
        module = pve.BossModule("test", boss.enemy_type, 0, 0, 10, 20, 20)
        self.assertEqual(combat._apply_enemy_damage(boss, 100, module=module), 0)
        with patch.object(combat, "_update_boss_attack") as attack, \
                patch.object(combat, "_boss_extra_attack") as extra:
            combat.update(.1, cannon_positions=[])
            attack.assert_not_called()
            extra.assert_not_called()
        self.assertEqual(boss.x, x)
        self.assertEqual(module.hp, 20)

    def test_configurable_pool_and_final_rewards_once_after_death(self):
        combat, boss = self.encounter()
        with patch.dict(BOSS_PHASES, {"astral_centaur": BossPhaseConfig(
                phase2_hp=250, transform_seconds=.2, death_seconds=.3)}):
            combat._apply_enemy_damage(boss, 1000)
            combat.update(.2, cannon_positions=[])
            self.assertEqual((boss.hp, boss.max_hp), (250, 250))
            combat._apply_enemy_damage(boss, 1000)
            self.assertEqual(boss.boss_phase_state, "dying")
            self.assertEqual(combat.kill_stats["boss"], 0)
            self.assertEqual(combat._apply_enemy_damage(boss, 1000), 0)
            combat.update(.3, cannon_positions=[])
            self.assertEqual(combat.kill_stats["boss"], 1)
            self.assertTrue(combat.stage_cleared)
            combat.update(.1, cannon_positions=[])
            self.assertEqual(combat.kill_stats["boss"], 1)

    def test_simultaneous_projectiles_cannot_skip_transformation(self):
        combat, boss = self.encounter()
        combat.projectiles = [pve.Projectile(
            boss.x, boss.y, 0, 0, 100000, (255, 255, 255), 5,
            speed=0, kind="player") for _ in range(3)]
        combat.update(1 / 60, cannon_positions=[])
        self.assertEqual(boss.boss_phase_state, "transforming")
        self.assertIn(boss, combat.enemies)
        self.assertFalse(combat.stage_cleared)
        self.assertEqual(combat.kill_stats["boss"], 0)

    def test_phase_two_renderer_uses_only_registered_form_art(self):
        import main
        combat, boss = self.encounter("dreadmaw_behemoth")
        combat._apply_enemy_damage(boss, 1000)
        with patch.object(main, "_load_new_enemy_clip", return_value=[object()]):
            self.assertEqual(main._boss_animation_frames(boss, boss.enemy_type)[0],
                             "phase2_transform")
            combat.update(boss.boss_phase_duration, cannon_positions=[])
            boss.boss_anim_state = "attack"
            boss.boss_attack_key = "shock_ring"
            self.assertEqual(main._boss_animation_frames(boss, boss.enemy_type)[0],
                             "phase2_attack")
            boss.boss_attack_key = "maw_barrage"
            self.assertEqual(main._boss_animation_frames(boss, boss.enemy_type)[0],
                             "phase2_idle")

    def test_single_form_boss_keeps_immediate_defeat(self):
        combat, boss = self.encounter("brute")
        combat.projectiles = [pve.Projectile(
            boss.x, boss.y, 0, 0, 100000, (255, 255, 255), 5,
            speed=0, kind="player")]
        combat.update(1 / 60, cannon_positions=[])
        self.assertEqual(combat.enemies, [])
        self.assertEqual(combat.kill_stats["boss"], 1)
