"""Validate the approved V2 mount geometry and all runtime combinations."""
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
from modular_ship_renderer import renderer as r


def main():
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    out = ROOT / "artifacts/SHP04_05_FINAL"
    out.mkdir(parents=True, exist_ok=True)
    target = pygame.Surface((500, 360), pygame.SRCALPHA)
    errors = []
    counts = dict(combinations=0, rendered=0, engine_geometry=0, muzzle_geometry=0,
                  legal=0, legacy=0)
    max_error = 0.
    revision = r.ship_revision()
    for hull in range(1, 13):
        hm = r.hull_meta(hull)
        bx, by, bw, bh = hm["hull_bounds_px"]
        for engine in range(1, 16):
            source = json.loads((ROOT / f"artifacts/SHP04_05_REVISION_V2/layers/A{engine:02d}/metadata.json").read_text(encoding="utf-8"))
            for width, angle in ((160, 0), (420, 15), (960, -15)):
                center = (250., 180.)
                meta, scale, theta, mount, nozzles, _ = r.engine_geometry(hull, engine, center, width, angle)
                p = revision["mounts_px"][hull-1]
                a = math.radians(angle)
                x, y = (p[0]-bx-bw/2)*width/bw, (p[1]-by-bh/2)*width/bw
                expected_mount = (center[0]+math.cos(a)*x+math.sin(a)*y,
                                  center[1]-math.sin(a)*x+math.cos(a)*y)
                a = math.radians(theta)
                front = source["front_px"]
                for actual, point in zip(nozzles, source["nozzles_px"]):
                    x, y = (point[0]-front[0])*scale, (point[1]-front[1])*scale
                    expected = (expected_mount[0]+math.cos(a)*x-math.sin(a)*y,
                                expected_mount[1]+math.sin(a)*x+math.cos(a)*y)
                    error = math.dist(actual, expected)
                    max_error = max(max_error, error)
                    if error > 1e-6:
                        errors.append(f"Nozzle R{hull}/A{engine}: {error}")
                    counts["engine_geometry"] += 1
                if math.dist(mount, expected_mount) > 1e-6:
                    errors.append(f"Mount R{hull}/A{engine}")
            for gun in range(1, 16):
                counts["combinations"] += 1
                legal = gun <= hm["limits"]["cannon"] and engine <= hm["limits"]["engine"]
                counts["legal" if legal else "legacy"] += 1
                if not all(r.ready(hull, gun, engine, mobile) for mobile in (False, True)):
                    errors.append(f"Assets R{hull}/K{gun}/A{engine}")
                    continue
                target.fill((0, 0, 0, 0))
                if not r.draw(target, hull=hull, gun=gun, engine=engine,
                              center=(250, 180), width=160, time_s=.25, mobile=True):
                    errors.append(f"Draw R{hull}/K{gun}/A{engine}")
                elif not target.get_bounding_rect().width:
                    errors.append(f"Empty R{hull}/K{gun}/A{engine}")
                else:
                    counts["rendered"] += 1
        for gun in range(1, 16):
            gm = r.gun_meta(hull, gun)
            scale = r.gun_scale(hull, gun, 160)
            angle = r.gun_angle(hull, gun)
            for barrel, muzzle in enumerate(gm["muzzles_by_frame"][gm["emit_frame"]]):
                delta = r.gun_delta(hull, gun, scale, angle, barrel, gm["emit_frame"])
                expected = tuple((muzzle[i]-gm["mount_anchor_px"][i])*scale for i in range(2))
                if math.dist(delta, expected) > 1e-6:
                    errors.append(f"Muzzle R{hull}/K{gun}/{barrel}")
                counts["muzzle_geometry"] += 1
    result = dict(counts=counts, max_anchor_error_px=max_error, errors=errors,
                  scope="All combinations drawn at 160 px; V2 geometry checked at three widths and angles.")
    (out / "placement_validation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    r.clear()
    pygame.quit()
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
