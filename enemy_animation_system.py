"""Data-driven animation metadata and combat event clock.

New-set art is authored as explicit sprite grids.  This module never guesses
frame boundaries: every clip declares its source grid, playback rate and loop
policy.  Combat events are recorded by the combat system at the moment the
corresponding gameplay action actually occurs.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ClipSpec:
    file: str
    columns: int
    rows: int
    fps: float = 10.0
    loop: bool = False
    phase: int = 1
    background: str = "alpha"


def _clips(names, columns, rows, *, fps=10, loop=False, phase=1,
           background="alpha"):
    result = {}
    for token in names.split():
        state, _, filename = token.partition("=")
        result[state] = ClipSpec((filename or state) + ".png", columns,
                                 rows, fps, loop, phase, background)
    return result


# `new_enemy_asstes` uses the existing repository spelling.
# `new_enemy_asstes` is the existing repository spelling and is kept intact.
NEW_ENEMY_ANIMATIONS = {
    "dragon": {
        "folder": "ice_dragon", "anchor": (0.5, 0.78),
        "states": {
            **_clips("idle", 4, 4, fps=8, loop=True),
            **_clips("hover", 8, 4, fps=8, loop=True),
            **_clips("hover_dash", 8, 4, fps=12),
            **_clips("tail_whip", 6, 4, fps=12),
            **_clips("bite claw_attack ice_beam ice_breath", 4, 4, fps=12),
            **_clips("roar recovery", 4, 4, fps=10),
            **_clips("death", 8, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 4, fps=10, background="black_matte"),
        },
    },
    "lich_dragon": {
        "folder": "lich_dragon", "anchor": (0.5, 0.78),
        "states": {
            **_clips("idle glide", 4, 4, fps=8, loop=True),
            **_clips("fly", 8, 4, fps=12, loop=True),
            **_clips("roar bite_attack claw_attack necrotic_breath_prepare "
                     "necrotic_breath_attack necrotic_breath_recovery "
                     "soul_projectile_attack dive_prepare recovery", 4, 4, fps=12),
            **_clips("tail_whip dive_attack death", 6, 4, fps=12),
            **_clips("hurt=damage_taken", 4, 2, fps=10),
            **_clips("phase2_transform", 6, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
            **_clips("phase2_fly", 8, 4, fps=12, loop=True, phase=2),
            **_clips("phase2_attack", 8, 4, fps=12, phase=2),
        },
    },
    "obsidian_mantis": {
        "folder": "obsidian_mantis", "anchor": (0.5, 0.89),
        "states": {
            **_clips("idle counter_idle", 4, 4, fps=8, loop=True),
            **_clips("counter_prepare", 4, 4, fps=10),
            **_clips("walk", 8, 4, fps=12, loop=True),
            **_clips("blade_combo", 8, 4, fps=12),
            **_clips("dash cross_slash counter_attack death", 6, 4, fps=12),
            **_clips("blade_slash_1 blade_slash_2 piercing_attack", 4, 4, fps=12),
            **_clips("recovery", 4, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 2, fps=10),
            **_clips("phase2_transform", 6, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
            **_clips("phase2_walk phase2_attack", 8, 4, fps=12, phase=2),
            **_clips("phase2_dash", 6, 4, fps=12, phase=2),
        },
    },
    "astral_centaur": {
        "folder": "astral_centaur", "anchor": (0.5, 0.78),
        "states": {
            **_clips("idle", 4, 4, fps=8, loop=True),
            **_clips("walk gallop", 4, 4, fps=12, loop=True),
            **_clips("anticipation=charge_attack charge_attack", 4, 4, fps=10),
            **_clips("ranged_attack meele_attack", 4, 4, fps=12),
            **_clips("recovery", 4, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 4, fps=10),
            **_clips("death", 8, 4, fps=9),
            **_clips("phase2_transform=phase2_transformation", 4, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
            **_clips("phase2_death", 4, 4, fps=9, phase=2),
        },
        "attacks": {"astral_lances": "ranged_attack",
                     "starfall_fan": "charge_attack"},
        "preparations": {"astral_lances": "ranged_attack",
                         "starfall_fan": "charge_attack"},
        "segments": {
            ("astral_lances", "anticipation", "ranged_attack"): (0, 7),
            ("astral_lances", "attack", "ranged_attack"): (8, 11),
            ("starfall_fan", "anticipation", "charge_attack"): (0, 5),
            ("starfall_fan", "attack", "charge_attack"): (6, 13),
        },
    },
    "colossal_armadillo": {
        "folder": "colossal_armadillo_turtle", "anchor": (0.5, 0.82),
        "states": {
            **_clips("idle", 4, 4, fps=8, loop=True),
            **_clips("armored_idle", 4, 4, fps=8, loop=True),
            **_clips("armor_close", 4, 4, fps=10),
            **_clips("walk=heavy_walk", 8, 4, fps=12, loop=True),
            **_clips("anticipation=curl_up", 4, 4, fps=10),
            **_clips("rolling attack=rolling", 8, 4, fps=14, loop=True),
            **_clips("impact=heav_ground_slam", 8, 4, fps=10),
            **_clips("recovery=recoverey", 4, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 2, fps=10),
            **_clips("death", 4, 4, fps=9),
            **_clips("phase2_transform=phase2_transformation", 4, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
            **_clips("phase2_attack", 4, 4, fps=12, phase=2),
        },
        "attacks": {"armadillo_roll": "rolling"},
        # RGB exports cannot be used as alpha sprites without destructive
        # color-key artifacts; those files are intentionally not registered.
    },
    "corrupted_gryphon": {
        "folder": "corrupted_gryphon", "anchor": (0.5, 0.78),
        "states": {
            **_clips("idle", 4, 4, fps=8, loop=True),
            **_clips("move=glide", 4, 4, fps=12, loop=True),
            **_clips("fly", 8, 4, fps=12, loop=True),
            **_clips("anticipation=dive_prepare takeoff", 4, 4, fps=10),
            **_clips("attack1 attack2", 4, 4, fps=12),
            **_clips("dive_attack landing", 4, 4, fps=12),
            **_clips("recovery landing", 4, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 2, fps=10),
            **_clips("death", 4, 4, fps=9),
            **_clips("phase2_transform=phase2_transformation", 4, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
        },
        "attacks": {"talon_dive": "dive_attack", "wing_sweep": "attack2"},
        "preparations": {"talon_dive": "anticipation", "wing_sweep": "attack2"},
        "recoveries": {"talon_dive": "landing", "wing_sweep": "recovery"},
        "segments": {
            ("talon_dive", "attack", "dive_attack"): (3, 11),
            ("wing_sweep", "anticipation", "attack2"): (0, 3),
            ("wing_sweep", "attack", "attack2"): (4, 11),
        },
    },
    "dreadmaw_behemoth": {
        "folder": "dreadmaw_behemoth", "anchor": (0.5, 0.80),
        "states": {
            **_clips("idle=phase1_idle", 4, 4, fps=8, loop=True),
            **_clips("walk=heavy_walk charge_run", 8, 4, fps=11, loop=True),
            **_clips("anticipation=roar", 4, 4, fps=9),
            **_clips("absorbtion_start", 4, 4, fps=9),
            **_clips("absorption_loop", 4, 4, fps=9, loop=True),
            **_clips("bite_attack claw_attack ground_attack", 4, 4, fps=12),
            **_clips("energy_discharge", 4, 4, fps=12),
            **_clips("recovery", 4, 4, fps=10),
            **_clips("hurt=damage_taken", 4, 2, fps=10),
            **_clips("death", 4, 4, fps=9),
            **_clips("phase2_transform=phase2_transformation", 4, 4, fps=9, phase=2),
            **_clips("phase2_idle", 4, 4, fps=8, loop=True, phase=2),
            **_clips("phase2_attack", 8, 4, fps=12, phase=2),
        },
        "attacks": {"maw_barrage": "energy_discharge", "shock_ring": "ground_attack"},
        "preparations": {"maw_barrage": "energy_discharge",
                         "shock_ring": "ground_attack"},
        "recoveries": {"maw_barrage": "recovery", "shock_ring": "ground_attack"},
        "phase2_attacks": {"shock_ring": "phase2_attack"},
        "phase2_preparations": {"shock_ring": "phase2_attack"},
        "phase2_recoveries": {"shock_ring": "phase2_attack"},
        "segments": {
            ("maw_barrage", "anticipation", "energy_discharge"): (0, 7),
            ("maw_barrage", "attack", "energy_discharge"): (8, 15),
            ("shock_ring", "anticipation", "ground_attack"): (0, 3),
            ("shock_ring", "attack", "ground_attack"): (4, 11),
            ("shock_ring", "recovery", "ground_attack"): (12, 15),
            ("shock_ring", "anticipation", "phase2_attack"): (0, 5),
            ("shock_ring", "attack", "phase2_attack"): (6, 15),
            ("shock_ring", "recovery", "phase2_attack"): (24, 31),
            ("maw_barrage", "recovery", "recovery"): (12, 15),
        },
        "effects": {
            "energy_discharge_impact": "energy_discharge_impact_fx.png",
            "energy_discharge_wave": "energy_discharge_wave_fx.png",
            "life_drain_beam": "life_drain_beam_fx.png",
            "life_drain_ship": "life_drain_ship_fx.png",
        },
    },
}


def _body(folder, anchor, groups):
    states = {}
    for names, columns, rows, fps, loop, phase in groups:
        states.update(_clips(names, columns, rows, fps=fps, loop=loop, phase=phase))
    return {"folder": folder, "anchor": anchor, "states": states}


# Grids and reading order follow the individual production reports. Rates are
# playback settings; attack sequences below own the combat clock.
NEW_ENEMY_ANIMATIONS.update({
    "primordial_serpent": _body("primordial_serpent", (.5, .82), [
        ("idle coiled_idle", 4, 4, 8, True, 1),
        ("walk=serpent_move", 8, 4, 12, True, 1),
        ("dash=serpent_dash", 8, 4, 14, False, 1),
        ("anticipation=roar bite_attack energy_breath_prepare energy_breath_attack "
         "energy_breath_recovery energy_projectile_attack regeneration_start "
         "regeneration_end recovery", 4, 4, 12, False, 1),
        ("coil_prepare coil_strike double_bite tail_whip regeneration_loop", 6, 4, 12, False, 1),
        ("hurt=damage_taken", 4, 2, 10, False, 1),
        ("phase2_transform", 6, 4, 9, False, 2),
        ("phase2_idle", 4, 4, 8, True, 2),
        ("phase2_walk=phase2_move", 8, 4, 12, True, 2),
        ("phase2_dash phase2_attack", 8, 4, 12, False, 2),
        ("death", 8, 4, 9, False, 1),
    ]),
    "shadow_weave": _body("shadow_weave_arachnid", (.5, .84), [
        ("idle shadow_phase_idle", 4, 4, 8, True, 1),
        ("walk sprint", 8, 4, 12, True, 1),
        ("anticipation=ambush_prepare ambush_prepare fang_attack leg_pierce_attack "
         "web_shot_prepare web_shot_attack shadow_cast shadow_phase_in shadow_phase_out "
         "summon_prepare recovery", 4, 4, 12, False, 1),
        ("ambush_attack web_barrage summon_cast", 6, 4, 12, False, 1),
        ("leg_combo death", 8, 4, 12, False, 1),
        ("hurt=damage_taken", 4, 2, 10, False, 1),
        ("phase2_transform", 8, 4, 9, False, 2),
        ("phase2_idle", 4, 4, 8, True, 2),
        ("phase2_walk phase2_sprint", 8, 4, 12, True, 2),
        ("phase2_attack", 8, 4, 12, False, 2),
        ("phase2_summon", 6, 4, 12, False, 2),
        ("phase2_hurt=phase2_damage_taken", 4, 2, 10, False, 2),
    ]),
    "spire_walker": _body("spire_walker", (.5, .89), [
        ("idle siege_idle weakened_idle", 4, 4, 8, True, 1),
        ("walk=heavy_walk heavy_advance", 8, 4, 11, True, 1),
        ("siege_deploy siege_release heavy_stomp heavy_melee_attack beam_charge "
         "beam_attack beam_recovery energy_overload power_failure", 6, 4, 12, False, 1),
        ("energy_barrage", 8, 4, 12, False, 1),
        ("energy_projectile_attack generator_damage_reaction recovery", 4, 4, 12, False, 1),
        ("hurt=damage_taken", 4, 2, 10, False, 1),
        ("phase2_transform", 8, 4, 9, False, 2),
        ("phase2_idle", 4, 4, 8, True, 2),
        ("phase2_walk=phase2_heavy_walk", 8, 4, 11, True, 2),
        ("phase2_beam_charge phase2_beam_attack", 6, 4, 12, False, 2),
        ("phase2_beam_recovery", 4, 4, 10, False, 2),
        ("phase2_attack", 8, 4, 12, False, 2),
        ("phase2_hurt=phase2_damage_taken", 4, 2, 10, False, 2),
        ("death", 8, 4, 9, False, 1),
    ]),
    "void_lurker": _body("void_lurker", (.5, .80), [
        ("idle ethereal_idle", 4, 4, 8, True, 1),
        ("move ethereal_move", 8, 4, 12, True, 1),
        ("void_dash melee_combo death", 8, 4, 12, False, 1),
        ("teleport_attack dimensional_rift_cast gravity_distortion_cast "
         "void_beam_prepare void_beam_attack", 6, 4, 12, False, 1),
        ("void_projectile_prepare void_projectile_attack", 4, 4, 12, False, 1),
        ("teleport_out teleport_in melee_attack ethereal_enter ethereal_exit "
         "recovery void_beam_recovery", 4, 4, 12, False, 1),
        ("hurt=damage_taken", 4, 2, 10, False, 1),
        ("phase2_transform", 8, 4, 9, False, 2),
        ("phase2_idle", 4, 4, 8, True, 2),
        ("phase2_move phase2_attack", 8, 4, 12, False, 2),
        ("phase2_teleport_out phase2_teleport_in phase2_recovery phase2_beam_recovery", 4, 4, 12, False, 2),
        ("phase2_teleport_attack phase2_beam_prepare phase2_beam_attack phase2_rift_cast", 6, 4, 12, False, 2),
        ("phase2_hurt=phase2_damage_taken", 4, 2, 10, False, 2),
    ]),
})
NEW_ENEMY_ANIMATIONS["void_lurker"]["states"]["phase2_move"] = ClipSpec(
    "phase2_move.png", 8, 4, 12, True, 2)


def visual_horizontal_velocity(enemy) -> float:
    """Use actual displacement, including scripted rolls and return movement."""
    return float(getattr(enemy, "vx", -float(getattr(enemy, "move_velocity", 0.0))))


def locomotion_clip(enemy_type: str, velocity: float, speed: float) -> str:
    """Choose body art without changing the combat movement."""
    speed = max(1.0, abs(float(speed)))
    if enemy_type == "obsidian_mantis":
        return "walk"
    if enemy_type == "astral_centaur":
        return "gallop" if abs(velocity) > speed * 1.15 else "walk"
    if enemy_type == "dreadmaw_behemoth":
        return "charge_run" if abs(velocity) > speed * 1.15 else "walk"
    if enemy_type == "colossal_armadillo":
        return "walk"
    if enemy_type == "corrupted_gryphon":
        return "fly" if abs(velocity) > speed * .8 else "move"
    if enemy_type == "shadow_weave":
        return "sprint" if abs(velocity) > speed * 1.15 else "walk"
    if enemy_type == "spire_walker":
        return "heavy_advance" if abs(velocity) > speed * 1.15 else "walk"
    if enemy_type == "primordial_serpent":
        return "walk"
    if enemy_type == "void_lurker":
        return "move"
    return "move"


# World pixels per complete authored gait cycle. These affect only the
# animation clock, which follows distance so feet do not slide at low speeds.
GAIT_CYCLE_DISTANCE = {
    ("astral_centaur", "walk"): 100.0,
    ("astral_centaur", "gallop"): 155.0,
    ("colossal_armadillo", "walk"): 100.0,
    ("dreadmaw_behemoth", "walk"): 105.0,
}

# The remaining cells have matte extraction cuts through the torso or feet.
# Keep the usable authored cells in their original order.
DREADMAW_WALK_CELLS = (0, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 17, 18, 19, 20, 21,
                      24, 25, 26, 27, 28, 30)


def grounded_enemy_frame(enemy, count: int) -> int | None:
    """Anchor the Stalker's stepping cycle to its horizontal travel."""
    if getattr(enemy, "enemy_type", "") != "stalker" or count < 2:
        return None
    return int((-float(enemy.x) / 140.0 % 1.0) * count) % count


