"""Transient Obsidian Mantis state and encounter-specific tuning."""
from dataclasses import dataclass


@dataclass(frozen=True)
class MantisConfig:
    counter_prepare: float = 1.0
    counter_hold: float = 2.0
    counter_recovery: float = 2.0
    counter_cooldown: float = 12.0
    attacks_before_counter: int = 2
    dash_distance: float = 150.0
    retreat_speed: float = 115.0
    phase2_cadence_multiplier: float = 0.70
    impact_seconds: float = 0.30


CONFIG = MantisConfig()


def blade_shape(key, right=False, hit_frame=None):
    """Approximate the visible forward blade arcs in sprite-centered world pixels."""
    zones = {
        "blade_slash_1": ((-91, -28, -45, 0), (-77, -4, -41, 22)),
        "blade_slash_2": ((-87, -4, -42, 23), (-73, 19, -36, 44)),
        "piercing_attack": ((-105, -13, -43, 3),),
        "cross_slash": ((-94, -34, -42, -5), (-91, -3, -39, 28)),
        "mantis_counter": ((-94, -27, -43, 1), (-80, -1, -39, 26)),
    }
    if key in ("mantis_combo", "mantis_p2_slash"):
        high = hit_frame in (6, 8, 21, 22)
        zones[key] = (((-93, -32, -43, -4), (-78, -8, -39, 17)) if high else
                      ((-94, 0, -42, 25), (-76, 22, -38, 46)))
    if key == "blade_slash_2" and hit_frame == 5:
        zones[key] = ((-89, -35, -42, -7), (-74, -10, -38, 15))
    if key == "mantis_p2_slash" and hit_frame == 20:
        zones[key] = zones["cross_slash"]
    shape = zones.get(key, ((-85, -20, -40, 20),))
    return tuple((-r, t, -l, b) for l, t, r, b in shape) if right else shape


def swing_fx(key, frame, default):
    if key == "mantis_p2_slash" and frame != 20:
        return "mantis_blade"
    return default


@dataclass
class MantisState:
    stage: str = ""
    elapsed: float = 0.0
    cooldown: float = 0.0
    attacks: int = 0
    home: tuple[float, float] | None = None
    follow_up: bool = False

    def reset(self):
        self.stage = ""
        self.elapsed = self.cooldown = 0.0
        self.attacks = 0
        self.home = None
        self.follow_up = False

    def begin_guard(self):
        self.stage = "prepare"
        self.elapsed = 0.0
        self.cooldown = CONFIG.counter_cooldown
        self.attacks = 0

    def intercept(self):
        if self.stage != "hold":
            return False
        self.stage = "triggered"
        self.elapsed = 0.0
        return True
