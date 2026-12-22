import json
import math
import unittest
from pathlib import Path

import campaign_system
from enemy_movement import MOVEMENT_PROFILES, approach_velocity, profile_for
from pve_system import Enemy, PvECombat


ROOT = Path(__file__).resolve().parents[1]


class EnemyMovementProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "enemy_asset_registry.json").read_text(
            encoding="utf-8"))
        cls.records = {row["id"]: row for row in cls.registry["enemies"]}
        cls.normal_ids = set().union(*(
            set(profile.get("roster", ())) for profile in campaign_system.PLANETS.values()
        ))
        cls.boss_ids = {boss for profile in campaign_system.PLANETS.values()
                        for boss in profile.get("bosses", {}).values() if boss is not None}

    def test_every_active_campaign_enemy_has_a_profile_and_registry_record(self):
        active = self.normal_ids | self.boss_ids
        self.assertEqual(len(self.normal_ids), 12)
        self.assertEqual(len(self.boss_ids), 12)
        self.assertTrue(active <= MOVEMENT_PROFILES.keys())
        self.assertTrue(active <= self.records.keys())
        for enemy_id in active:
            self.assertTrue(profile_for(enemy_id)["kind"])

    def test_normal_roster_has_authored_move_and_idle_frames(self):
        import main
        for enemy_id in sorted(self.normal_ids):
            with self.subTest(enemy=enemy_id):
                states = self.records[enemy_id]["animation_states"]
                self.assertGreaterEqual(states["idle"]["frame_count"], 2)
                self.assertGreaterEqual(states["move"]["frame_count"], 2)
                self.assertGreaterEqual(len(main.load_enemy_anim(enemy_id, "idle")), 2)
                self.assertGreaterEqual(len(main.load_enemy_anim(enemy_id, "move")), 2)

    def test_brute_and_interceptor_bosses_have_move_animation_profiles(self):
        import main
        for enemy_id in ("brute", "interceptor"):
            with self.subTest(enemy=enemy_id):
                states = self.records[enemy_id]["animation_states"]
                self.assertGreaterEqual(states["move"]["frame_count"], 2)
                self.assertIn(enemy_id, self.boss_ids)
                self.assertGreaterEqual(len(main.load_enemy_anim(enemy_id, "move")), 2)
                moving = type("Boss", (), {
                    "move_velocity": 50.0, "boss_anim_state": "idle"})()
                stationary = type("Boss", (), {
                    "move_velocity": 0.0, "boss_anim_state": "idle"})()
                attacking = type("Boss", (), {
                    "move_velocity": 50.0, "boss_anim_state": "attack"})()
                self.assertIsNotNone(main._boss_locomotion_animation(moving, enemy_id))
                self.assertIsNone(main._boss_locomotion_animation(stationary, enemy_id))
                self.assertIsNone(main._boss_locomotion_animation(attacking, enemy_id))

    def test_missing_boss_move_sequences_are_explicit_in_registry(self):
        missing = {enemy_id for enemy_id in self.boss_ids
                   if self.records[enemy_id]["animation_states"]["move"]["frame_count"] < 2}
        self.assertEqual(missing, {
            "astral_centaur", "colossal_armadillo", "corrupted_gryphon",
            "dragon", "dreadmaw_behemoth", "obsidian_mantis",
            "primordial_serpent", "shadow_weave", "spire_walker", "void_lurker",
        })

    def test_lich_phase_visual_is_registered_and_has_no_move_sequence(self):
        states = self.records["lich_dragon"]["animation_states"]
        self.assertGreaterEqual(states["idle"]["frame_count"], 2)
        self.assertLess(states["move"]["frame_count"], 2)
        self.assertIn("lich_dragon", MOVEMENT_PROFILES)

    def test_acceleration_is_delta_time_consistent(self):
        results = []
        for fps in (30, 60, 144):
            speed = 0.0
            for _ in range(fps):
                speed = approach_velocity(speed, 120.0, 1.0 / fps, .24)
            results.append(speed)
        self.assertLess(max(results) - min(results), .01)
        self.assertGreater(results[0], 117.0)

    def test_acceleration_deceleration_and_zero_dt(self):
        self.assertEqual(approach_velocity(7.0, 120.0, 0.0, .2), 7.0)
        speed = approach_velocity(0.0, 120.0, .1, .2)
        self.assertGreater(speed, 0.0)
        self.assertLess(speed, 120.0)
        slowed = approach_velocity(speed, 0.0, .1, .2)
        self.assertGreaterEqual(slowed, 0.0)
        self.assertLess(slowed, speed)

    def test_profiles_are_individual_and_bounded(self):
        signatures = {(profile_for(enemy_id).get("kind"),
                       profile_for(enemy_id).get("bob_amp", -1),
                       profile_for(enemy_id)["approach_tau"])
                      for enemy_id in self.boss_ids}
        self.assertGreaterEqual(len(signatures), 10)
        for enemy_id in self.boss_ids:
            profile = profile_for(enemy_id)
            self.assertGreater(profile["approach_tau"], 0)
            self.assertLessEqual(profile.get("bob_amp", 4.0), 20.0)
            self.assertTrue(math.isfinite(profile.get("bob_f", .5)))

    def test_normal_enemy_uses_move_then_idle_when_it_reaches_its_hold_point(self):
        combat = PvECombat(is_idle=True)
        combat.spawn_queue = 0
        enemy = Enemy("LANCER", 100, 100, 1, 120, 0, "lancer",
                      x=405.0, y=270.0, attack_cooldown=1000.0)
        enemy.base_y = enemy.y
        combat.enemies = [enemy]
        combat.update(1 / 60, center=(100.0, 100.0), cannon_positions=[])
        self.assertLess(enemy.x, 405.0)
        for _ in range(240):
            combat.update(1 / 60, center=(100.0, 100.0), cannon_positions=[])
        import normal_enemy_combat as normal
        reach, dy = normal._alignment("lancer", False, combat.ship_shape())
        self.assertAlmostEqual(enemy.x, 100 + reach + 20, places=3)
        self.assertAlmostEqual(enemy.y, 100 + dy, places=3)
        self.assertEqual(enemy.move_velocity, 0.0)
        self.assertEqual(enemy.anim_state, "idle")

    def test_boss_body_drift_is_archetype_specific_and_bounded(self):
        positions = {}
        for enemy_id in ("spire_walker", "corrupted_gryphon", "void_lurker"):
            combat = PvECombat(is_idle=False)
            combat.spawn_queue = 0
            boss = Enemy(enemy_id.upper(), 100, 100, 1, 20, 0, enemy_id,
                         x=900.0, y=270.0, is_boss=True)
            boss.base_y = 270.0
            boss.move_phase = 0.0
            combat.enemies = [boss]
            combat.update(1 / 60, center=(100.0, 270.0), cannon_positions=[])
            positions[enemy_id] = boss.y - boss.base_y
            self.assertLess(boss.x, 900.0)
            self.assertLessEqual(abs(positions[enemy_id]),
                                 MOVEMENT_PROFILES[enemy_id]["bob_amp"]
                                 + MOVEMENT_PROFILES[enemy_id]["sway_amp"] + .01)
        self.assertEqual(len(set(round(value, 3) for value in positions.values())), 3)

    def test_every_active_enemy_moves_toward_the_arena_and_stops_cleanly(self):
        combat = PvECombat(is_idle=True)
        combat.spawn_queue = 0
        for enemy_id in sorted(self.normal_ids | self.boss_ids):
            with self.subTest(enemy=enemy_id):
                boss = enemy_id in self.boss_ids
                enemy = Enemy(enemy_id.upper(), 100, 100, 1, 45, 0, enemy_id,
                              x=900.0, y=270.0, is_boss=boss)
                enemy.base_y = enemy.y
                enemy.visual_type = enemy_id
                enemy.attack_cooldown = 10_000.0
                if boss:
                    enemy.is_boss = True
                combat.enemies = [enemy]
                combat.combat_time = 0.0
                for _ in range(12):
                    combat.update(1 / 60, center=(100.0, 100.0),
                                  cannon_positions=[])
                self.assertLess(enemy.x, 900.0)
                self.assertGreater(enemy.move_velocity, 0.0)
                if not boss:
                    self.assertEqual(enemy.anim_state, "move")

                # At the hold point no lingering horizontal locomotion state
                # is carried into a new stationary frame.
                enemy.x = 400.0
                if not boss:
                    import normal_enemy_combat as normal
                    if normal.PROFILES[enemy_id].projectile:
                        enemy.base_y = enemy.y = 100.0
                    else:
                        reach, dy = normal._alignment(enemy_id, False, combat.ship_shape())
                        enemy.x, enemy.y = 100.0 + reach + 20., 100.0 + dy
                if boss:
                    from pve_system import BOSS_HOLD_X
                    enemy.x = BOSS_HOLD_X.get(enemy_id, 400.0)
                enemy.move_velocity = 0.0
                enemy.vx = enemy.vy = 0.0
                enemy.anim_attack_t = enemy.hurt_t = 0.0
                if boss:
                    enemy.boss_anim_attack_t = enemy.boss_anim_impact_t = 0.0
                    enemy.boss_attack_phase = "rest"
                combat.update(1 / 60, center=(100.0, 100.0),
                              cannon_positions=[])
                self.assertEqual(enemy.move_velocity, 0.0)
                if not boss:
                    self.assertEqual(enemy.anim_state, "idle")

    def test_normal_approach_distance_is_consistent_across_frame_rates(self):
        final_positions = []
        for fps in (30, 60, 144):
            combat = PvECombat(is_idle=True)
            combat.spawn_queue = 0
            enemy = Enemy("LANCER", 100, 100, 1, 100, 0, "lancer",
                          x=600.0, y=270.0, attack_cooldown=10_000.0)
            enemy.base_y = enemy.y
            combat.enemies = [enemy]
            for _ in range(fps):
                combat.update(1 / fps, center=(100.0, 100.0),
                              cannon_positions=[])
            final_positions.append(enemy.x)
        self.assertLess(max(final_positions) - min(final_positions), .25)


if __name__ == "__main__":
    unittest.main()
