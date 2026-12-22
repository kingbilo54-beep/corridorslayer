"""Regression coverage for SHP-06 visual assets and live PvE events."""
import math
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import modular_weapon_fx as fx
import pve_system as pve
from ship_hardpoints import rotate_weapon_offset


class ModularWeaponEffectsTests(unittest.TestCase):
    def test_all_levels_have_valid_transparent_frames(self):
        for level in range(1, 16):
            self.assertTrue(fx.ready(level))
        for level in (1, 4, 7, 10, 13):
            for kind in ("projectile", "muzzle", "impact"):
                asset = fx._asset(level, kind)
                sheet = fx._sheet(fx._key(level), kind)
                self.assertIsNotNone(sheet)
                self.assertTrue(sheet.get_flags() & pygame.SRCALPHA)
                fw, fh = asset["frame_px"]
                ax, ay = asset["anchor_px"]
                self.assertTrue(0 <= ax <= fw and 0 <= ay <= fh)
                for frame in range(asset.get("frames", 1)):
                    col, row = frame % asset.get("columns", 1), frame // asset.get("columns", 1)
                    self.assertTrue(sheet.get_rect().contains(pygame.Rect(col*fw, row*fh, fw, fh)))
                target = pygame.Surface((180, 120), pygame.SRCALPHA)
                self.assertTrue(fx.draw(target, level, kind, 0, (70, 60), .2, 35))
                self.assertGreater(target.get_bounding_rect().width, 0)

    def test_rotated_anchor_and_timed_frames(self):
        key, kind, width, angle = fx._key(13), "muzzle", 100, 30
        image, pivot = fx._transformed(key, kind, 0, width, angle)
        asset = fx._asset(13, kind)
        fw, fh = asset["frame_px"]
        height = round(width * fh / fw)
        ax, ay = asset["anchor_px"]
        dx, dy = rotate_weapon_offset(((ax/fw-.5)*width, (ay/fh-.5)*height), angle)
        self.assertAlmostEqual(pivot[0], image.get_width()/2 + dx)
        self.assertAlmostEqual(pivot[1], image.get_height()/2 + dy)
        self.assertEqual(fx._frame(1, "muzzle", 1/32 + .00001), 1)
        self.assertIsNone(fx._frame(1, "muzzle", 6/32))
        self.assertAlmostEqual(fx.impact_duration(15), 8/28)
        self.assertIsNone(fx._frame(15, "impact", 8/28))

    def test_prepare_loads_the_equipped_family(self):
        self.assertTrue(fx.prepare(13))
        self.assertEqual(fx.flash_duration(13), 6/32)

    def test_flash_and_impact_use_their_own_elapsed_time(self):
        flash = [0, 0, math.pi/4, 4/32, 13, "late", .1, True]
        impact = [0, 0, 20, 13, "late", .1, .12, True]
        with patch.object(fx, "draw", return_value=True) as draw:
            fx.draw_flash(None, flash, (3, 4), 2)
            args = draw.call_args.args
            self.assertEqual(args[2], "muzzle")
            self.assertAlmostEqual(args[3], 2/32)
            self.assertAlmostEqual(args[6], 45)
            fx.draw_impact(None, impact, (3, 4), 2)
            self.assertEqual(draw.call_args.args[2:4], ("impact", .12))

    def test_live_projectile_marks_impact_without_changing_damage(self):
        def run(modular):
            combat = pve.PvECombat(False)
            combat.spawn_queue = 0
            combat.spawn_timer = 10000
            combat.enemy_attacks_enabled = False
            combat.dmg_level = 13
            combat.weapon_art_scale = .1
            combat.weapon_modular_fx = modular
            enemy = pve.Enemy("target", 1e9, 1e9, 0, 0, 0, "husk", x=400, y=270)
            combat.enemies = [enemy]
            with patch.object(pve.SFX, "play"):
                combat.update(.01, (100, 270), [(120, 270)])
                shot = next(p for p in combat.projectiles if p.kind == "player")
                self.assertEqual(shot.weapon_modular_fx, modular)
                combat.main_fire_enabled = False
                for _ in range(100):
                    combat.update(.01, (100, 270), [(120, 270)])
                    if combat.player_weapon_impacts:
                        break
            self.assertTrue(combat.player_weapon_impacts)
            impact = combat.player_weapon_impacts[0]
            self.assertEqual(len(impact) == 8 and impact[7], modular)
            return enemy.hp
        self.assertEqual(run(False), run(True))

    def test_combat_renderer_uses_modular_effects_only_once(self):
        import combat_fx
        combat = pve.PvECombat(False)
        combat.projectiles = [pve.Projectile(50, 50, 100, 0, 1, (255, 255, 255), 2,
            weapon_level=13, weapon_art_scale=.1, weapon_modular_fx=True)]
        combat.muzzle_flashes = [[20, 50, 0., .1, 13, "late", .1, True]]
        combat.player_weapon_impacts = [[80, 50, 0., 13, "late", .1, 0., True]]
        surface = pygame.Surface((120, 100), pygame.SRCALPHA)
        with patch.object(fx, "draw_projectile", return_value=True) as projectile, \
             patch.object(fx, "draw_flash", return_value=True) as flash, \
             patch.object(fx, "draw_impact", return_value=True) as impact, \
             patch.object(combat_fx.player_weapon_art, "draw_projectile") as old_projectile, \
             patch.object(combat_fx.player_weapon_art, "draw_flash") as old_flash, \
             patch.object(combat_fx.player_weapon_art, "draw_impact") as old_impact:
            combat_fx.CombatFX().draw(surface, combat, lambda x, y: (x, y), 1., 0.)
        for call in (projectile, flash, impact):
            call.assert_called_once()
        for call in (old_projectile, old_flash, old_impact):
            call.assert_not_called()

    def test_effect_caches_are_bounded(self):
        for level in (1, 4, 7, 10, 13):
            target = pygame.Surface((220, 150), pygame.SRCALPHA)
            for angle in range(0, 360, 15):
                fx.draw(target, level, "impact", .05, (100, 75), .35, angle)
        for cache in fx.cache_info().values():
            self.assertLessEqual(cache["bytes"], cache["budget"])


if __name__ == "__main__":
    unittest.main()
