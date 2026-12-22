"""Artwork and combat integration checks for player cannons."""
import math
import os
import struct
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import player_weapon_art as art
import pve_system as pve


class PlayerWeaponArtTests(unittest.TestCase):
    def test_all_catalog_assets_match_their_grids(self):
        for level in range(1, 13):
            for view in ("standard", "spaet"):
                with self.subTest(level=level, view=view):
                    data = art.view_data(level, view)
                    self.assertTrue(data["clips"])
                    for name, spec in data["assets"].items():
                        path = art.ROOT / f"kanone_{level:02d}" / view / name
                        with path.open("rb") as stream:
                            header = stream.read(24)
                        self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
                        dimensions = struct.unpack(">II", header[16:24])
                        fw, fh = spec["frame_px"]
                        self.assertEqual(dimensions, (fw * spec["columns"], fh * spec["rows"]))
                        self.assertLessEqual(spec["frames"], spec["columns"] * spec["rows"])
                    for clip in data["clips"]:
                        self.assertLess(clip["emit_local_frame"], clip["frame_count"])
                        self.assertEqual(len(clip["active_muzzle_px_by_frame"]), clip["frame_count"])

    def test_views_and_muzzle_rotation_for_every_cannon(self):
        self.assertEqual([art.view_for(h) for h in range(1, 13)], ["standard"] * 10 + ["spaet"] * 2)
        for level in range(1, 13):
            for view in ("standard", "spaet"):
                data = art.view_data(level, view)
                for barrel, clip in enumerate(data["clips"]):
                    dx, dy = art.muzzle_delta(level, view, .2, data["angle_screen_cw_deg"], barrel)
                    mx, my = clip["active_muzzle_px_by_frame"][clip["emit_local_frame"]]
                    ax, ay = data["mount_anchor_px"]
                    self.assertAlmostEqual(dx, (mx - ax) * .2)
                    self.assertAlmostEqual(dy, (my - ay) * .2)
                    rx, ry = art.muzzle_delta(level, view, .2, data["angle_screen_cw_deg"] + 90, barrel)
                    self.assertAlmostEqual(rx, -dy)
                    self.assertAlmostEqual(ry, dx)

    def test_scale_uses_each_hull_and_weapon_catalog_entry(self):
        for level in range(1, 13):
            for hull in range(1, 13):
                entry = art.catalog(level)["hulls"][f"ship_lvl_{hull}.png"]
                self.assertEqual(entry["view"], art.view_for(hull))
                self.assertAlmostEqual(art.hull_scale(level, hull, 160, 800),
                                       entry["scale"] / 5)

    def test_regular_combat_stamps_shots_and_records_collision_effect(self):
        combat = pve.PvECombat(False)
        combat.spawn_queue = 0
        combat.enemy_attacks_enabled = False
        combat.dmg_level = 8
        combat.weapon_art_view = "spaet"
        combat.weapon_art_scale = .12
        combat.enemies = [pve.Enemy("target", 1e15, 1e15, 0, 0, 0, "husk", x=400, y=270)]
        with patch.object(pve.SFX, "play"):
            combat.update(.01, (100, 270), [(120, 270)])
            shot = next(p for p in combat.projectiles if p.kind == "player")
            self.assertEqual((shot.weapon_level, shot.weapon_view, shot.weapon_art_scale), (8, "spaet", .12))
            for _ in range(60):
                combat.update(.01, (100, 270), [(120, 270)])
                if combat.player_weapon_impacts:
                    break
        self.assertTrue(combat.player_weapon_impacts)
        self.assertEqual(combat.player_weapon_impacts[0][3:6], [8, "spaet", .12])

    def test_firing_clip_ends_and_animation_frames_are_not_repeated(self):
        data = art.view_data(12, "spaet")
        for barrel, clip in enumerate(data["clips"]):
            fps = data["assets"]["cannon_fire_sheet.png"]["fps"]
            self.assertEqual(art.fire_frame(12, "spaet", barrel, 0), (clip["first_frame"], 0))
            self.assertIsNone(art.fire_frame(12, "spaet", barrel, clip["frame_count"] / fps))


if __name__ == "__main__":
    unittest.main()
