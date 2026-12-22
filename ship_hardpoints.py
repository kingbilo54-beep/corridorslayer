"""Per-hull weapon mounting data shared by the shipyard and combat renderer.

Coordinates are UV values in the transparent, alpha-cropped hull image. The
first mount is the primary position. Hulls 1-10 use the oblique artwork family, while 11-12
use the distinct top-down artwork and therefore have their own point layouts.
"""
from __future__ import annotations

from math import cos, radians, sin

_HULL_SPECS = {
    1: ((0.60, 0.46), 24.0, (
        (0.60, 0.46), (0.22, 0.20), (0.22, 0.62), (0.85, 0.74),
        (0.49, 0.74), (0.49, 0.20), (0.34, 0.41), (0.67, 0.65))),
    2: ((0.59, 0.44), 23.0, (
        (0.59, 0.44), (0.22, 0.20), (0.22, 0.65), (0.85, 0.74),
        (0.52, 0.74), (0.49, 0.20), (0.34, 0.44), (0.76, 0.56))),
    3: ((0.63, 0.45), 19.0, (
        (0.63, 0.45), (0.22, 0.20), (0.22, 0.65), (0.85, 0.74),
        (0.52, 0.74), (0.52, 0.20), (0.37, 0.44), (0.79, 0.56))),
    4: ((0.62, 0.43), 20.0, (
        (0.62, 0.43), (0.22, 0.20), (0.22, 0.62), (0.85, 0.74),
        (0.52, 0.74), (0.49, 0.20), (0.34, 0.41), (0.79, 0.53))),
    5: ((0.62, 0.43), 20.0, (
        (0.62, 0.43), (0.22, 0.68), (0.22, 0.20), (0.85, 0.74),
        (0.55, 0.74), (0.34, 0.44), (0.49, 0.20), (0.82, 0.53))),
    6: ((0.60, 0.42), 21.0, (
        (0.60, 0.42), (0.22, 0.71), (0.22, 0.20), (0.85, 0.74),
        (0.52, 0.74), (0.34, 0.47), (0.49, 0.20), (0.82, 0.50))),
    7: ((0.62, 0.43), 31.0, (
        (0.62, 0.43), (0.22, 0.20), (0.25, 0.65), (0.85, 0.74),
        (0.55, 0.74), (0.37, 0.41), (0.46, 0.20), (0.82, 0.53))),
    8: ((0.63, 0.44), 30.0, (
        (0.63, 0.44), (0.22, 0.20), (0.25, 0.71), (0.85, 0.74),
        (0.55, 0.74), (0.34, 0.44), (0.49, 0.23), (0.82, 0.53))),
    9: ((0.61, 0.42), 32.0, (
        (0.61, 0.42), (0.22, 0.68), (0.22, 0.20), (0.85, 0.74),
        (0.52, 0.74), (0.34, 0.44), (0.46, 0.23), (0.85, 0.50))),
    10: ((0.58, 0.43), 35.0, (
        (0.58, 0.43), (0.22, 0.68), (0.28, 0.20), (0.85, 0.74),
        (0.52, 0.74), (0.40, 0.47), (0.79, 0.26), (0.22, 0.38))),
    11: ((0.66, 0.49), 8.0, (
        (0.66, 0.49), (0.22, 0.20), (0.22, 0.74), (0.85, 0.74),
        (0.58, 0.20), (0.34, 0.47), (0.52, 0.74), (0.76, 0.29))),
    12: ((0.67, 0.48), 10.0, (
        (0.67, 0.48), (0.22, 0.20), (0.28, 0.62), (0.85, 0.74),
        (0.52, 0.20), (0.55, 0.74), (0.40, 0.41), (0.22, 0.44))),
}

# These attributes describe the shared existing cannon art. Its transparent
# crop points toward +X; the pivot sits on the lower mounting collar and the
# muzzle is at the luminous barrel tip. No original image is modified.
WEAPON_ANCHOR_UV = (0.50, 0.79)
WEAPON_MUZZLE_UV = (0.94, 0.37)


def hull_config(hull_level: int) -> dict:
    """Return a fresh config for hull 1..12 (clamped to available hulls)."""
    level = max(1, min(12, int(hull_level)))
    center, rest_angle, positions = _HULL_SPECS[level]
    mounts = []
    for index, uv in enumerate(positions[:1]):
        mounts.append({
            "id": f"h{level}_cannon_{index + 1}",
            "uv": uv,
            "rotation_deg": rest_angle,
            "scale": 0.13 if index == 0 else 0.07,
            "weapon_anchor_uv": WEAPON_ANCHOR_UV,
            "muzzle_uv": WEAPON_MUZZLE_UV,
            "recoil_px": 2.5 if index == 0 else 1.8,
            "layer": "above_hull",
            "allowed_weapon_types": ("cannon",),
        })
    return {"hull_level": level,
            "perspective": "top_down" if level >= 11 else "oblique",
            "primary_uv": center,
            "rest_angle_deg": rest_angle,
            "mounts": tuple(mounts)}


def active_mounts(hull_level: int, weapon_count: int,
                  weapon_type: str = "cannon") -> tuple[dict, ...]:
    """Return the single installed main cannon mount."""
    config = hull_config(hull_level)
    return tuple(mount for mount in config["mounts"][:1]
                 if weapon_type in mount["allowed_weapon_types"])


def hull_local_offset(uv, hull_size):
    """UV point to an unrotated pixel offset from the hull center."""
    return ((float(uv[0]) - 0.5) * float(hull_size[0]),
            (float(uv[1]) - 0.5) * float(hull_size[1]))


def rotate_hull_offset(offset, angle_deg):
    """Apply Pygame's positive image rotation to a hull-local screen point."""
    x, y = offset
    a = radians(float(angle_deg))
    return cos(a) * x + sin(a) * y, -sin(a) * x + cos(a) * y


def rotate_weapon_offset(offset, aim_angle_deg):
    """Rotate a weapon-local +X-forward point toward a screen-space target."""
    x, y = offset
    a = radians(float(aim_angle_deg))
    return cos(a) * x - sin(a) * y, sin(a) * x + cos(a) * y


def muzzle_offset(weapon_size, anchor_uv, muzzle_uv):
    """Return muzzle displacement from the weapon's mount pivot in pixels."""
    return ((float(muzzle_uv[0]) - float(anchor_uv[0])) * weapon_size[0],
            (float(muzzle_uv[1]) - float(anchor_uv[1])) * weapon_size[1])