def attack_visual_frame(enemy_type, attack_key, state, clip, count, progress):
    """Map a combat window to the authored section of a body animation."""
    count = max(1, int(count))
    segments = NEW_ENEMY_ANIMATIONS.get(enemy_type, {}).get("segments", {})
    first, last = segments.get((attack_key, state, clip), (0, count - 1))
    first = max(0, min(count - 1, first))
    last = max(first, min(count - 1, last))
    progress = max(0.0, min(1.0, float(progress)))
    return min(last, first + round(progress * (last - first + 1)))


def legacy_attack_frame(count, state, progress):
    """Use the preparation, action and return portions of the old 8-cell strip."""
    if count != 8:
        return min(count - 1, max(0, int(progress * count)))
    first, last = {"anticipation": (0, 1), "attack": (2, 4),
                   "impact": (4, 4), "recovery": (5, 7)}.get(state, (0, 7))
    return min(last, first + max(0, round(min(1.0, progress) * (last - first + 1))))


def resolve_clip(enemy_type: str, state: str, attack_key: str = "",
                 phase: int | None = None):
    """Resolve an authored clip with an explicit, safe fallback policy."""
    config = NEW_ENEMY_ANIMATIONS.get(enemy_type)
    if not config:
        return None
    states = config["states"]
    phase = (2 if str(state).startswith("phase2") else 1) \
        if phase is None else int(phase)
    if attack_key:
        if state == "attack":
            mappings = (config.get("phase2_attacks", {}) if phase == 2
                        else config.get("attacks", {}))
        elif state == "anticipation":
            mappings = (config.get("phase2_preparations", {}) if phase == 2
                        else config.get("preparations", {}))
        elif state == "recovery":
            mappings = (config.get("phase2_recoveries", {}) if phase == 2
                        else config.get("recoveries", {}))
        else:
            mappings = {}
        state = mappings.get(attack_key, state)
    if state in states and states[state].phase == phase:
        return config, states[state], state
    if state in {"run", "dash"}:
        state = "move" if "move" in states else "walk"
    if state == "move" and state not in states:
        state = "walk"
    if state in states and states[state].phase == phase:
        return config, states[state], state
    fallback = "phase2_idle" if phase == 2 else "idle"
    if fallback in states and states[fallback].phase == phase:
        return config, states[fallback], fallback
    return None


