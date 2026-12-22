"""Combat-driven animation state selection for boss sprites.

This module deliberately contains no rendering or gameplay rules.  The combat
simulation owns the clock; renderers consume the state and elapsed time it
publishes here.  Missing art is reported to the renderer as a state to fall
back from, never synthesized into fake sprite frames.
"""

from __future__ import annotations

from enemy_animation_system import (
    emit_combat_event, NEW_ENEMY_ANIMATIONS, visual_horizontal_velocity,
    locomotion_clip, GAIT_CYCLE_DISTANCE,
)
from boss_attack_sequences import current_sequence
import boss_v3_motion


ANIMATION_STATES = (
    "idle", "move", "walk", "run", "hover", "fly", "dash",
    "anticipation", "attack", "impact", "recovery", "hurt",
    "phase2_transform", "phase2_idle", "interrupted", "death",
)

_BOSS_PHASE_STATE = {
    "rest": "idle",
    "telegraph": "anticipation",
    "fire": "attack",
    "recovery": "recovery",
}

# A new hit reaction requires a short gap in incoming fire. The hit flash and
# HP damage remain independent of this visual debounce.
HURT_QUIET_SECONDS = .4


def boss_action_locked(enemy) -> bool:
    """Whether an ordinary hit must leave the boss's body animation alone."""
    return bool(
        getattr(enemy, "boss_phase_state", "combat") != "combat"
        or current_sequence(enemy)
        or getattr(enemy, "boss_attack_phase", "rest") != "rest"
        or getattr(enemy, "boss_anim_attack_t", 0.) > 0.
        or getattr(enemy, "boss_anim_impact_t", 0.) > 0.
        or getattr(enemy, "boss_anim_interrupted_t", 0.) > 0.
        or getattr(getattr(enemy, "active_attack", None), "state", "") in ("windup", "recovery")
        or getattr(enemy, "breath_phase", 0)
        or getattr(enemy, "atk_kind", 0) in (2, 3)
        or getattr(enemy, "armadillo_state", "") in ("windup", "rolling", "recovery")
        or getattr(enemy, "spire_state", "") in ("charging", "firing", "stomp_telegraph", "recovery")
        or getattr(getattr(enemy, "mantis_state", None), "stage", "")
            in ("prepare", "hold", "triggered", "attack", "retreat", "recovery")
        or getattr(getattr(enemy, "dreadmaw_state", None), "action", "")
    )


def request_boss_hurt(enemy, duration: float) -> None:
    """Request a visual reaction without changing any combat timers."""
    quiet = getattr(enemy, "boss_hurt_quiet_t", 0.)
    enemy.boss_hurt_quiet_t = HURT_QUIET_SECONDS
    if boss_action_locked(enemy):
        enemy.hurt_t = 0.
    elif quiet <= 0. and getattr(enemy, "hurt_t", 0.) <= 0.:
        enemy.hurt_t = max(0., float(duration))


def set_animation_state(enemy, state: str) -> None:
    """Change state without restarting an animation that is already active."""
    if state not in ANIMATION_STATES:
        state = "idle"
    if getattr(enemy, "boss_anim_state", "idle") != state:
        enemy.boss_anim_state = state
        enemy.boss_anim_elapsed = 0.0
        if state == "recovery" and getattr(enemy, "enemy_type", "") in NEW_ENEMY_ANIMATIONS:
            remaining = (getattr(enemy, "armadillo_timer", 0.0)
                         if getattr(enemy, "enemy_type", "") == "colossal_armadillo"
                         else getattr(enemy, "boss_attack_timer", 0.0))
            enemy.boss_visual_recovery_duration = max(.001, float(remaining))
        emit_combat_event(enemy, "animation_state",
                          payload={"state": state}, repeatable=True)


