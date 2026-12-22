import math
import os
import unittest
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pve_system as pve


class ProjectileCollisionIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.combat = pve.PvECombat(is_idle=False)
        self.combat.spawn_queue = 0
        self.combat.enemies.clear()
        self.combat.projectiles.clear()

    @staticmethod
    def enemy(x, y=270, hp=1000, *, boss=False, enemy_type="skitter"):
        target = pve.Enemy("target", hp, hp, 0, 0, 1, enemy_type,
                           x=float(x), y=float(y), attack_cooldown=10000)
        target.base_y = float(y)
        target.speed = 0.0
        target.is_boss = boss
        return target

    def step(self, dt, center=(100, 270), cannons=()):
        with mock.patch.object(pve.SFX, "play"):
            self.combat.update(dt, center=center,
                               cannon_positions=list(cannons))

    def test_unselected_front_enemy_takes_first_contact_when_rear_is_aimed(self):
        front = self.enemy(405)
        middle = self.enemy(425)
        rear = self.enemy(445)
        self.combat.enemies = [front, middle, rear]
        self.combat.set_manual_target(rear)
        damage = int(self.combat.cannon_damage)

        self.step(.6, cannons=[(100, 270)])

        self.assertEqual(front.hp, 1000 - damage)
        self.assertEqual(middle.hp, 1000)
        self.assertEqual(rear.hp, 1000)
        self.assertFalse(any(p.kind == "player" for p in self.combat.projectiles))

    def test_piercing_round_hits_overlapping_bodies_once_in_flight_order(self):
        targets = [self.enemy(405), self.enemy(425), self.enemy(445)]
        self.combat.enemies = targets
        self.combat.projectiles = [pve.Projectile(
            100, 270, 1, 0, 17, (0, 255, 255), 4, speed=600,
            kind="player", piercing=True)]

        self.step(.6)

        self.assertEqual([target.hp for target in targets], [983, 983, 983])
        self.assertEqual(self.combat.projectiles[0].hit_targets, targets)

    def test_already_fired_projectile_can_hit_body_outside_acquisition_range(self):
        target = self.enemy(460)
        self.combat.enemies = [target]
        self.combat.projectiles = [pve.Projectile(
            420, 270, 1, 0, 21, (0, 255, 255), 4, speed=1000,
            kind="player")]
        self.assertFalse(self.combat._in_player_range(target))

        self.step(.06)

        self.assertEqual(target.hp, 979)
        self.assertFalse(self.combat.projectiles)

    def test_projectile_starting_inside_hitbox_registers_contact_immediately(self):
        target = self.enemy(460)
        self.combat.enemies = [target]
        self.combat.projectiles = [pve.Projectile(
            430, 270, 1, 0, 15, (0, 255, 255), 4, speed=1000,
            kind="player")]

        self.step(.08)

        self.assertEqual(target.hp, 985)
        self.assertFalse(self.combat.projectiles)

    def test_destroyed_original_target_does_not_block_rounds_in_flight(self):
        front = self.enemy(300, hp=10)
        rear = self.enemy(440)
        self.combat.enemies = [front, rear]
        self.combat.projectiles = [
            pve.Projectile(250, 270, 1, 0, 10, (0, 255, 255), 4,
                           speed=600, kind="player"),
            pve.Projectile(100, 270, 1, 0, 27, (0, 255, 255), 4,
                           speed=600, kind="player")]

        self.step(.6)

        self.assertNotIn(front, self.combat.enemies)
        self.assertEqual(rear.hp, 973)

    def test_explosive_splash_uses_area_not_target_acquisition_range(self):
        primary = self.enemy(440, hp=1)
        secondary = self.enemy(500, hp=100)
        self.combat.enemies = [primary, secondary]
        self.combat.skill_mods["explosive"] = 1
        self.combat.projectiles = [pve.Projectile(
            100, 270, 1, 0, 20, (0, 255, 255), 4, speed=600,
            kind="player")]
        self.assertFalse(self.combat._in_player_range(secondary))

        self.step(.6)

        self.assertNotIn(primary, self.combat.enemies)
        self.assertLess(secondary.hp, 100)

    def test_collision_debug_is_opt_in_and_records_actual_hit_and_target(self):
        target = self.enemy(300)
        self.combat.enemies = [target]
        shot = pve.Projectile(100, 270, 1, 0, 11, (0, 255, 255), 4,
            speed=600, kind="player", target_owner_id=1234)
        self.combat.projectiles = [shot]
        self.step(.5)
        self.assertFalse(self.combat.collision_debug_events)

        self.combat.projectiles = [pve.Projectile(
            100, 270, 1, 0, 11, (0, 255, 255), 4,
            speed=600, kind="player", target_owner_id=1234)]
        self.combat.collision_debug_enabled = True
        self.step(.5)

        hit = next(event for event in self.combat.collision_debug_events
                   if event["event"] == "hit")
        self.assertEqual(hit["target_id"], id(target))
        self.assertEqual(hit["aimed_target_id"], 1234)
        self.assertEqual(hit["target"], "skitter")
        self.assertGreater(hit["x"], target.x - 40)
        self.assertLess(hit["x"], target.x)
        self.assertGreaterEqual(hit["damage"], 1)

    def test_enemy_crossing_projectile_path_between_endpoints_is_hit(self):
        target = self.enemy(450, 200)
        target.base_y = 270
        target.mv_phase = -math.asin(.7)
        self.combat.enemies = [target]
        # Over one second the authored sinusoidal body path moves from y=200
        # to y=340; its swept path crosses the projectile at (450, 270).
        projectile = pve.Projectile(
            400, 270, 1, 0, 19, (0, 255, 255), 4, speed=100,
            kind="player")
        self.combat.projectiles = [projectile]
        def cross(combat, enemy, *args, **kwargs):
            enemy.y = 340

        with mock.patch.object(pve.normal_enemies, "advance", side_effect=cross):
            self.step(1.0)

        self.assertGreater(target.y, 330)
        self.assertEqual(target.hp, 981)
        self.assertFalse(self.combat.projectiles)

    def test_moving_enemy_sweep_is_included_in_large_group_broad_phase(self):
        targets = [self.enemy(700 + index * 10, 100 + (index % 8) * 45)
                   for index in range(40)]
        crossing = self.enemy(450, 200)
        crossing.base_y = 270
        crossing.mv_phase = -math.asin(.7)
        targets.append(crossing)
        self.combat.enemies = targets
        self.combat.projectiles = [pve.Projectile(
            400, 270, 1, 0, 23, (0, 255, 255), 4, speed=100,
            kind="player")]
        def cross(combat, enemy, *args, **kwargs):
            if enemy is crossing:
                enemy.y = 340

        with mock.patch.object(pve.normal_enemies, "advance", side_effect=cross):
            self.step(1.0)

        self.assertEqual(crossing.hp, 977)
        self.assertFalse(self.combat.projectiles)

    def test_fast_swept_round_hits_at_multiple_frame_rates(self):
        for fps in (30, 60, 144):
            with self.subTest(fps=fps):
                self.setUp()
                target = self.enemy(440)
                self.combat.enemies = [target]
                shot = pve.Projectile(100, 270, 1, 0, 13,
                    (0, 255, 255), 2, speed=10000, kind="player")
                self.combat.projectiles = [shot]
                frame_count = round(.12 * fps)
                dt = .12 / frame_count
                for _ in range(frame_count):
                    self.step(dt)
                    if shot not in self.combat.projectiles:
                        break
                self.assertEqual(target.hp, 987)
                self.assertNotIn(shot, self.combat.projectiles)

    def test_fast_hostile_projectile_sweeps_through_player_hit_center(self):
        self.combat.projectiles = [pve.Projectile(
            0, 270, 1, 0, 41, (255, 80, 80), 4, speed=200,
            kind="enemy", projectile_type="laser")]
        start_hp = self.combat.player_hp

        self.step(1.0)

        self.assertEqual(self.combat.player_hp, start_hp - 41)
        self.assertEqual(len(self.combat.hit_events), 1)
        self.assertFalse(self.combat.projectiles)

    def test_body_behind_manually_targeted_boss_module_still_collides(self):
        boss = self.enemy(440, boss=True, enemy_type="interceptor")
        module = pve.BossModule("core", boss.enemy_type, 0, -50,
                                12, 100, 100, dr=0)
        boss.boss_modules.append(module)
        blocker = self.enemy(300)
        self.combat.enemies = [blocker, boss]
        shot = pve.Projectile(100, 270, 1, 0, 29,
            (0, 255, 255), 4, speed=600, kind="player",
            target_module_id="core", target_module_owner=id(boss))
        self.combat.projectiles = [shot]

        self.step(.5)

        self.assertEqual(blocker.hp, 971)
        self.assertEqual(module.hp, 100)
        self.assertEqual(boss.hp, 1000)
        self.assertFalse(self.combat.projectiles)

    def test_extra_mount_positions_do_not_fire(self):
        upper = self.enemy(440, 235)
        lower = self.enemy(440, 305)
        self.combat.enemies = [upper, lower]
        self.combat.cannon_count_level = 2
        self.combat.auto_fire_timer = 0
        damage = int(self.combat.cannon_damage)

        self.step(.01, cannons=[(100, 235), (100, 305)])
        self.step(.6)

        self.assertEqual(upper.hp, 1000 - damage)
        self.assertEqual(lower.hp, 1000)

    def test_campaign_sized_enemy_group_uses_live_damage_path(self):
        targets = [self.enemy(405 + (index % 12) * 3,
                              170 + (index % 7) * 25)
                   for index in range(84)]
        self.combat.enemies = targets
        shot = pve.Projectile(100, 270, 1, 0, 31,
            (0, 255, 255), 4, speed=600, kind="player", piercing=True)
        self.combat.projectiles = [shot]

        self.step(.6)

        self.assertGreater(len(shot.hit_targets), 0)
        self.assertEqual(len({id(enemy) for enemy in shot.hit_targets}),
                         len(shot.hit_targets))
        self.assertTrue(all(enemy.hp == 969 for enemy in shot.hit_targets))


if __name__ == "__main__":
    unittest.main()
