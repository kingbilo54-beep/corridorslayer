"""Dreadmaw-only combat timing and transient state. No persistent data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DreadmawConfig:
    absorb_prepare: float = 1.5
    absorb_active: float = 3.0
    recovery: float = 2.0
    absorb_cooldown: float = 12.0
    attacks_between_specials: int = 2
    impact_fx_seconds: float = 0.25
    energy_capacity_hp_fraction: float = 0.10
    discharge_max_multiplier: float = 2.0
    drain_prepare: float = 1.5
    drain_active: float = 3.0
    drain_cooldown: float = 25.0
    drain_damage_per_second_multiplier: float = 0.35
    drain_heal_fraction: float = 0.50
    drain_heal_cap_fraction: float = 0.05
    drain_radius: float = 12.0


CONFIG = DreadmawConfig()


@dataclass
class DreadmawState:
    action: str = ""
    stage: str = ""
    elapsed: float = 0.0
    energy: float = 0.0
    healed: float = 0.0
    target: tuple[float, float] = (0.0, 0.0)
    origin: tuple[float, float] = (0.0, 0.0)
    released: bool = False
    absorb_cd: float = 0.0
    drain_cd: float = 0.0
    rotation: int = 0
    last_special: str = ""

    def clear_action(self):
        self.action = self.stage = ""
        self.elapsed = self.energy = self.healed = 0.0
        self.target = (0.0, 0.0)
        self.origin = (0.0, 0.0)
        self.released = False

    @property
    def absorbing(self):
        return self.action == "absorb" and self.stage == "active"

    @property
    def draining(self):
        return self.action == "drain" and self.stage == "active"

    def energy_fraction(self, max_hp):
        return min(1.0, self.energy / max(1.0, max_hp * CONFIG.energy_capacity_hp_fraction))

    def discharge_multiplier(self, max_hp):
        return 1.0 + (CONFIG.discharge_max_multiplier - 1.0) * self.energy_fraction(max_hp)

    def heal_from_damage(self, damage, max_hp):
        remaining = max(0.0, max_hp * CONFIG.drain_heal_cap_fraction - self.healed)
        return min(remaining, max(0.0, damage) * CONFIG.drain_heal_fraction)

    def interrupt(self):
        self.stage = "recovery"
        self.elapsed = self.energy = 0.0
        self.released = True

    def reset(self):
        self.clear_action()
        self.absorb_cd = self.drain_cd = 0.0
        self.rotation = 0
        self.last_special = ""


def discharge_sequence(phase):
    from boss_attack_sequences import BOSS_SEQUENCES
    key = "dreadmaw_p2_discharge" if phase == 2 else "dreadmaw_discharge"
    return next(s for s in BOSS_SEQUENCES["dreadmaw_behemoth"][phase] if s.key == key)


def stage_duration(state, phase):
    if state.stage == "prepare":
        return CONFIG.absorb_prepare if state.action == "absorb" else CONFIG.drain_prepare
    if state.stage == "active":
        return CONFIG.absorb_active if state.action == "absorb" else CONFIG.drain_active
    if state.stage == "discharge":
        return discharge_sequence(phase).duration
    return CONFIG.recovery


def visual_pose(state, phase, count, fps):
    """Return the body clip and frame for the live special state."""
    if state.stage == "prepare":
        clip = "absorbtion_start" if state.action == "absorb" else "phase2_attack"
        first, end = (0, count) if state.action == "absorb" else (20, 24)
    elif state.stage == "active":
        clip = "absorption_loop" if state.action == "absorb" else "phase2_idle"
        return clip, int(state.elapsed * fps) % max(1, count)
    elif state.stage == "discharge":
        sequence = discharge_sequence(phase)
        clip, first, end = sequence.clip, sequence.first, sequence.last
    else:
        clip, first, end = "recovery", 0, count
    progress = min(0.999999, max(0.0, state.elapsed / max(.001, stage_duration(state, phase))))
    return clip, min(max(0, count - 1), first + int(progress * (end - first)))


def visual_clip(state, phase):
    if state.stage == "prepare":
        return "absorbtion_start" if state.action == "absorb" else "phase2_attack"
    if state.stage == "active":
        return "absorption_loop" if state.action == "absorb" else "phase2_idle"
    if state.stage == "discharge":
        return discharge_sequence(phase).clip
    return "recovery"