def phase_transition_duration(enemy_type: str) -> float:
    """Use the authored transformation clip's full declared duration."""
    config = NEW_ENEMY_ANIMATIONS.get(enemy_type)
    clip = config.get("states", {}).get("phase2_transform") if config else None
    if not clip or clip.fps <= 0:
        return 0.0
    return clip.columns * clip.rows / clip.fps


def emit_combat_event(enemy: Any, event: str, *, attack: str = "",
                      payload: dict | None = None, repeatable: bool = False):
    """Record a bounded diagnostic event once per combat occurrence.

    Callers own action timing and damage. An `attack` key makes duplicate
    callbacks idempotent until the next attack occurrence token changes.
    """
    occurrence = int(getattr(enemy, "animation_attack_occurrence", 0))
    token = (event, attack, occurrence)
    dedupe = getattr(enemy, "animation_event_dedupe", None)
    if dedupe is None:
        enemy.animation_event_dedupe = dedupe = set()
    if not repeatable and token in dedupe:
        return False
    dedupe.add(token)
    if len(dedupe) > 128:
        # Keep recent-cycle markers only; event history is separately bounded.
        enemy.animation_event_dedupe = {item for item in dedupe
                                        if item[2] >= occurrence - 2}
    history = getattr(enemy, "animation_event_log", None)
    if history is None:
        enemy.animation_event_log = history = deque(maxlen=32)
    history.append({"event": event, "attack": attack,
                    "occurrence": occurrence,
                    "payload": dict(payload or {})})
    return True


