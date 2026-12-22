"""Central drive scaling and runtime fire cadence regressions."""
import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
_data_dir = tempfile.TemporaryDirectory(prefix="cs_drive_rate_")
os.environ["CS_DATA_DIR"] = _data_dir.name

import pygame

pygame.init()
pygame.display.set_mode((960, 540))

import module_system
import pve_system
import rpg_config
import skill_tree
from pve_system import Enemy, Projectile


class DriveFireRateTests(unittest.TestCase):
    def make_combat(self, level=1, skill_mods=None, gear_mods=None):
        combat = pve_system.PvECombat(False, campaign_id=1, stage_id=1)
        combat.speed_level = level
        combat.skill_mods = dict(skill_mods or {})
        combat.gear_mods = dict(gear_mods or {})
        combat.spawn_queue = 0
        combat.spawn_timer = 10_000.0
        combat.enemy_attacks_enabled = False
        target = Enemy(
            name="RATE TEST", hp=1_000_000_000, max_hp=1_000_000_000,
            damage=0, speed=0, reward=0, enemy_type="skitter",
            x=400.0, y=270.0)
        combat.enemies = [target]
        combat._rate_events = []
        combat.record_arena_projectile = (
            lambda kind, is_drone: combat._rate_events.append(
                (combat.combat_time, bool(is_drone))))
        return combat

    def test_linear_drive_multiplier_for_all_fifteen_levels(self):
        for level in range(1, 16):
            with self.subTest(level=level):
                expected = 1.0 + 0.08 * (level - 1)
                self.assertAlmostEqual(
                    rpg_config.drive_fire_rate_multiplier(level), expected)
        self.assertAlmostEqual(
            rpg_config.drive_fire_rate_multiplier(15), 2.12)

    def test_attack_interval_applies_drive_skills_and_champion_once(self):
        combat = self.make_combat(
            15,
            skill_mods={"rate_mult": 0.94 ** 5, "gear_amp": 0.20,
                        "cannon_multilauf": 2},
            gear_mods={"rate_mult": 1.0 / 1.20})
        expected = (0.8 * rpg_config.BAL_PLAYER_RATE / 2.12
                    * (0.94 ** 5) / 1.20)
        self.assertAlmostEqual(combat.attack_rate, expected)
        self.assertEqual(combat.cannon_count, 1)
        self.assertEqual(len(combat.main_cannon_type.projectile_angles), 3)

    def test_temporary_rate_effects_multiply_the_interval_once(self):
        combat = self.make_combat(
            15,
            skill_mods={"rate_mult": 0.94 ** 2, "adrenaline_cool": 1},
            gear_mods={"rate_mult": 1.0 / 1.10})
        combat.overdrive_timer = 2.0
        combat.player_hp = combat.max_player_hp * 0.25
        expected = (0.8 * rpg_config.BAL_PLAYER_RATE / 2.12
                    * (0.94 ** 2) / 1.10 * 0.5 * 0.75)
        self.assertAlmostEqual(combat.attack_rate, expected)

    def test_displayed_drive_multiplier_matches_runtime_interval(self):
        for level in range(1, 16):
            display = module_system.module_effect_values("antrieb", level)[0]
            expected_rate = rpg_config.drive_fire_rate_multiplier(level)
            self.assertIn(f"x{expected_rate:.2f}", display)
            combat = self.make_combat(level)
            self.assertAlmostEqual(
                combat.attack_rate,
                0.8 * rpg_config.BAL_PLAYER_RATE / expected_rate)
        self.assertIn("+8%", module_system.module_next_effect("antrieb", 1))

    def test_measured_shot_intervals_track_frame_time_at_three_fps_rates(self):
        for fps in (30, 60, 144):
            for level in (1, 8, 15):
                with self.subTest(fps=fps, level=level):
                    combat = self.make_combat(level)
                    dt = 1.0 / fps
                    for _ in range(round(15.0 * fps)):
                        combat.update(dt, center=(100, 270),
                                      cannon_positions=[(130, 270)])
                    times = [t for t, drone in combat._rate_events if not drone]
                    self.assertGreater(len(times), 4)
                    intervals = [b - a for a, b in zip(times, times[1:])]
                    self.assertLessEqual(
                        max(abs(interval - combat.attack_rate)
                            for interval in intervals), dt + 1e-8)

    def test_pause_keeps_projectiles_and_resume_does_not_catch_up(self):
        combat = self.make_combat(15)
        existing = Projectile(
            x=220, y=90, vx=1, vy=0, damage=1, color=(0, 255, 255),
            size=2, speed=5, kind="player")
        combat.projectiles.append(existing)
        self.assertFalse(combat.toggle_main_fire())
        for _ in range(300):
            combat.update(1.0 / 30.0, center=(100, 270),
                          cannon_positions=[(130, 270)])
        self.assertEqual(combat._rate_events, [])
        self.assertIn(existing, combat.projectiles)
        self.assertGreater(existing.x, 220)

        self.assertTrue(combat.toggle_main_fire())
        combat.update(1.0 / 60.0, center=(100, 270),
                      cannon_positions=[(130, 270)])
        self.assertEqual(len(combat._rate_events), 1)
        combat.update(1.0 / 60.0, center=(100, 270),
                      cannon_positions=[(130, 270)])
        self.assertEqual(len(combat._rate_events), 1)

    def test_fractional_time_is_preserved_at_fixed_and_variable_frame_rates(self):
        for steps in ((1 / 30,), (1 / 60,), (1 / 144,),
                      (1 / 30, 1 / 144, .05, 1 / 60, .009)):
            for drive in (1, 8, 15):
                with self.subTest(steps=steps, drive=drive):
                    combat = self.make_combat(drive, {"rate_mult": .94 ** 5,
                                                      "cannon_multilauf": 2})
                    interval = combat.attack_rate
                    elapsed, i = 0.0, 0
                    while elapsed < 20.0 - 1e-8:
                        dt = min(steps[i % len(steps)], 20.0 - elapsed)
                        combat.update(dt, center=(100, 270),
                                      cannon_positions=[(130, 270)])
                        elapsed += dt
                        i += 1
                    salvos = len(set(t for t, _ in combat._rate_events))
                    self.assertLessEqual(abs(salvos - 20.0 / interval), 1.01)
                    self.assertEqual(len(combat._rate_events), 3 * salvos)

    def test_long_update_retains_all_elapsed_intervals(self):
        combat = self.make_combat(15, {"rate_mult": .94 ** 5})
        interval = combat.attack_rate
        combat.update(1.0, center=(100, 270), cannon_positions=[(130, 270)])
        self.assertEqual(len(combat._rate_events), 1 + int(1.0 / interval))
        self.assertGreater(combat.auto_fire_timer, 0)
        self.assertLessEqual(combat.auto_fire_timer, interval)

    def test_rapid_pause_toggle_cannot_reset_cooldown(self):
        combat = self.make_combat(1)
        combat.update(.01, center=(100, 270), cannon_positions=[(130, 270)])
        for _ in range(10):
            combat.toggle_main_fire()
            combat.toggle_main_fire()
            combat.update(.01, center=(100, 270), cannon_positions=[(130, 270)])
        self.assertEqual(len(combat._rate_events), 1)
        combat.toggle_main_fire()
        combat.update(5.0, center=(100, 270), cannon_positions=[(130, 270)])
        combat.toggle_main_fire()
        combat.update(.01, center=(100, 270), cannon_positions=[(130, 270)])
        self.assertEqual(len(combat._rate_events), 2)

    def test_rate_skill_display_matches_interval_and_rate(self):
        for level in range(1, 6):
            factor = rpg_config.QUICK_FIRE_INTERVAL_FACTOR ** level
            text = skill_tree.effect_text("waffen_rate", level)
            self.assertIn(f"{100 * (1 - factor):.1f}".replace(".", ","), text)
            self.assertIn(f"{100 * (1 / factor - 1):.1f}".replace(".", ","), text)


if __name__ == "__main__":
    unittest.main()
