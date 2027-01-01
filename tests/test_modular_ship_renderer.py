"""Regression coverage for the shared productive SHP-05 renderer."""
import math
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
from modular_ship_renderer import AssetError, ModularShipRenderer, SurfaceCache, motif


class ModularShipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        if not pygame.display.get_surface():
            pygame.display.set_mode((960, 540))
        cls.renderer = ModularShipRenderer()

    @classmethod
    def tearDownClass(cls):
        cls.renderer.clear()

    def test_interior_lights_follow_ranks_and_rotated_hull(self):
        from modular_ship_renderer import renderer
        from fortress_map import BY_ID
        import fortress_room_system as rooms

        surface = pygame.Surface((640, 480), pygame.SRCALPHA)
        center = (320, 240)
        for hull in range(8, 13):
            for key in (*rooms.ROOMS, "hangar_deck"):
                for angle in (0, 17):
                    surface.fill((0, 0, 0, 0))
                    renderer.draw_room_lights(surface, {key: 0}, hull, center, 420, angle)
                    self.assertFalse(surface.get_bounding_rect().width)
                    for rank in range(1, 6):
                        surface.fill((0, 0, 0, 0))
                        renderer.draw_room_lights(surface, {key: rank}, hull, center, 420, angle)
                        x, y = renderer.interior_anchor(hull, key, center, 420, angle)
                        pixels = [surface.get_at((px, py))[:3]
                                  for px in range(round(x)-20, round(x)+21)
                                  for py in range(round(y)-10, round(y)+11)]
                        self.assertEqual(pixels.count(BY_ID[key].accent), rank)

    def test_all_hulls_and_all_equipment_levels_have_assets(self):
        for hull in range(1, 13):
            meta = self.renderer.hull_meta(hull)
            bx, by, bw, bh = meta["hull_bounds_px"]
            for anchor in ("main_cannon", "engine_body"):
                x, y = meta["anchors_px"][anchor]
                self.assertTrue(bx <= x <= bx + bw and by <= y <= by + bh)
            for gun in range(1, 16):
                for engine in range(1, 16):
                    self.assertTrue(self.renderer.ready(hull, gun, engine),
                                    (hull, gun, engine))
                    self.assertTrue(self.renderer.ready(hull, gun, engine, mobile=True),
                                    (hull, gun, engine, "mobile"))

    def test_legacy_over_cap_uses_owned_level_without_mutating_it(self):
        levels = (1, 3, 4, 6, 7, 9, 10, 12, 13, 15)
        self.assertEqual([motif(v) for v in levels], [1, 1, 2, 2, 3, 3, 4, 4, 5, 5])
        self.assertLess(self.renderer.hull_meta(1)["limits"]["cannon"], 15)
        out = pygame.Surface((400, 300), pygame.SRCALPHA)
        self.assertTrue(self.renderer.draw(out, hull=1, gun=15, engine=15, center=(200, 150), width=160))
        self.assertTrue(out.get_bounding_rect().width)
        self.assertEqual(self.renderer.gun_meta(1, 15), self.renderer.gun_meta(1, 13))

    def test_actual_draw_every_hull_and_both_views(self):
        out = pygame.Surface((480, 320), pygame.SRCALPHA)
        for hull in range(1, 13):
            for level in (1, 8, 15):
                out.fill((0, 0, 0, 0))
                self.assertTrue(self.renderer.draw(out, hull=hull, gun=level, engine=level,
                    center=(240, 160), width=300, time_s=.25), (hull, level))
                self.assertGreater(out.get_bounding_rect().width, 100)
                self.assertEqual(self.renderer.gun_meta(hull, level)["frame_px"], [1024, 768])

    def test_animation_uses_simulation_time_at_all_frame_rates(self):
        r = self.renderer
        en = r.final_engine_meta(15)
        self.assertEqual((en["frames"], en["fps"]), (16, 24))
        for fps in (30, 60, 144):
            self.assertEqual(r.engine_frame(en, "movement", (fps / 2) / fps), 12)
            self.assertEqual(r.engine_frame(en, "dodge", 42, .3), 8)
        self.assertEqual(r.engine_frame(en, "dodge", 42, 2), 15)
        self.assertEqual(r.engine_frame(en, "normal", 16 / 24), 0)
        self.assertIsNotNone(r.gun_frame(1, 1, 0))
        self.assertIsNone(r.gun_frame(1, 1, 1))

    def test_prepare_warms_all_animation_frames_without_rescaling(self):
        r = self.renderer
        self.assertTrue(r.prepare(8, 8, 8, 160))
        out = pygame.Surface((400, 300), pygame.SRCALPHA)
        with patch("pygame.transform.smoothscale", side_effect=AssertionError("unexpected rescale")):
            for profile in ("normal", "movement", "dodge"):
                for frame in range(16):
                    gun_pose = {"frame": frame} if frame < 6 else None
                    self.assertTrue(r.draw(out, hull=8, gun=8, engine=8, center=(200, 150),
                        width=160, time_s=frame / 24, gun_pose=gun_pose, profile=profile,
                        profile_time_s=frame / 15 * .6))

    def test_anchor_rotation_and_scaling(self):
        r = self.renderer
        for hull in range(1, 13):
            x, y = r.hull_point(hull, "main_cannon", (100, 100), 160)
            rx, ry = r.hull_point(hull, "main_cannon", (100, 100), 160, 90)
            self.assertAlmostEqual(rx - 100, y - 100)
            self.assertAlmostEqual(ry - 100, -(x - 100))
            data = r.gun_meta(hull, 12)
            scale = r.gun_scale(hull, 12, 160)
            mx, my = data["muzzles_by_frame"][data["emit_frame"]][0]
            ax, ay = data["mount_anchor_px"]
            angle = r.gun_angle(hull, 12)
            dx, dy = r.gun_delta(hull, 12, scale, angle, frame=data["emit_frame"])
            self.assertAlmostEqual(dx, (mx - ax) * scale)
            self.assertAlmostEqual(dy, (my - ay) * scale)

    def test_layer_order_and_no_rescaling_on_repeated_frame(self):
        r = self.renderer
        out = pygame.Surface((400, 300), pygame.SRCALPHA)
        args = dict(hull=8, gun=7, engine=7, center=(200, 150), width=300, time_s=0)
        self.assertTrue(r.draw(out, **args))
        with patch("pygame.transform.smoothscale", side_effect=AssertionError("unexpected rescale")):
            self.assertTrue(r.draw(out, **args))
        # Observe the real compositor's blit order without replacing its artwork.
        order = []
        layers = tuple(pygame.Surface((2, 2), pygame.SRCALPHA) for _ in range(3))
        near = pygame.Surface((2, 2), pygame.SRCALPHA)
        sprites = [pygame.Surface((2, 2), pygame.SRCALPHA) for _ in range(3)]
        names = {id(v): n for v, n in zip((*layers, near, *sprites),
                 ("hull", "sockets", "front", "near", "engine", "flame", "gun"))}
        class Recorder:
            def blit(self, image, dest):
                order.append(names[id(image)])
        with patch.object(r, "_hull_layers", return_value=layers), \
             patch.object(r, "_engine_occlusion", return_value=near), \
             patch.object(r, "_sprite", side_effect=[(v, (0, 0)) for v in sprites]):
            self.assertTrue(r.draw(Recorder(), **args))
        self.assertEqual(order, ["flame", "hull", "sockets", "engine", "near", "gun", "front"])

    def test_lru_respects_byte_budget_and_releases(self):
        cache = SurfaceCache(32)
        make = lambda: pygame.Surface((2, 2), pygame.SRCALPHA)
        a = cache.get("a", make)
        cache.get("b", make)
        self.assertIs(cache.get("a", make), a)
        cache.get("c", make)
        self.assertNotIn("b", cache.entries)
        self.assertLessEqual(cache.bytes, cache.budget)
        cache.clear()
        self.assertEqual(cache.bytes, 0)

    def test_missing_and_corrupt_assets_fall_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = ModularShipRenderer(Path(tmp))
            self.assertFalse(r.draw(pygame.Surface((100, 100)), hull=1, gun=1,
                                    engine=1, center=(50, 50), width=80))
            bad = Path(tmp) / "bad.png"
            bad.write_bytes(b"not a PNG")
            with self.assertRaises(AssetError):
                r._image(bad)
            self.assertIn(bad, r.failed)

    def test_runtime_exports_match_sources_and_bad_gun_uses_original(self):
        r = self.renderer
        manifest = json.loads((r.runtime / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["files"]), 56)
        for name, entry in manifest["files"].items():
            source = r.root / entry["source"]
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                             entry["source_sha256"], name)
            with (r.runtime / name).open("rb") as f:
                header = f.read(24)
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(list(struct.unpack(">II", header[16:24])), entry["size_px"])
        with tempfile.TemporaryDirectory() as tmp:
            fallback = ModularShipRenderer()
            fallback.runtime = Path(tmp)
            bad = fallback.runtime / "weapons/motif_01/standard/cannon_idle.png"
            bad.parent.mkdir(parents=True)
            bad.write_bytes(b"invalid")
            self.assertGreater(fallback.gun_scale(1, 1, 160), 0)
            self.assertNotEqual(fallback._gun_path(1, 1), bad)
            fallback.clear()

    def test_mobile_effects_and_profiles_render(self):
        out = pygame.Surface((400, 300), pygame.SRCALPHA)
        for profile in ("normal", "movement", "dodge"):
            out.fill((0, 0, 0, 0))
            self.assertTrue(self.renderer.draw(out, hull=11, gun=10, engine=10,
                center=(200, 150), width=260, time_s=.5, profile=profile, mobile=True))
            self.assertGreater(out.get_bounding_rect().width, 50)

    def test_cache_is_bounded_after_hull_and_motif_switches(self):
        r = ModularShipRenderer(raw_budget=80 * 1024**2, render_budget=16 * 1024**2)
        out = pygame.Surface((400, 300), pygame.SRCALPHA)
        for hull in range(1, 13):
            self.assertTrue(r.draw(out, hull=hull, gun=hull, engine=hull,
                center=(200, 150), width=160, time_s=hull / 12))
        for cache in (r.raw, r.rendered):
            self.assertLessEqual(cache.bytes, cache.budget)
        r.clear()
        self.assertEqual(r.cache_info()["raw"]["bytes"], 0)
        self.assertEqual(r.cache_info()["rendered"]["bytes"], 0)

    def test_final_engine_assets_and_mobile_sheets(self):
        r = self.renderer
        for level in range(1, 16):
            meta = r.final_engine_meta(level)
            self.assertEqual(meta["family"], motif(level))
            self.assertEqual(len(meta["nozzles_px"]), (1, 2, 1, 4, 1)[motif(level)-1])
            for mobile in (False, True):
                factor = .5 if mobile else 1
                for profile in ("normal", "movement", "dodge"):
                    path = r._final_engine_path(level, profile, mobile)
                    with path.open("rb") as f:
                        header = f.read(24)
                    self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
                    w, h = struct.unpack(">II", header[16:24])
                    self.assertEqual((w, h), tuple(round(v * factor * 4) for v in meta["frame_px"]))

    def test_final_housing_uses_v2_mounts_and_rotates_nozzles(self):
        r = self.renderer
        center = (200, 150)
        for hull in range(1, 13):
            for level in (1, 5, 11, 15):
                m, scale, theta, mount, nozzles, direction = r.engine_geometry(hull, level, center, 160, 15)
                expected = r.hull_coordinate(hull, r.ship_revision()["mounts_px"][hull-1], center, 160, 15)
                self.assertLess(math.dist(mount, expected), 1e-8)
                self.assertAlmostEqual(direction, r.ship_revision()["axes_deg"][hull-1]-15)
                for point, nozzle in zip(m["nozzles_px"], nozzles):
                    self.assertAlmostEqual(math.dist(nozzle, mount), math.dist(point, m["front_px"])*scale)

    def test_final_cannon_scale_matches_approved_revision(self):
        r = self.renderer
        for hull in (1, 8, 11, 12):
            for level in range(1, 16):
                path = r._gun_path(hull, level)
                width = r._image_bounds(path).width / r._source_factor(path)
                actual = r.gun_scale(hull, level, 160) * width / 160
                expected = (r.ship_revision()["gun_ratios"][motif(level)-1]
                            * r.ship_revision()["gun_hull_factors"][hull-1]
                            * (1+.025*((level-1)%3)))
                self.assertAlmostEqual(actual, expected)

    def test_final_renderer_never_loads_legacy_engine_layers(self):
        r = self.renderer
        out = pygame.Surface((500, 350), pygame.SRCALPHA)
        with patch.object(r, "_engine_path", side_effect=AssertionError("legacy engine")):
            for profile in ("normal", "movement", "dodge"):
                self.assertTrue(r.draw(out, hull=12, gun=15, engine=15, center=(260, 175),
                                       width=160, angle=12, profile=profile, profile_time_s=.3))

    def test_combat_view_keeps_full_late_engine_on_screen(self):
        from main import combat_render_view, WORLD_W, WORLD_H, FORTRESS_POS
        for scale in (.35, 1., 1.4):
            s, ox, oy = combat_render_view(scale, 0, 0)
            self.assertAlmostEqual(ox + WORLD_W*s, WORLD_W*scale)
            self.assertAlmostEqual(oy + WORLD_H*s/2, WORLD_H*scale/2)
            out = pygame.Surface((round(WORLD_W*scale), round(WORLD_H*scale)), pygame.SRCALPHA)
            center = (ox + FORTRESS_POS[0]*s, oy + FORTRESS_POS[1]*s)
            self.assertTrue(self.renderer.draw(out, hull=12, gun=15, engine=15, center=center,
                width=160*s, profile="dodge", profile_time_s=.3))
            self.assertGreater(out.get_bounding_rect().left, 0)

    def test_ui_fits_complete_composition_and_uses_v2_mount(self):
        r = self.renderer
        area = pygame.Rect(30, 30, 420, 230)
        for hull in range(1, 13):
            for level in (1, 5, 11, 15):
                center, width = r.fit_composition(hull, level, level, area)
                out = pygame.Surface((500, 300), pygame.SRCALPHA)
                self.assertTrue(r.draw(out, hull=hull, gun=level, engine=level,
                                       center=center, width=width, time_s=.15))
                self.assertTrue(area.inflate(4, 4).contains(out.get_bounding_rect()),
                                (hull, level, out.get_bounding_rect()))
            bx, by, bw, bh = r.hull_meta(hull)["hull_bounds_px"]
            x, y = r.ship_revision()["mounts_px"][hull-1]
            self.assertEqual(r.hull_uv(hull, "engine_body"), ((x-bx)/bw, (y-by)/bh))


if __name__ == "__main__":
    unittest.main()
