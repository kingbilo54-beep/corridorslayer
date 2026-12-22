"""Range, target selection and rotated input in the real PvE update path."""
import math
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pve_system as pve
import ui_kit


def make_enemy(kind="carrier", x=449.0, boss=False):
    enemy = pve.Enemy("Test", 1e9, 1e9, 0, 0, 0, kind,
                      x=x, y=270.0, is_boss=boss)
    enemy.base_y = 270.0
    return enemy


def make_combat(*enemies):
    combat = pve.PvECombat(False)
    combat.spawn_queue = 0
    combat.spawn_timer = 10000
    combat.enemy_attacks_enabled = False
    combat.enemies = list(enemies)
    return combat


class TargetAcquisitionRangeTests(unittest.TestCase):
    def test_normal_and_boss_target_gates(self):
        combat = make_combat()
        normal = make_enemy(x=449.999)
        self.assertTrue(combat._in_player_range(normal))
        normal.x = 450.0
        self.assertFalse(combat._in_player_range(normal))
        for kind, hold in pve.BOSS_HOLD_X.items():
            with self.subTest(boss=kind):
                boss = make_enemy(kind, hold + .5, True)
                self.assertTrue(combat._in_player_range(boss))
                boss.x = hold + .501
                self.assertFalse(combat._in_player_range(boss))

    def test_projectile_speed_changes_flight_not_acquisition(self):
        for skill_level in (0, 1, 3):
            with self.subTest(skill_level=skill_level):
                enemy = make_enemy(x=449.0)
                combat = make_combat(enemy)
                combat.skill_mods = {"proj_speed_mult": 1 + .08 * skill_level}
                with patch.object(pve.SFX, "play"):
                    combat.update(.001, (120, 270), [(155, 270)])
                    shot = combat.projectiles[0]
                    self.assertAlmostEqual(shot.speed, 600 * (1 + .08 * skill_level))
                    combat.main_fire_enabled = False
                    for _ in range(120):
                        combat.update(1 / 60, (120, 270), [(155, 270)])
                        if enemy.hp < enemy.max_hp:
                            break
                    self.assertLess(enemy.hp, enemy.max_hp)
                enemy.x = 450.0
                self.assertFalse(combat._in_player_range(enemy))

    def test_all_bosses_can_be_hit_at_their_hold_position(self):
        for kind, hold in pve.BOSS_HOLD_X.items():
            with self.subTest(boss=kind):
                boss = make_enemy(kind, hold, True)
                combat = make_combat(boss)
                with patch.object(pve.SFX, "play"):
                    combat.update(1 / 60, (120, 270), [(155, 270)])
                    combat.main_fire_enabled = False
                    for _ in range(120):
                        combat.update(1 / 60, (120, 270), [(155, 270)])
                        if boss.hp < boss.max_hp:
                            break
                self.assertLess(boss.hp, boss.max_hp)

    def test_free_flight_ends_at_world_boundary_not_at_a_fixed_lifetime(self):
        for speed in (600., 648., 744.):
            for fps in (30, 60, 144):
                with self.subTest(speed=speed, fps=fps):
                    combat = make_combat()
                    combat.main_fire_enabled = False
                    shot = pve.Projectile(155., 270., 1., 0., 1., (0, 255, 255), 4,
                                          speed=speed)
                    combat.projectiles = [shot]
                    for _ in range(2 * fps):
                        combat.update(1 / fps, (120, 270), [])
                        if not combat.projectiles:
                            break
                    self.assertFalse(combat.projectiles)
                    self.assertGreater(shot.x, 650.)
                    self.assertLessEqual(shot.x, 650. + speed / fps + 1e-8)
                    self.assertAlmostEqual(shot.age, (shot.x - 155.) / speed, places=7)

    def test_manual_priority_and_piercing_salvo_keep_same_target(self):
        near, selected = make_enemy(x=390), make_enemy(x=440)
        combat = make_combat(near, selected)
        combat.skill_mods = {"pierce": 1, "cannon_multilauf": 2}
        self.assertTrue(combat.set_manual_target(selected))
        with patch.object(pve.SFX, "play"):
            combat.update(.001, (120, 270), [(155, 270)])
        shots = [p for p in combat.projectiles if p.kind == "player" and not p.is_drone]
        self.assertEqual(len(shots), 3)
        self.assertTrue(all(p.target_owner_id == id(selected) and p.piercing for p in shots))
        self.assertEqual(len({round(math.atan2(p.vy, p.vx), 5) for p in shots}), 3)

    def test_out_of_range_manual_target_falls_back_to_nearest_eligible(self):
        near, far = make_enemy(x=400), make_enemy(x=500)
        combat = make_combat(near, far)
        self.assertTrue(combat.set_manual_target(far))
        with patch.object(pve.SFX, "play"):
            combat.update(.001, (120, 270), [(155, 270)])
        self.assertEqual(combat.projectiles[0].target_owner_id, id(near))


class RotatedTargetInputTests(unittest.TestCase):
    def tearDown(self):
        pygame.display.set_mode((960, 540))
        ui_kit.begin_frame()

    def test_visible_pixel_maps_back_to_target_in_both_portrait_rotations(self):
        pygame.display.init()
        for size in ((540, 960), (720, 1280)):
            for rotation in (90, -90):
                with self.subTest(size=size, rotation=rotation):
                    display = pygame.display.set_mode(size)
                    with patch.object(ui_kit, "_ROTATE", rotation):
                        surface = ui_kit.begin_frame()
                        surface.fill((0, 0, 0))
                        point = (100, 200)
                        surface.set_at(point, (255, 0, 0))
                        ui_kit.end_frame()
                        if rotation == 90:
                            physical = (point[1], surface.get_width() - 1 - point[0])
                        else:
                            physical = (surface.get_height() - 1 - point[1], point[0])
                        self.assertEqual(display.get_at(physical)[:3], (255, 0, 0))
                        self.assertEqual(ui_kit.map_pos(physical), point)

    def test_landscape_input_remains_in_world_coordinates(self):
        pygame.display.init()
        for size in ((960, 540), (1280, 720)):
            pygame.display.set_mode(size)
            ui_kit.begin_frame()
            self.assertEqual(ui_kit.map_pos((100, 200)), (100, 200))


if __name__ == "__main__":
    unittest.main()
