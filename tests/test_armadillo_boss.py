"""Regression tests for the Colossal Armadillo's dedicated roll encounter."""
import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_armadillo_"))

import pygame

import combat_test_arena as arena_module
import pve_system as pve


class ArmadilloBossTests(unittest.TestCase):
    def setUp(self):
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        pygame.display.set_mode((960, 540))
        self.combat = arena_module.ArenaCombat(
            is_idle=False, campaign_id=3, stage_id=15)
        self.combat.arena_tactical_enabled = True
        self.combat.auto_fire_enabled = False
        self.combat.enemies.clear()
        self.combat.projectiles.clear()
        self.combat.spawn_queue = 0
        self.enemy = pve.Enemy(
            "KOLLOSS-PANZER", 10000, 10000, 34, 21, 0,
            "colossal_armadillo", x=620, y=270, is_boss=True, dr=.2)
        self.enemy.base_y = 270
        self.enemy.armadillo_state = "guarded"
        self.enemy.armadillo_timer = 100.0
        self.combat.enemies.append(self.enemy)
        self.combat.boss_ref = self.enemy

    def update_for(self, seconds, *, center=(100, 270), step=1 / 60):
        remaining = float(seconds)
        while remaining > 1e-12:
            dt = min(step, remaining)
            self.combat.update(dt, center=center)
            remaining -= dt

    def begin_roll(self):
        self.enemy.armadillo_state = "guarded"
        self.enemy.armadillo_timer = 0.0
        self.combat.update(.01, center=(100, 270))
        self.assertEqual(self.enemy.armadillo_state, "windup")
        self.update_for(pve.ARMADILLO_COMBAT["windup_duration"])
        self.assertEqual(self.enemy.armadillo_state, "rolling")

    def test_only_armadillo_loses_generic_boss_salvos(self):
        self.assertEqual(pve.BOSS_ATTACKS["colossal_armadillo"], ())
        self.assertEqual(pve.BOSS_TYPE_CFG["colossal_armadillo"]["extra_attacks"], ())
        self.assertEqual(len(pve.BOSS_ATTACKS["interceptor"]), 2)
        self.assertEqual(len(pve.BOSS_ATTACKS["dreadmaw_behemoth"]), 2)

    def test_all_campaign_slots_spawn_with_the_dedicated_armadillo_state(self):
        import campaign_system

        slots = [(campaign, int(stage))
                 for campaign, planet in campaign_system.PLANETS.items()
                 for stage, boss_id in planet.get("bosses", {}).items()
                 if boss_id == "colossal_armadillo"]
        self.assertEqual(len(slots), 5)
        for campaign, stage in slots:
            combat = pve.PvECombat(is_idle=False, campaign_id=campaign,
                                   stage_id=stage)
            combat._spawn_single_enemy()
            boss = combat.boss_ref
            self.assertIsNotNone(boss, (campaign, stage))
            self.assertEqual(boss.enemy_type, "colossal_armadillo")
            self.assertEqual(boss.armadillo_state, "approach")

    def test_closed_rolling_and_recovery_damage_multipliers_cover_all_sources(self):
        for state in ("guarded", "rolling", "recovery"):
            multiplier = 1.0
            multiplier *= 1.0 - self.enemy.dr
            multiplier *= pve.armadillo_incoming_damage_multiplier(state)
            expected = int(100 * multiplier)
            self.enemy.armadillo_state = state
            for source in ("cannon", "drone", "champion"):
                self.enemy.hp = 10000
                dealt = self.combat._apply_enemy_damage(
                    self.enemy, 100, source=source)
                self.assertEqual(dealt, expected, (state, source))

    def test_roll_is_telegraphed_moves_body_and_enters_three_second_recovery(self):
        self.begin_roll()
        start_x = self.enemy.x
        self.update_for(pve.ARMADILLO_COMBAT["roll_duration"])
        self.assertLess(self.enemy.x, start_x - 300)
        self.assertAlmostEqual(self.enemy.x,
                               self.enemy.armadillo_roll_target_x, delta=.01)
        self.assertEqual(self.enemy.armadillo_state, "recovery")
        self.assertAlmostEqual(self.enemy.armadillo_timer,
                               pve.ARMADILLO_COMBAT["recovery_duration"])

    def test_contact_damage_is_once_per_roll_and_shield_uses_shared_damage_path(self):
        self.begin_roll()
        self.assertTrue(self.combat.activate_shield_guard())
        start_hp = self.combat.player_hp
        recorded_before = self.combat.arena_metrics["damage_taken"]
        self.update_for(pve.ARMADILLO_COMBAT["roll_duration"])
        expected = max(1, int(self.enemy.damage * 1.125 * .25))
        self.assertEqual(self.combat.arena_metrics["damage_taken"] - recorded_before, expected)
        self.assertLess(self.combat.player_hp, start_hp)
        self.assertGreater(self.combat.shield_guard_feedback_amount, 0)
        self.update_for(.8)
        self.assertEqual(self.combat.arena_metrics["armadillo_hits"], 1)

    def test_vertical_dodge_clears_locked_roll_lane(self):
        self.begin_roll()
        self.update_for(.5)
        start_hp = self.combat.player_hp
        # The lower side of the rolled silhouette leaves room for this dodge.
        self.assertTrue(self.combat.activate_dodge(1))
        self.update_for(.4)
        self.assertEqual(self.combat.player_hp, start_hp)
        self.assertEqual(self.combat.dodge_avoided_hits, 1)
        self.assertEqual(self.combat.arena_metrics["armadillo_dodges"], 1)

    def test_roll_lane_and_endpoint_do_not_retarget_after_telegraph_starts(self):
        self.enemy.armadillo_state = "guarded"
        self.enemy.armadillo_timer = 0.0
        self.combat.update(.01, center=(100, 270))
        self.assertEqual(self.enemy.armadillo_state, "windup")
        locked_lane = self.enemy.armadillo_roll_lane_y
        locked_endpoint = self.enemy.armadillo_roll_target_x
        self.update_for(.75, center=(100, 400))
        self.assertEqual(self.enemy.armadillo_roll_lane_y, locked_lane)
        self.assertEqual(self.enemy.armadillo_roll_target_x, locked_endpoint)
        self.assertEqual(locked_lane, 270)
        self.assertEqual(locked_endpoint, 210)

    def test_cycle_returns_to_guard_without_emitting_projectile_salvos(self):
        self.begin_roll()
        self.update_for(pve.ARMADILLO_COMBAT["roll_duration"])
        self.update_for(pve.ARMADILLO_COMBAT["recovery_duration"])
        self.assertEqual(self.enemy.armadillo_state, "returning")
        self.update_for(2.0)
        self.assertEqual(self.enemy.armadillo_state, "guarded")
        self.assertAlmostEqual(self.enemy.x,
                               pve.BOSS_HOLD_X["colossal_armadillo"], delta=.01)
        self.assertFalse(self.combat.projectiles)
        self.assertEqual(self.combat.credits, 0)
        self.assertEqual(self.combat.arena_metrics["suppressed_rewards"], 0)

    def test_arena_reward_and_quest_hooks_remain_isolated(self):
        self.combat._grant_kill_rewards(self.enemy)
        self.combat._quest_kill_book()
        self.assertEqual(self.combat.credits, 0)
        self.assertEqual(self.combat.arena_metrics["suppressed_rewards"], 1)
        self.assertEqual(self.combat.arena_metrics["suppressed_quest_events"], 1)

    def test_authored_roll_art_is_used_and_renderer_handles_each_state(self):
        import main

        frames = main._load_boss_art_frames("colossal_armadillo", "skill2")
        self.assertEqual(len(frames), 8)
        roll_frames = frames[3:6]
        self.assertEqual(len(roll_frames), 3)
        self.assertTrue(all(frame.get_bounding_rect().width for frame in roll_frames))
        self.assertEqual([pygame.image.tobytes(frame, "RGBA")
                          for frame in roll_frames],
                         [pygame.image.tobytes(roll_frames[0], "RGBA")] * 3)
        self.enemy.armadillo_state = "rolling"
        state, selected, fps, loop = main._boss_animation_frames(
            self.enemy, "colossal_armadillo")
        self.assertEqual(state, "rolling")
        self.assertEqual(len(selected), 32)
        self.assertEqual(selected[0].get_width(),
                         main.load_enemy_anim("colossal_armadillo", "idle")[0].get_width())
        self.assertEqual(fps, 14.0)
        self.assertTrue(loop)

        surface = pygame.Surface((960, 540), pygame.SRCALPHA)
        transform = lambda x, y: (x, y)
        for state in ("guarded", "windup", "rolling", "recovery"):
            self.enemy.armadillo_state = state
            main._draw_boss_attacks(surface, self.combat, transform, 1.0, 0)


if __name__ == "__main__":
    unittest.main()
