import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_mantis_"))

import pve_system as pve
import mantis_mechanics as mantis
import boss_attack_sequences as sequences
from enemy_animation_system import locomotion_clip


class MantisTests(unittest.TestCase):
    def setUp(self):
        self.combat = pve.PvECombat(False, campaign_id=6, stage_id=15)
        self.combat.spawn_queue = 0
        x = pve.BOSS_HOLD_X["obsidian_mantis"]
        self.boss = pve.Enemy("Mantis", 10000., 10000., 20, 0., 0,
            "obsidian_mantis", x=x, y=270., is_boss=True)
        self.boss.base_y = 270.
        self.combat.enemies = [self.boss]
        self.combat.boss_ref = self.boss
        self.combat.player_hp = self.combat.max_player_hp = 100000.
        self.state = self.boss.mantis_state

    def guard(self):
        self.state.begin_guard()
        self.combat._update_authored_boss(self.boss, 100., 270., mantis.CONFIG.counter_prepare)
        self.assertEqual(self.state.stage, "hold")

    def shot(self, drone=False, piercing=False):
        return pve.Projectile(self.boss.x - 110, self.boss.y, 1, 0, 20,
            (0, 255, 255), 4, speed=600, kind="player",
            is_drone=drone, piercing=piercing)

    def test_prepare_hold_timeout_and_recovery(self):
        self.state.begin_guard()
        self.combat._update_authored_boss(self.boss, 100., 270., .9)
        self.assertEqual(self.state.stage, "prepare")
        self.combat._update_authored_boss(self.boss, 100., 270., .1)
        self.assertEqual(self.state.stage, "hold")
        self.combat._update_authored_boss(self.boss, 100., 270., mantis.CONFIG.counter_hold)
        self.assertEqual(self.state.stage, "recovery")
        self.combat._update_authored_boss(self.boss, 100., 270., mantis.CONFIG.counter_recovery)
        self.assertFalse(self.state.stage)
        self.assertFalse(self.boss.boss_sequence_key)

    def test_first_cannon_hit_triggers_once_drones_still_damage(self):
        self.guard()
        hp = self.boss.hp
        self.combat.projectiles = [self.shot(drone=True), self.shot(piercing=True), self.shot()]
        self.combat.update(.2, (100., 270.), [])
        self.assertEqual(self.state.stage, "triggered")
        self.assertLess(self.boss.hp, hp)
        self.combat.update(.01, (100., 270.), [])
        self.assertEqual(self.state.stage, "attack")
        self.assertEqual(self.boss.boss_sequence_key, "mantis_counter")
        self.assertFalse(any(p.kind == "enemy" for p in self.combat.projectiles))

    def test_pause_does_not_remove_in_flight_rounds(self):
        self.guard()
        self.combat.projectiles = [self.shot()]
        self.combat.toggle_main_fire()
        self.combat.update(.2, (100., 270.), [(125., 270.)])
        self.assertEqual(self.state.stage, "triggered")

    def test_all_cannon_levels_can_trigger_only_one_counter(self):
        for level in range(3):
            with self.subTest(level=level):
                self.setUp()
                self.combat.cannon_mode_override = level
                self.guard()
                self.combat.update(.01, (100., 270.), [(125., 270.)])
                self.assertEqual(len([p for p in self.combat.projectiles if p.kind == "player"]),
                                 len(self.combat.main_cannon_type.projectile_angles))
                for _ in range(30):
                    self.combat.update(1/30, (100., 270.), [])
                self.assertIn(self.state.stage, ("attack", ""))
                self.assertNotEqual(self.state.stage, "hold")

    def test_phase_two_hurt_and_death_keep_transformed_art(self):
        import main
        self.boss.boss_phase = 2
        self.boss.hurt_t = .1
        with patch.object(main, "_load_new_enemy_clip", return_value=[object()]):
            self.assertEqual(main._boss_animation_frames(self.boss, self.boss.enemy_type)[0],
                             "phase2_idle")
            self.boss.boss_phase_state = "dying"
            self.assertEqual(main._boss_animation_frames(self.boss, self.boss.enemy_type)[0],
                             "phase2_idle")

    def test_combo_has_distinct_contact_windows(self):
        self.boss.boss_sequence_cursor = 4
        self.boss.boss_sequence_wait = 0.
        for _ in range(100):
            self.combat._update_authored_boss(self.boss, 100., 270., 1/30)
            if not self.boss.boss_sequence_key:
                break
        self.assertEqual(self.boss.boss_attack_key, "mantis_combo")
        self.assertEqual(self.boss.boss_sequence_hits, {6, 14, 22})

    def test_dash_moves_then_attacks_and_returns_in_both_forms(self):
        for phase in (1, 2):
            with self.subTest(phase=phase):
                self.setUp()
                self.boss.boss_phase = phase
                self.boss.boss_sequence_cursor = 5 if phase == 1 else 1
                home = self.boss.x
                positions, keys = [], set()
                for _ in range(220):
                    self.combat.update(1/30, (100., 270.), [])
                    positions.append(self.boss.x)
                    keys.add(self.boss.boss_sequence_key)
                    if self.state.home is None and len(positions) > 10:
                        break
                self.assertLess(min(positions), home - 50)
                self.assertIn("mantis_p2_slash" if phase == 2 else "mantis_combo", keys)
                self.assertAlmostEqual(self.boss.x, home, delta=5)

    def test_phase_transition_clears_guard_and_dash(self):
        self.guard()
        self.state.home = (self.boss.x, self.boss.y)
        self.combat._apply_enemy_damage(self.boss, self.boss.max_hp * 10)
        self.assertEqual(self.boss.boss_phase_state, "transforming")
        self.assertFalse(self.state.stage)
        self.assertIsNone(self.state.home)

    def test_phase_two_has_only_transformed_action_clips(self):
        self.boss.boss_phase = 2
        self.assertEqual({a.clip for a in sequences.sequences_for(self.boss)},
                         {"phase2_attack", "phase2_dash"})

    def test_walk_and_swing_effects_use_authored_assets(self):
        self.assertEqual(locomotion_clip("obsidian_mantis", 30, 30), "walk")
        self.assertEqual(mantis.swing_fx("mantis_p2_slash", 8, "mantis_cross"), "mantis_blade")
        self.assertEqual(mantis.swing_fx("mantis_p2_slash", 20, "mantis_cross"), "mantis_cross")
        slash = next(a for a in sequences.sequences_for(self.boss) if a.key == "blade_slash_2")
        self.assertEqual(slash.hits, (5, 10))


if __name__ == "__main__":
    unittest.main()
