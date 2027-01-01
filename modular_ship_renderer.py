"""Shared, bounded renderer for the modular SHP-02/03/04 ship art."""
from collections import OrderedDict
from functools import lru_cache
import json
import logging
import math
from pathlib import Path
from save_store import is_android

import pygame
import mobile_assets
from ship_hardpoints import rotate_hull_offset, rotate_weapon_offset

ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger(__name__)
PROFILES = {
    "normal": (0.86, 0.70),
    "movement": (1.0, 1.0),
    "dodge": (1.16, 1.15),
}
EXHAUST_LENGTH = {"normal": 1.0, "movement": 1.10, "dodge": 1.16}


class AssetError(Exception):
    pass


class SurfaceCache:
    """An LRU bounded by actual surface storage, including cached tuples."""
    def __init__(self, budget):
        self.budget = budget
        self.entries = OrderedDict()
        self.bytes = self.hits = self.misses = self.evictions = 0

    @staticmethod
    def size(value):
        if isinstance(value, pygame.Surface):
            return value.get_pitch() * value.get_height()
        if isinstance(value, (tuple, list)):
            return sum(SurfaceCache.size(v) for v in value)
        return 0

    def get(self, key, create):
        if key in self.entries:
            self.hits += 1
            self.entries.move_to_end(key)
            return self.entries[key][0]
        self.misses += 1
        value = create()
        size = self.size(value)
        if size <= self.budget and size:
            while self.entries and self.bytes + size > self.budget:
                _, (_, old_size) = self.entries.popitem(last=False)
                self.bytes -= old_size
                self.evictions += 1
            self.entries[key] = (value, size)
            self.bytes += size
        return value

    def clear(self):
        self.entries.clear()
        self.bytes = 0

    def info(self):
        return dict(bytes=self.bytes, budget=self.budget, entries=len(self.entries),
                    hits=self.hits, misses=self.misses, evictions=self.evictions)


def motif(level):
    return (max(1, min(15, int(level))) - 1) // 3 + 1


def mobile_default():
    return is_android()