def advance_boss_animation(enemy, dt: float) -> str:
    """Advance one combat-owned tick and derive the boss's visual state.

    Call only while combat advances.  Pausing the game therefore pauses this
    clock as well.  Gameplay attack timing remains owned by PvECombat.
    """
    dt = max(0.0, float(dt))
    boss_v3_motion.advance(enemy, dt, locked=boss_action_locked(enemy))
    enemy.boss_hurt_quiet_t = max(0., float(getattr(enemy, "boss_hurt_quiet_t", 0.)) - dt)
    if boss_action_locked(enemy):
        enemy.hurt_t = 0.
    lifecycle = getattr(enemy, "boss_phase_state", "combat")
    if lifecycle != "combat":
        set_animation_state(enemy, "phase2_transform" if lifecycle == "transforming" else "death")
        return enemy.boss_anim_state
    sequence = current_sequence(enemy)
    if sequence and getattr(enemy, "boss_phase_state", "combat") == "combat":
        stage = sequence.stage(getattr(enemy, "boss_sequence_elapsed", 0.))
        set_animation_state(enemy, {"prepare": "anticipation", "active": "attack",
                                    "recovery": "recovery", "complete": "idle"}[stage])
        return enemy.boss_anim_state
    if getattr(enemy, "enemy_type", "") not in NEW_ENEMY_ANIMATIONS:
        return _advance_legacy_boss_animation(enemy, dt)
    velocity = visual_horizontal_velocity(enemy)
    speed = max(1.0, abs(float(getattr(enemy, "speed", 1.0))))
    if abs(velocity) > 4.0:
        clip = locomotion_clip(enemy.enemy_type, velocity, speed)
        stride = GAIT_CYCLE_DISTANCE.get((enemy.enemy_type, clip))
        if stride:
            enemy.boss_gait_phase = (
                float(getattr(enemy, "boss_gait_phase", 0.0)) - velocity * dt / stride
            ) % 1.0
        rate = max(.65, min(1.55, abs(velocity) / speed))
        enemy.boss_locomotion_elapsed = (
            float(getattr(enemy, "boss_locomotion_elapsed", 0.0)) + dt * rate
        )
    else:
        enemy.boss_locomotion_elapsed = 0.0
        enemy.boss_gait_phase = 0.0
    enemy.boss_anim_elapsed = max(
        0.0, float(getattr(enemy, "boss_anim_elapsed", 0.0)) + dt
    )

    # Visual windows advance even when hurt or transformation takes priority.
    # Otherwise an old release can reappear after the higher-priority state.
    attack_before = float(getattr(enemy, "boss_anim_attack_t", 0.0))
    enemy.boss_anim_attack_t = max(0.0, attack_before - dt)
    if attack_before > 0.0 and enemy.boss_anim_attack_t == 0.0:
        enemy.boss_anim_impact_t = 0.12
    else:
        enemy.boss_anim_impact_t = max(
            0.0, float(getattr(enemy, "boss_anim_impact_t", 0.0)) - dt)
    transition_before = float(getattr(enemy, "boss_phase_transition_t", 0.0))
    enemy.boss_phase_transition_t = max(0.0, transition_before - dt)
    if transition_before > 0.0 and enemy.boss_phase_transition_t == 0.0:
        emit_combat_event(enemy, "phase_complete", payload={"phase": 2})

    # Combat-owned windows take priority over ordinary visual hit reactions.
    if getattr(enemy, "boss_phase_transition_t", 0.0) > 0.0:
        # A hit flash remains visible, but must not cut off the transformation.
        desired = "phase2_transform"
    elif getattr(enemy, "boss_anim_interrupted_t", 0.0) > 0.0:
        enemy.boss_anim_interrupted_t = max(
            0.0, float(enemy.boss_anim_interrupted_t) - dt)
        desired = ("interrupted" if enemy.boss_anim_interrupted_t > 0.0
                   else "recovery")
    elif attack_before > 0.0:
        desired = "attack"
    elif getattr(enemy, "boss_anim_impact_t", 0.0) > 0.0:
        desired = "impact"
    elif (getattr(enemy, "boss_anim_state", "idle") == "phase2_transform"
          and getattr(enemy, "enraged", False)
          and getattr(enemy, "boss_attack_phase", "rest") == "rest"
          and not (getattr(enemy, "enemy_type", "") == "colossal_armadillo"
                   and getattr(enemy, "armadillo_state", "") in
                   ("windup", "rolling", "recovery"))):
        desired = "phase2_idle"
    else:
        desired = None

    if desired is None:
        if getattr(enemy, "enemy_type", "") == "dragon":
            if getattr(enemy, "breath_phase", 0) == 1:
                desired = "anticipation"
            elif getattr(enemy, "breath_phase", 0) == 2:
                desired = "attack"
            elif getattr(enemy, "atk_kind", 0) in (2, 3):
                desired = "anticipation" if getattr(enemy, "atk_t", 0.0) > 0 else "attack"
            else:
                desired = "idle"
        elif getattr(enemy, "enemy_type", "") == "colossal_armadillo":
            desired = {
                "windup": "anticipation",
                "rolling": "attack",
                "recovery": "recovery",
            }.get(getattr(enemy, "armadillo_state", "approach"), "idle")
        else:
            desired = _BOSS_PHASE_STATE.get(
                getattr(enemy, "boss_attack_phase", "rest"), "idle"
            )
    if desired in ("idle", "phase2_idle") and getattr(enemy, "hurt_t", 0.) > 0.:
        desired = "hurt"
    set_animation_state(enemy, desired)
    return enemy.boss_anim_state


