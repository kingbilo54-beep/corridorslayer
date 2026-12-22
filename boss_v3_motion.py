"""Visual clocks for V3 bosses. Only authored poses are displayed.

The simulation owns position and attack time. Ground cycles use distance;
wing and hover cycles use elapsed time. No frame interpolation is performed.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class MotionProfile:
    kind: str
    stride: float = 0.0
    frequency: float = 0.0
    speed_response: float = 0.0


PROFILES = {
    "astral_centaur": MotionProfile("ground", 112),
    "brute": MotionProfile("ground", 108),
    "colossal_armadillo": MotionProfile("ground", 130),
    "dreadmaw_behemoth": MotionProfile("ground", 140),
    "obsidian_mantis": MotionProfile("ground", 100),
    "shadow_weave": MotionProfile("ground", 110),
    "spire_walker": MotionProfile("ground", 78),
    "dragon": MotionProfile("wing", frequency=.68, speed_response=.30),
    "corrupted_gryphon": MotionProfile("wing", frequency=.78, speed_response=.35),
    "interceptor": MotionProfile("hover", frequency=.55, speed_response=.18),
    "primordial_serpent": MotionProfile("hover", frequency=.48, speed_response=.16),
    "void_lurker": MotionProfile("hover", frequency=.52, speed_response=.16),
}
START_SPEED = 7.0
STOP_SPEED = 3.0


def _velocity(enemy):
    return float(getattr(enemy, "vx", -float(getattr(enemy, "move_velocity", 0.0))))


def advance(enemy, dt, *, locked=False):
    profile = PROFILES.get(getattr(enemy, "enemy_type", ""))
    if profile is None:
        return
    dt = max(0., float(dt))
    phase = float(getattr(enemy, "boss_v3_motion_phase", 0.))
    speed = abs(_velocity(enemy))
    if locked or getattr(enemy, "boss_phase_state", "combat") != "combat":
        enemy.boss_v3_motion_active = False
        return
    if profile.kind == "ground":
        active = speed >= (STOP_SPEED if getattr(enemy, "boss_v3_motion_active", False)
                           else START_SPEED)
        if active:
            # A retreat must not run the authored forward sequence backwards.
            phase += speed * dt / profile.stride
    else:
        active = True
        frequency = profile.frequency + profile.speed_response * min(1., speed / 45.)
        phase += frequency * dt
    enemy.boss_v3_motion_phase = phase % 1.
    enemy.boss_v3_motion_active = active


def visible(enemy):
    profile = PROFILES.get(getattr(enemy, "enemy_type", ""))
    if profile is None:
        return False
    if profile.kind != "ground":
        return True
    if hasattr(enemy, "boss_v3_motion_active"):
        return bool(enemy.boss_v3_motion_active)
    return abs(_velocity(enemy)) >= START_SPEED


def phase(enemy):
    return float(getattr(enemy, "boss_v3_motion_phase", 0.)) % 1.


def sample_index(cycle_phase, count):
    return min(count - 1, int((cycle_phase % 1.) * count)) if count > 0 else 0
