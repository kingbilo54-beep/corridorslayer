import unittest

import combat_hit_geometry as geo
import pve_system as pve


class HitGeometryTests(unittest.TestCase):
    def setUp(self):
        self.combat = pve.PvECombat(False)
        self.combat.spawn_queue = 0
        self.combat.enemies.clear()
        self.combat.projectiles.clear()

    def test_silhouette_gap_and_rounded_corner(self):
        shape = ((-10, -10, -3, 10), (3, -10, 10, 10))
        self.assertIsNone(geo.sweep_shape((0, -20), (0, 20), shape, 2))
        self.assertIsNotNone(geo.sweep_shape((0, -20), (0, 20), shape, 3))
        self.assertIsNone(geo.sweep_shape((11.8, 11.8), (12, 12), shape, 2))

    def test_visible_laser_tip_and_relative_motion(self):
        shape = ((-5, -5, 5, 5),)
        self.assertIsNone(geo.moving_shape_time((0, 0), (1, 0), (30, 0), (30, 0), shape, 1))
        self.assertEqual(geo.moving_capsule_time((0, 0), (1, 0), (30, 0), (30, 0),
                                               shape, (1, 0), 0, 30, 1), 0)
        self.assertIsNotNone(geo.moving_capsule_time((0, 0), (10, 0), (5, -20), (5, 20),
                                                    shape, (1, 0), 0, 4, 1))

    def test_ship_rotation_and_area_use_hull(self):
        self.combat.ship_collision_angle = 90
        self.assertTrue(self.combat.ship_hits_area((100, 270), (100, 340), 1))
        self.assertFalse(self.combat.ship_hits_area((100, 270), (180, 270), 1))

    def test_rocket_does_not_hit_outside_hull_on_flight(self):
        self.combat.projectiles = [pve.Projectile(220, 335, -1, 0, 30, (255, 0, 0), 5,
                                                  speed=100, kind="enemy",
                                                  projectile_type="rocket", impact_radius=28)]
        hp = self.combat.player_hp
        self.combat.update(.8, (100, 270), [])
        self.assertEqual(self.combat.player_hp, hp)

    def test_normal_attacks_use_authored_frames_and_one_release(self):
        import normal_enemy_combat as normal
        for kind, spec in normal.PROFILES.items():
            with self.subTest(kind=kind):
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                enemy = pve.Enemy("test", 100, 100, 10, 600, 0, kind,
                                  x=400, y=270, attack_cooldown=0)
                enemy.base_y = 270
                combat.enemies = [enemy]
                events = []
                original = combat._normal_attack_event
                def record(e, attack):
                    events.append(attack)
                    original(e, attack)
                combat._normal_attack_event = record
                for _ in range(120):
                    combat.update(1 / 60, (100, 270), [])
                    if enemy.normal_action and enemy.normal_action.stage == "attack":
                        enemy.attack_cooldown = 10000
                self.assertEqual(events, [spec.attack])

    def test_normal_hitboxes_follow_authored_attack_frames(self):
        import normal_enemy_shapes as shapes
        import normal_enemy_combat as normal
        for kind in normal.PROFILES:
            with self.subTest(kind=kind):
                enemy = pve.Enemy("test", 100, 100, 10, 0, 0, kind,
                                  x=400, y=270)
                enemy.anim_state = "attack"
                enemy.anim_elapsed = normal.PROFILES[kind].duration * 7 / 16
                self.assertEqual(pve.enemy_body_shape(enemy, 100),
                                 shapes.shape(kind, "attack", 7))

    def test_transform_rejects_damage_and_attack_release(self):
        enemy = pve.Enemy("test", 100, 100, 10, 0, 0, "dreadmaw_behemoth",
                          x=400, y=270, is_boss=True)
        self.combat.enemies = [enemy]
        self.combat._apply_enemy_damage(enemy, 200)
        self.assertEqual(enemy.boss_phase_state, "transforming")
        self.assertEqual(self.combat._apply_enemy_damage(enemy, 200), 0)
        self.combat._update_boss_attack(enemy, 100, 270, 10)
        self.combat._fire_boss_attack(enemy, {}, 100, 270)
        self.assertFalse(self.combat.projectiles)

    def test_beam_only_hits_visible_path_and_only_once_per_activation(self):
        enemy = pve.Enemy("test", 1000, 1000, 10, 0, 0, "spire_walker",
                          x=620, y=270, is_boss=True)
        pve.configure_spire_generators(enemy)
        self.combat._begin_spire_weapon(enemy, 100, 270)
        self.assertEqual(self.combat._resolve_spire_beam(enemy, 100, 270), 0)
        enemy.active_attack.advance(pve.SPIRE_WALKER_COMBAT["charge_seconds"])
        self.combat._update_spire_walker(enemy, 100, 420, .01)
        hp = self.combat.player_hp
        self.combat._update_spire_walker(enemy, 100, 270, .01)
        self.assertLess(self.combat.player_hp, hp)
        self.assertEqual(self.combat._resolve_spire_beam(enemy, 100, 270), 0)
        self.assertEqual(self.combat.player_hp, hp - int(enemy.spire_attack_damage *
                         (1 - self.combat.mod("dr_pct", 0))))

    def test_all_active_types_and_hulls_have_shapes(self):
        for key in set(pve.ENEMY_DATA) | set(pve.BOSS_HIT_R) | {f"ship_{i}" for i in range(1, 13)}:
            self.assertTrue(geo.SHAPES.get(key), key)


if __name__ == "__main__":
    unittest.main()