class ModularShipRenderer:
    def __init__(self, root=ROOT, raw_budget=80 * 1024**2, render_budget=96 * 1024**2):
        self.root = Path(root)
        self.hulls = self.root / "ship_assets/modular_v1"
        self.weapons = self.root / "ship_assets/modular_weapons_v1"
        self.engines = self.root / "ship_assets/modular_engines_v1"
        self.final_engines = self.root / "ship_assets/modular_engines_v2"
        self.runtime = self.root / "ship_assets/runtime_v1"
        self.raw = SurfaceCache(raw_budget)
        self.rendered = SurfaceCache(render_budget)
        self.failed = set()
        self.reported = set()
        self.mobile = mobile_default()

    def clear(self):
        self.raw.clear()
        self.rendered.clear()
        self.failed.clear()
        self.reported.clear()
        self.ready.cache_clear()
        self._image_bounds.cache_clear()
        self._gun_path.cache_clear()

    def cache_info(self):
        return {"raw": self.raw.info(), "rendered": self.rendered.info()}

    @lru_cache(maxsize=12)
    def hull_meta(self, hull):
        h = max(1, min(12, int(hull)))
        return self._json(self.hulls / f"hull_{h:02d}/metadata.json")

    @lru_cache(maxsize=1)
    def weapon_meta(self):
        return self._json(self.weapons / "metadata.json")["weapons"]

    @lru_cache(maxsize=5)
    def engine_meta(self, n):
        return self._json(self.engines / f"engines/motif_{n:02d}/metadata.json")

    @lru_cache(maxsize=15)
    def final_engine_meta(self, level):
        level = max(1, min(15, int(level)))
        return self._json(self.final_engines / f"A{level:02d}/metadata.json")

    @lru_cache(maxsize=1)
    def ship_revision(self):
        return self._json(self.final_engines / "manifest.json")

    @staticmethod
    def _json(path):
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, KeyError) as exc:
            raise AssetError(f"{path}: {exc}") from exc

    def _image(self, path):
        path = Path(path)
        if path in self.failed:
            raise AssetError(f"Unavailable image: {path}")
        def load():
            try:
                image = mobile_assets.load_image(path)
                if pygame.display.get_surface() is not None:
                    image = image.convert_alpha()
                return image
            except (OSError, pygame.error) as exc:
                self.failed.add(path)
                self.ready.cache_clear()
                self._gun_path.cache_clear()
                LOG.warning("Modular ship asset unavailable: %s (%s)", path, exc)
                raise AssetError(str(path)) from exc
        return self.raw.get(str(path), load)

    def _view(self, hull):
        return "late" if int(hull) >= 11 else "standard"

    @lru_cache(maxsize=512)
    def placement(self, hull, module, level):
        """Return the owned level and the construction limit without changing either."""
        limit = self.hull_meta(hull)["limits"][module]
        level = max(1, int(level))
        return level, limit, level > limit

    def gun_meta(self, hull, level):
        owned, _, _ = self.placement(hull, "cannon", level)
        return self.weapon_meta()[f"motif_{motif(owned):02d}"][self._view(hull)]

    @lru_cache(maxsize=96)
    def _gun_path(self, hull, level, firing=False, full=False):
        name = "cannon_fire_sheet.png" if firing else "cannon_idle.png"
        relative = f"weapons/motif_{motif(level):02d}/{self._view(hull)}/{name}"
        small = self.runtime / relative
        if not full and small.is_file() and small not in self.failed:
            return small
        return self.weapons / relative

    def _source_factor(self, path):
        return 0.5 if self.runtime in Path(path).parents else 1.0

    def _engine_path(self, level, name, mobile):
        folder = self.engines / f"engines/motif_{motif(level):02d}"
        return folder / ("mobile" if mobile else "") / (name + ".png")

    def _final_engine_path(self, level, name, mobile):
        folder = self.final_engines / f"A{max(1, min(15, int(level))):02d}"
        return folder / ("mobile" if mobile else "") / (name + ".png")

    @lru_cache(maxsize=2048)
    def ready(self, hull, gun, engine, mobile=None):
        """Check required paths and metadata before using the modular coordinate system."""
        mobile = self.mobile if mobile is None else mobile
        try:
            h = max(1, min(12, int(hull)))
            if ("combination", int(hull), int(gun), int(engine), mobile) in self.failed:
                return False
            self.hull_meta(h); self.gun_meta(h, gun); self.final_engine_meta(engine)
            self.ship_revision()
            hf = self.hulls / f"hull_{h:02d}/layers"
            gm = self.weapons / f"mounts/hull_{h:02d}/weapon_front_lip.png"
            paths = [hf / (n + ".png") for n in ("hull", "sockets", "foreground_armor")]
            paths += [gm, self._gun_path(h, gun),
                      self._gun_path(h, gun, True)]
            paths += [self._final_engine_path(engine, n, mobile)
                      for n in ("body", "normal", "movement", "dodge")]
            for path in paths:
                if path in self.failed:
                    return False
                if not path.is_file():
                    if path not in self.reported:
                        self.reported.add(path)
                        LOG.warning("Missing modular ship asset, using legacy fallback: %s", path)
                    return False
            return True
        except (AssetError, KeyError, TypeError, ValueError) as exc:
            message = str(exc)
            if message not in self.reported:
                self.reported.add(message)
                LOG.warning("Invalid modular ship metadata, using legacy fallback: %s", exc)
            return False

    def hull_dimensions(self, hull, width):
        _, _, bw, bh = self.hull_meta(hull)["hull_bounds_px"]
        return float(width), float(width) * bh / bw

    def hull_uv(self, hull, key):
        m = self.hull_meta(hull)
        x, y = (self.ship_revision()["mounts_px"][max(1, min(12, int(hull)))-1]
                if key == "engine_body" else m["anchors_px"][key])
        bx, by, bw, bh = m["hull_bounds_px"]
        return (x - bx) / bw, (y - by) / bh

    def hull_point(self, hull, key, center, width, angle=0):
        m = self.hull_meta(hull)
        bx, by, bw, bh = m["hull_bounds_px"]
        x, y = m["anchors_px"][key]
        scale = float(width) / bw
        dx, dy = rotate_hull_offset(((x - bx - bw / 2) * scale,
                                     (y - by - bh / 2) * scale), angle)
        return center[0] + dx, center[1] + dy

    def gun_angle(self, hull, level):
        x, y = self.gun_meta(hull, level)["direction_unit"]
        return math.degrees(math.atan2(y, x))

    def gun_scale(self, hull, level, width):
        path = self._gun_path(hull, level)
        try:
            bounds = self._image_bounds(path)
        except AssetError:
            path = self._gun_path(hull, level)
            bounds = self._image_bounds(path)
        if not bounds.width:
            raise AssetError("Empty cannon image")
        revision = self.ship_revision()
        ratio = revision["gun_ratios"][motif(level) - 1]
        hull_factor = revision["gun_hull_factors"][max(1, min(12, int(hull))) - 1]
        accent_scale = 1 + .025 * ((max(1, int(level)) - 1) % 3)
        return float(width) * ratio * hull_factor * accent_scale * self._source_factor(path) / bounds.width

    def hull_coordinate(self, hull, point, center, width, angle=0):
        bx, by, bw, bh = self.hull_meta(hull)["hull_bounds_px"]
        scale = float(width) / bw
        dx, dy = rotate_hull_offset(((point[0] - bx - bw / 2) * scale,
                                     (point[1] - by - bh / 2) * scale), angle)
        return center[0] + dx, center[1] + dy

    def interior_anchor(self, hull, room_id, center, width, angle=0):
        """Project the reserved interior exterior point with the hull transform."""
        from fortress_map import exterior_anchor
        return self.hull_coordinate(hull, exterior_anchor(hull, room_id, self),
                                    center, width, angle)

    def engine_geometry(self, hull, engine, center, width, angle=0):
        """Return the same V2 mount transform used for the body and every nozzle."""
        h = max(1, min(12, int(hull))) - 1
        revision, meta = self.ship_revision(), self.final_engine_meta(engine)
        scale = (float(width) * revision["ratios"][meta["family"] - 1]
                 * revision["hull_factors"][h] * (1 + .03 * ((int(engine) - 1) % 3))
                 * revision["housing_scale"] / meta["reference_width_px"])
        theta = revision["axes_deg"][h] - meta["source_angle_deg"] - float(angle)
        mount = self.hull_coordinate(hull, revision["mounts_px"][h], center, width, angle)
        front = meta["front_px"]
        nozzles = []
        for point in meta["nozzles_px"]:
            dx, dy = rotate_weapon_offset(((point[0] - front[0]) * scale,
                                           (point[1] - front[1]) * scale), theta)
            nozzles.append((mount[0] + dx, mount[1] + dy))
        return meta, scale, theta, mount, nozzles, revision["axes_deg"][h] - float(angle)

    @staticmethod
    def engine_frame(meta, profile, time_s, profile_time_s=None):
        if profile == "dodge":
            age = float(time_s) % meta["dodge_seconds"] if profile_time_s is None else float(profile_time_s)
            return min(meta["frames"]-1, int(max(0., age) / meta["dodge_seconds"] * meta["frames"]))
        return int(max(0., float(time_s)) * meta["fps"]) % meta["frames"]

    @lru_cache(maxsize=512)
    def composition_bounds(self, hull, gun, engine, profile="normal"):
        """Bounds relative to the hull center, in units of hull width.

        UI panels fit the entire painted composition, including the animated
        exhaust, using the same anchors and scale as draw().
        """
        meta, scale, theta, mount, nozzles, axis = self.engine_geometry(hull, engine, (0, 0), 1.)
        _, hull_h = self.hull_dimensions(hull, 1.)
        points = [(-.5, -hull_h/2), (.5, hull_h/2)]
        def transformed(point, origin, factor, rotation, anchor):
            dx, dy = rotate_weapon_offset(((point[0]-origin[0])*factor,
                                           (point[1]-origin[1])*factor), rotation)
            return anchor[0]+dx, anchor[1]+dy
        points.extend(transformed(p, meta["front_px"], scale, theta, mount)
                      for p in meta["body_outline_px"])
        fx_scale = scale * meta["plasma_length_px"] / 292 * EXHAUST_LENGTH.get(profile, 1.)
        for nozzle in nozzles:
            points.extend(transformed(p, meta["anchor_px"], fx_scale, axis, nozzle)
                          for p in meta["plasma_outline_px"])
        path = self._gun_path(hull, gun)
        bounds = self._image_bounds(path)
        factor = self._source_factor(path)
        gm = self.gun_meta(hull, gun)
        gun_scale = self.gun_scale(hull, gun, 1.)
        gun_mount = self.hull_point(hull, "main_cannon", (0, 0), 1.)
        for x in (bounds.left/factor, bounds.right/factor):
            for y in (bounds.top/factor, bounds.bottom/factor):
                points.append(transformed((x, y), gm["mount_anchor_px"], gun_scale, 0, gun_mount))
        # A small margin covers antialiasing and the firing recoil.
        return (min(p[0] for p in points)-.01, min(p[1] for p in points)-.01,
                max(p[0] for p in points)+.01, max(p[1] for p in points)+.01)

    def fit_composition(self, hull, gun, engine, rect, profile="normal", max_width=None):
        left, top, right, bottom = self.composition_bounds(hull, gun, engine, profile)
        width = min(rect.width/(right-left), rect.height/(bottom-top))
        if max_width is not None:
            width = min(width, max_width)
        center = (rect.centerx - (left+right)*width/2,
                  rect.centery - (top+bottom)*width/2)
        return center, max(2, width)

    @lru_cache(maxsize=32)
    def _image_bounds(self, path):
        return self._image(path).get_bounding_rect(min_alpha=32)

    def gun_delta(self, hull, level, scale, aim, barrel=0, frame=None):
        m = self.gun_meta(hull, level)
        points = m["muzzles_idle_px"] if frame is None else m["muzzles_by_frame"][max(0, min(5, int(frame)))]
        point = points[int(barrel) % len(points)]
        ax, ay = m["mount_anchor_px"]
        theta = round((float(aim) - self.gun_angle(hull, level)) * 4) / 4
        return rotate_weapon_offset(((point[0] - ax) * scale, (point[1] - ay) * scale), theta)

    def gun_frame(self, hull, level, age):
        m = self.gun_meta(hull, level)
        frame = int(max(0.0, float(age)) * m["fps"])
        return frame if frame < m["fire_frame_count"] else None

    @staticmethod
    def _accent(image, level):
        value = (0, 3, 6)[(max(1, int(level)) - 1) % 3]
        if not value:
            return image
        out = image.copy()
        out.fill((value, value, value, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return out

    def _hull_layers(self, hull, width, angle, mobile):
        h = max(1, min(12, int(hull)))
        width = max(2, round(width))
        angle = round(float(angle) * 2) / 2
        key = ("hull", h, width, angle, bool(mobile))
        def create():
            meta = self.hull_meta(h)
            bx, by, bw, bh = meta["hull_bounds_px"]
            scale = width / bw
            size = (width, max(2, round(bh * scale)))
            crop = pygame.Rect(bx, by, bw, bh)
            folder = self.hulls / f"hull_{h:02d}/layers"
            layers = []
            for name in ("hull", "sockets", "foreground_armor"):
                small = self.runtime / f"hulls/hull_{h:02d}/{name}.png"
                image = None
                if width <= 960 and small.is_file() and small not in self.failed:
                    try:
                        image = self._image(small)
                        if image.get_size() != (round(bw / 2), round(bh / 2)):
                            image = None
                    except AssetError:
                        pass
                if image is None:
                    image = self._image(folder / (name + ".png"))
                    if not image.get_rect().contains(crop):
                        raise AssetError(f"Invalid hull crop: {h}/{name}")
                    image = image.subsurface(crop)
                layers.append(mobile_assets.resize(image, size))
            front = layers[2].copy()
            for folder, name in (
                (self.weapons / f"mounts/hull_{h:02d}", "weapon_front_lip.png"),
            ):
                # All lips are authored in the full 2048x1536 hull coordinates.
                # Use production masks here; only the engine body/effects use mobile exports.
                info = self._json(folder / "metadata.json")
                lip = self._image(folder / name)
                ox, oy = info["origin_px"]
                target_size = (max(1, round(lip.get_width() * scale)),
                               max(1, round(lip.get_height() * scale)))
                front.blit(mobile_assets.resize(lip, target_size),
                           (round((ox - bx) * scale), round((oy - by) * scale)))
            layers[2] = front
            if angle:
                layers = [pygame.transform.rotate(im, angle) for im in layers]
            return tuple(layers)
        return self.rendered.get(key, create)

    def _engine_occlusion(self, hull, width, angle, mobile):
        """Reapply the near-side hull armor over the installed V2 engine.

        The mask follows the approved V2 mounting seam in hull coordinates.
        It is rotated with the hull, so the body and its cover stay aligned.
        """
        h = max(1, min(12, int(hull)))
        width = max(2, round(width))
        angle = round(float(angle) * 2) / 2
        key = ("engine_occlusion", h, width, angle, bool(mobile))
        def create():
            base, _, _ = self._hull_layers(h, width, 0, mobile)
            bx, by, bw, bh = self.hull_meta(h)["hull_bounds_px"]
            mx, my = self.ship_revision()["mounts_px"][h-1]
            scale = width / bw
            mx, my = (mx-bx)*scale, (my-by)*scale
            w, hh = base.get_size()
            unit = width / 720
            edge = mx - 18*unit
            mask = pygame.Surface(base.get_size(), pygame.SRCALPHA)
            white = (255, 255, 255, 255)
            pygame.draw.polygon(mask, white, [(edge-.22*my, 0), (w, 0), (w, hh),
                                              (edge+.22*(hh-my), hh)])
            pygame.draw.polygon(mask, white, [(0, my-.42*mx+34*unit),
                                              (w, my+.42*(w-mx)+34*unit), (w, hh), (0, hh)])
            overlay = base.copy()
            overlay.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            return pygame.transform.rotate(overlay, angle) if angle else overlay
        return self.rendered.get(key, create)

    def hull_thumbnail(self, hull, width):
        base, sockets, front = self._hull_layers(hull, width, 0, False)
        result = base.copy()
        result.blit(sockets, (0, 0)); result.blit(front, (0, 0))
        return result

    def prepare(self, hull, gun, engine, width):
        """Warm only the equipped ship before entering a combat round."""
        target = pygame.Surface((1, 1), pygame.SRCALPHA)
        if not self.ready(hull, gun, engine):
            return False
        count = self.gun_meta(hull, gun)["fire_frame_count"]
        meta = self.final_engine_meta(engine)
        for profile in PROFILES:
            for frame in range(meta["frames"]):
                if not self.draw(target, hull=hull, gun=gun, engine=engine, center=(0, 0),
                                 width=width, time_s=frame / meta["fps"], profile=profile,
                                 profile_time_s=frame / (meta["frames"]-1) * meta["dodge_seconds"],
                                 gun_pose={"frame": frame} if frame < count else None):
                    return False
        return True

    def _sprite(self, path, frame_rect, anchor, scale, clockwise, accent=0, opacity=1.0):
        theta = round(float(clockwise) * 4) / 4
        size = (max(1, round(frame_rect.width * scale)), max(1, round(frame_rect.height * scale)))
        key = ("sprite", str(path), tuple(frame_rect), tuple(anchor), size, theta, accent,
               round(float(opacity), 3))
        def create():
            sheet = self._image(path)
            if not sheet.get_rect().contains(frame_rect):
                raise AssetError(f"Invalid sheet cell: {path}")
            image = mobile_assets.resize(sheet.subsurface(frame_rect), size)
            if accent:
                image = self._accent(image, accent)
            if opacity < 1:
                image = image.copy()
                image.set_alpha(max(0, round(255 * opacity)))
            elif opacity > 1:
                image = image.copy()
                boost = min(255, round(255 * (opacity - 1)))
                image.fill((boost, boost, boost, 0), special_flags=pygame.BLEND_RGBA_ADD)
            ax, ay = anchor
            offset = ((ax / frame_rect.width - .5) * size[0],
                      (ay / frame_rect.height - .5) * size[1])
            offset = rotate_hull_offset(offset, -theta)
            if theta:
                image = pygame.transform.rotate(image, -theta)
            pivot = (image.get_width() / 2 + offset[0], image.get_height() / 2 + offset[1])
            return image, pivot
        return self.rendered.get(key, create)

    @staticmethod
    def _blit(surface, sprite, anchor):
        image, pivot = sprite
        surface.blit(image, (round(anchor[0] - pivot[0]), round(anchor[1] - pivot[1])))

    def draw_room_lights(self, surface, levels, hull, center, width, angle):
        """Show installed room ranks at their reserved exterior anchors."""
        from fortress_map import BY_ID
        from math import cos, radians, sin
        theta = radians(angle)
        step = max(2, round(width / 75))
        for key, rank in levels.items():
            if rank <= 0 or key not in BY_ID:
                continue
            x, y = self.interior_anchor(hull, key, center, width, angle)
            color = BY_ID[key].accent
            for index in range(min(5, rank)):
                offset = (index - (rank - 1) / 2) * step
                point = (round(x + offset * cos(theta)), round(y - offset * sin(theta)))
                pygame.draw.circle(surface, (18, 24, 37), point, max(1, step // 2))
                surface.set_at(point, color)

    def draw(self, surface, *, hull, gun, engine, center, width, angle=0, time_s=0,
             profile="normal", gun_pose=None, mobile=None, profile_time_s=None, room_levels=None):
        """Draw every layer in the same hull coordinate system. Return False for fallback."""
        if mobile is None:
            mobile = self.mobile or float(width) <= 800
        hull, gun, engine = int(hull), int(gun), int(engine)
        if not self.ready(hull, gun, engine, mobile):
            return False
        try:
            gun, _, _ = self.placement(hull, "cannon", gun)
            engine, _, _ = self.placement(hull, "engine", engine)
            base, sockets, front = self._hull_layers(hull, width, angle, mobile)
            en, body_scale, theta, engine_mount, nozzles, exhaust_angle = self.engine_geometry(
                hull, engine, center, width, angle)
            factor = .5 if mobile else 1.0
            body_path = self._final_engine_path(engine, "body", mobile)
            body = self._image(body_path)
            eng = self._sprite(body_path, body.get_rect(),
                               tuple(v * factor for v in en["front_px"]),
                               body_scale / factor, theta)
            profile = profile if profile in EXHAUST_LENGTH else "normal"
            frame = self.engine_frame(en, profile, time_s, profile_time_s)
            fw, fh = (round(v * factor) for v in en["frame_px"])
            ea = tuple(v * factor for v in en["anchor_px"])
            fx_scale = body_scale * en["plasma_length_px"] / 292 * EXHAUST_LENGTH[profile] / factor
            exhaust = []
            for index, nozzle in enumerate(nozzles):
                f = (frame + index * 3) % en["frames"] if profile != "dodge" else frame
                cell = pygame.Rect((f % en["columns"]) * fw, (f // en["columns"]) * fh, fw, fh)
                sprite = self._sprite(self._final_engine_path(engine, profile, mobile), cell, ea,
                                      fx_scale, exhaust_angle)
                exhaust.append((sprite, nozzle))
            near = self._engine_occlusion(hull, width, angle, mobile)
            gm = self.gun_meta(hull, gun)
            pose = gun_pose or {}
            gun_anchor = pose.get("anchor") or self.hull_point(hull, "main_cannon", center, width, angle)
            aim = pose.get("aim", self.gun_angle(hull, gun) - angle)
            gs = self.gun_scale(hull, gun, width)
            gf = pose.get("frame")
            gw, gh = gm["frame_px"]
            gp = self._gun_path(hull, gun, gf is not None, full=float(width) > 800)
            def gun_sprite_for(path):
                factor = self._source_factor(path)
                w, h = round(gw * factor), round(gh * factor)
                cell = pygame.Rect(0, 0, w, h)
                if gf is not None:
                    cell.topleft = ((int(gf) % gm["columns"]) * w, (int(gf) // gm["columns"]) * h)
                return self._sprite(path, cell, tuple(v * factor for v in gm["mount_anchor_px"]),
                                    gs / factor, float(aim) - self.gun_angle(hull, gun), accent=gun)
            try:
                gun_sprite = gun_sprite_for(gp)
            except AssetError:
                if self._source_factor(gp) == 1:
                    raise
                gun_sprite = gun_sprite_for(self._gun_path(hull, gun, gf is not None, full=True))
            for sprite, nozzle in exhaust:
                self._blit(surface, sprite, nozzle)
            rect = base.get_rect(center=(round(center[0]), round(center[1])))
            surface.blit(base, rect); surface.blit(sockets, rect)
            self._blit(surface, eng, engine_mount)
            surface.blit(near, rect)
            self._blit(surface, gun_sprite, gun_anchor)
            surface.blit(front, rect)
            if room_levels:
                self.draw_room_lights(surface, room_levels, hull, center, width, angle)
            return True
        except (AssetError, KeyError, IndexError, ValueError, pygame.error) as exc:
            LOG.warning("Modular ship fallback R%s K%s A%s: %s", hull, gun, engine, exc)
            self.ready.cache_clear()
            self.failed.add(("combination", hull, gun, engine, mobile))
            return False


renderer = ModularShipRenderer()
