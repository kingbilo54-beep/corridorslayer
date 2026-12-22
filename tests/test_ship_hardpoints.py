"""Coverage for shared shipyard/combat cannon hardpoints."""
import os
import math
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_test_data = tempfile.TemporaryDirectory(prefix="cs_ship_hardpoints_")
os.environ["CS_DATA_DIR"] = _test_data.name

import pygame
pygame.init()
pygame.display.set_mode((960, 540))

import main
import pve_system as pve
import ship_hardpoints
import ui_kit


class _Combat:
    def __init__(self, count=1):
        self.cannon_count = count
        self.enemies = []
        self.manual_target = None
        self.is_idle = False
        self.dodge_offset_y = 0.0
        self.muzzle_flashes = []

    @staticmethod
    def _in_player_range(_enemy):
        return True


class ShipHardpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ui_kit.set_screen(960, 540)
        cls.game = main.Game()

    def setUp(self):
        self.game._weapon_recoil.clear()
        self.game._weapon_animations.clear()
        self.game._weapon_animation_hulls.clear()
        self.game._weapon_next_barrel.clear()

    def test_all_twelve_hulls_have_distinct_valid_mount_layouts(self):
        signatures = set()
        for hull in range(1, 13):
            config = ship_hardpoints.hull_config(hull)
            self.assertEqual(len(config["mounts"]), 1)
            self.assertEqual(config["mounts"][0]["uv"], config["primary_uv"])
            self.assertTrue(all(0.0 <= u <= 1.0 and 0.0 <= v <= 1.0
                                for u, v in (m["uv"] for m in config["mounts"])))
            self.assertTrue(all(m["layer"] == "above_hull"
                                and "cannon" in m["allowed_weapon_types"]
                                for m in config["mounts"]))
            signatures.add((config["primary_uv"], config["rest_angle_deg"]))
        self.assertGreaterEqual(len(signatures), 10)
        self.assertEqual(ship_hardpoints.hull_config(10)["perspective"], "oblique")
        self.assertEqual(ship_hardpoints.hull_config(11)["perspective"], "top_down")
        self.assertEqual(ship_hardpoints.hull_config(12)["perspective"], "top_down")

    def test_only_primary_mount_is_active(self):
        for count in (0, 1, 4, 8):
            mounts = ship_hardpoints.active_mounts(6, count)
            self.assertEqual(len(mounts), 1)
        self.assertEqual(len(ship_hardpoints.active_mounts(11, 99)), 1)

    def test_all_authored_mount_points_land_on_visible_hull_pixels(self):
        for hull in range(1, 13):
            with self.subTest(hull=hull):
                image = main.load_werft_hull_image(
                    hull, self.game.fortress.image_folder)
                self.assertIsNotNone(image)
                for mount in ship_hardpoints.hull_config(hull)["mounts"]:
                    x = min(image.get_width() - 1,
                            int(mount["uv"][0] * image.get_width()))
                    y = min(image.get_height() - 1,
                            int(mount["uv"][1] * image.get_height()))
                    self.assertGreater(image.get_at((x, y)).a, 0,
                                       msg=f"{mount['id']} outside hull silhouette")

    def test_combat_uses_one_muzzle_on_each_hull(self):
        for hull in range(1, 13):
            with self.subTest(hull=hull):
                self.game.modules.cosmetic_hull = hull
                self.game.fortress.set_level(hull)
                self.game.modules.get("kanonen").level = 15
                combat = _Combat(8)
                poses = self.game._weapon_mount_poses(combat, (120.0, 270.0), 0.0)
                self.assertEqual(len(poses), 1)
                muzzle_points = [tuple(round(c, 4) for c in pose["muzzle_world"])
                                 for pose in poses]
                self.assertEqual(len(set(muzzle_points)), 1)
                config = ship_hardpoints.hull_config(hull)
                self.assertEqual(self.game._werft_cannon_uv(),
                                 main.modular_ships.hull_uv(hull, "main_cannon"))

    def test_dodge_offset_moves_visible_mount_and_projectile_origin_together(self):
        self.game.modules.cosmetic_hull = 4
        self.game.fortress.set_level(4)
        combat = _Combat(1)
        combat.dodge_offset_y = 32.0
        settled = self.game._weapon_mount_poses(
            combat, (200.0, 160.0), 0.0)[0]
        combat.dodge_offset_y = 0.0
        baseline = self.game._weapon_mount_poses(
            combat, (200.0, 160.0), 0.0)[0]
        self.assertAlmostEqual(settled["mount_world"][1]
                               - baseline["mount_world"][1], 32.0)
        self.assertAlmostEqual(settled["muzzle_world"][1]
                               - baseline["muzzle_world"][1], 32.0)

    def test_rendered_mount_tracks_current_dodge_after_pve_update(self):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.enemies = []
        self.game.idle_mode = False
        center = self.game.movement.get_position(self.game.fortress.x, self.game.fortress.y)
        combat.dodge_offset_y = 0
        self.game._weapon_runtime_mounts = self.game._weapon_mount_poses(combat, center, 0)
        combat.dodge_offset_y = 28
        expected = self.game._weapon_mount_poses(combat, center, 0)[0]["mount_world"]
        scale, ox, oy = main.combat_render_view(1, 0, 0)
        expected_screen = (ox + expected[0] * scale, oy + expected[1] * scale)
        with patch.object(main.modular_ships, "draw", return_value=True) as draw:
            self.game._draw_world(combat, 1, 0, 0)
        self.assertEqual(draw.call_args.kwargs["gun_pose"]["anchor"], expected_screen)

    def test_render_does_not_change_combat_stats_or_purchase_rules(self):
        combat = self.game.pve
        modules = self.game.modules
        def state():
            return (combat.cannon_damage, combat.attack_rate, combat.max_player_hp,
                    modules.ship_hull_level,
                    tuple((key, module.level) for key, module in modules.modules.items()),
                    repr(modules.upgrade_quote("module", "kanonen")),
                    modules.credits, modules.data_cores)
        before = state()
        self.game._draw_world(combat, 1, 0, 0)
        self.assertEqual(state(), before)

    def test_selected_boss_module_uses_the_same_aim_as_the_projectile(self):
        for hull in (1, 6, 12):
            with self.subTest(hull=hull):
                self.game.modules.cosmetic_hull = hull
                self.game.fortress.set_level(hull)
                combat = pve.PvECombat(False)
                combat.spawn_queue = 0
                combat.spawn_timer = 10000
                combat.enemy_attacks_enabled = False
                boss = pve.Enemy("Spire", 10000, 10000, 0, 0, 0,
                                 "spire_walker", x=620, y=270, is_boss=True)
                pve.configure_spire_generators(boss)
                combat.enemies = [boss]
                module = boss.boss_modules[0]
                self.assertTrue(combat.set_manual_module(boss, module))
                pose = self.game._weapon_mount_poses(combat, (120., 270.), 0.)[0]
                with patch.object(pve.SFX, "play"):
                    combat.update(.001, (120., 270.), [pose["muzzle_world"]])
                shot = next(p for p in combat.projectiles if p.kind == "player")
                self.assertEqual(shot.target_module_id, module.component_id)
                shot_angle = math.degrees(math.atan2(shot.vy, shot.vx))
                self.assertAlmostEqual(pose["rotation_deg"], shot_angle, delta=.15)
                original_module_hp = module.hp
                combat.main_fire_enabled = False
                with patch.object(pve.SFX, "play"):
                    for _ in range(120):
                        combat.update(1 / 60, (120., 270.), [pose["muzzle_world"]])
                        if module.hp < original_module_hp:
                            break
                self.assertLess(module.hp, original_module_hp)

    def test_rendered_sprite_muzzle_matches_the_projectile_origin_transform(self):
        screen = pygame.Surface((640, 360), pygame.SRCALPHA)
        for hull in (1, 7, 10, 11, 12):
            with self.subTest(hull=hull):
                self.game.modules.cosmetic_hull = hull
                self.game.fortress.set_level(hull)
                self.game.modules.get("kanonen").level = 12
                pose = self.game._weapon_mount_poses(_Combat(), (200., 160.), 0.)[0]
                self.assertTrue(pose["modular_cannon"])
                data = main.modular_ships.gun_meta(hull, 12)
                mx, my = data["muzzles_by_frame"][data["emit_frame"]][pose["barrel"]]
                ax, ay = data["mount_anchor_px"]
                direction = math.degrees(math.atan2(*reversed(data["direction_unit"])))
                theta = math.radians(round((pose["rotation_deg"] - direction) * 4) / 4)
                dx, dy = (mx - ax) * pose["art_scale"], (my - ay) * pose["art_scale"]
                expected = (pose["mount_world"][0] + dx * math.cos(theta) - dy * math.sin(theta),
                            pose["mount_world"][1] + dx * math.sin(theta) + dy * math.cos(theta))
                for actual, wanted in zip(pose["muzzle_world"], expected):
                    self.assertAlmostEqual(actual, wanted)
                screen.fill((0, 0, 0, 0))
                self.assertTrue(main.modular_ships.draw(screen, hull=hull, gun=12, engine=1,
                    center=(200, 160), width=self.game.fortress.target_width,
                    gun_pose={"anchor": pose["mount_world"], "aim": pose["rotation_deg"],
                              "frame": data["emit_frame"]}))
                self.assertGreater(screen.get_bounding_rect().width, 0)

    def test_new_muzzle_flash_starts_recoil_for_its_matching_mount(self):
        self.game.modules.cosmetic_hull = 12
        self.game.fortress.set_level(12)
        combat = _Combat(2)
        poses = self.game._weapon_mount_poses(combat, (120.0, 270.0), 0.0)
        before = tuple(combat.muzzle_flashes)
        fired = poses[0]
        combat.muzzle_flashes.append([*fired["muzzle_world"], 0.0, 0.08])
        self.game._apply_weapon_shot_feedback(combat, poses, before)
        self.assertGreater(self.game._weapon_recoil[fired["hardpoint"]["id"]], 0.0)
        mount = fired["hardpoint"]["id"]
        meta = main.modular_ships.gun_meta(fired["hull_level"], fired["weapon_level"])
        age = self.game._weapon_animations[mount][0]
        self.assertEqual(main.modular_ships.gun_frame(fired["hull_level"], fired["weapon_level"], age),
                         meta["emit_frame"])
        self.assertTrue(combat.muzzle_flashes[-1][7])
        self.game._advance_weapon_recoil(1.0)
        self.assertNotIn(mount, self.game._weapon_animations)
        self.assertNotIn(mount, self.game._weapon_animation_hulls)

    def test_modular_recoil_moves_barrel_without_moving_housing(self):
        self.game.modules.cosmetic_hull = 12
        self.game.fortress.set_level(12)
        combat = _Combat(1)
        baseline = self.game._weapon_mount_poses(combat, (200, 160), 0)[0]
        self.game._weapon_recoil[baseline["hardpoint"]["id"]] = .11
        pose = self.game._weapon_mount_poses(combat, (200, 160), 0)[0]
        self.assertTrue(pose["modular_cannon"])
        self.assertEqual(pose["mount_world"], baseline["mount_world"])
        self.assertEqual(pose["muzzle_world"], baseline["muzzle_world"])
        meta = main.modular_ships.gun_meta(pose["hull_level"], pose["weapon_level"])
        delta = lambda frame: main.modular_ships.gun_delta(
            pose["hull_level"], pose["weapon_level"], pose["art_scale"],
            pose["rotation_deg"], pose["barrel"], frame)
        self.assertNotEqual(delta(meta["emit_frame"]), delta(2))
        screen = pygame.Surface((640, 360), pygame.SRCALPHA)
        self.assertTrue(self.game._draw_player_cannon(
            screen, pose["weapon_level"], pose["weapon_view"], pose["hardpoint"],
            pose["mount_world"], pose["rotation_deg"], self.game.fortress.target_width))

    def test_recoil_timer_expires_without_advancing_during_pause(self):
        self.game._weapon_recoil = {"test_mount": 0.11}
        self.game._advance_weapon_recoil(0.04)
        self.assertAlmostEqual(self.game._weapon_recoil["test_mount"], 0.07)
        self.game._advance_weapon_recoil(0.08)
        self.assertNotIn("test_mount", self.game._weapon_recoil)


if __name__ == "__main__":
    unittest.main()