def begin_attack_occurrence(enemy, attack: str = ""):
    enemy.animation_attack_occurrence = int(
        getattr(enemy, "animation_attack_occurrence", 0)) + 1
    emit_combat_event(enemy, "attack_prepare", attack=attack)


def advance_animation_timeline(enemy: Any, *, frame_count: int, fps: float,
                               dt: float, events: tuple[tuple[int, str], ...],
                               loop: bool):
    """Advance authored frame events, including events in skipped frames.

    This generic clip clock is available for future frame-authored effects.
    Existing gameplay actions continue to be fired by the combat simulation.
    """
    frame_count = max(1, int(frame_count))
    fps = max(0.0, float(fps))
    dt = max(0.0, float(dt))
    old = max(0.0, float(getattr(enemy, "animation_timeline_total", 0.0)))
    new = old + dt
    duration = frame_count / fps if fps else float("inf")
    event_frames = {}
    for frame, name in events:
        if 0 <= int(frame) < frame_count:
            event_frames.setdefault(int(frame), []).append(str(name))
    fired = []
    if fps:
        first_cycle = int(old / duration) if loop else 0
        last_cycle = int(new / duration) if loop else 0
        for cycle in range(first_cycle, last_cycle + 1):
            for frame, names in event_frames.items():
                moment = cycle * duration + frame / fps
                crossed = (old <= moment < new if loop and frame == 0
                           else old < moment <= new)
                if crossed:
                    if not loop and moment > duration:
                        continue
                    for name in names:
                        if loop:
                            fired.append(name)
                        else:
                            key = (frame, name)
                            fired_keys = getattr(enemy, "animation_timeline_fired", None)
                            if fired_keys is None:
                                enemy.animation_timeline_fired = fired_keys = set()
                            if key not in fired_keys:
                                fired_keys.add(key)
                                fired.append(name)
    enemy.animation_timeline_total = new
    enemy.animation_timeline_elapsed = (new % duration if loop and fps
                                        else min(new, duration))
    return fired