def _advance_legacy_boss_animation(enemy, dt):
    """Keep the existing clock for bosses without a complete new set."""
    enemy.boss_anim_elapsed = max(
        0.0, float(getattr(enemy, "boss_anim_elapsed", 0.0)) + dt)
    if getattr(enemy, "boss_anim_interrupted_t", 0.0) > 0.0:
        enemy.boss_anim_interrupted_t = max(
            0.0, float(enemy.boss_anim_interrupted_t) - dt)
        desired = ("interrupted" if enemy.boss_anim_interrupted_t > 0.0
                   else "recovery")
    elif (getattr(enemy, "boss_anim_state", "idle") == "phase2_transform"
          and getattr(enemy, "enraged", False)
          and getattr(enemy, "boss_phase_transition_t", 0.0) <= 0.0):
        desired = "phase2_idle"
    elif getattr(enemy, "boss_phase_transition_t", 0.0) > 0.0:
        enemy.boss_phase_transition_t = max(
            0.0, float(enemy.boss_phase_transition_t) - dt)
        desired = ("phase2_transform" if enemy.boss_phase_transition_t > 0.0
                   else "phase2_idle")
        if enemy.boss_phase_transition_t == 0.0:
            emit_combat_event(enemy, "phase_complete", payload={"phase": 2})
    elif getattr(enemy, "boss_anim_attack_t", 0.0) > 0.0:
        enemy.boss_anim_attack_t = max(0.0, enemy.boss_anim_attack_t - dt)
        if enemy.boss_anim_attack_t == 0.0:
            enemy.boss_anim_impact_t = max(
                float(getattr(enemy, "boss_anim_impact_t", 0.0)), 0.12)
        desired = "attack"
    elif getattr(enemy, "boss_anim_impact_t", 0.0) > 0.0:
        enemy.boss_anim_impact_t = max(0.0, enemy.boss_anim_impact_t - dt)
        desired = "impact" if enemy.boss_anim_impact_t > 0.0 else None
    else:
        desired = None
    if desired is None:
        if getattr(enemy, "enemy_type", "") == "dragon":
            if getattr(enemy, "breath_phase", 0) == 1:
                desired = "anticipation"
            elif getattr(enemy, "breath_phase", 0) == 2:
                desired = "attack"
            elif getattr(enemy, "atk_kind", 0) in (2, 3):
                desired = "anticipation" if getattr(enemy, "atk_t", 0.0) > 0 else "attack"
            else:
                desired = "idle"
        else:
            desired = _BOSS_PHASE_STATE.get(
                getattr(enemy, "boss_attack_phase", "rest"), "idle")
    if desired in ("idle", "phase2_idle") and getattr(enemy, "hurt_t", 0.) > 0.:
        desired = "hurt"
    set_animation_state(enemy, desired)
    return enemy.boss_anim_state

