"""Configuration and lifecycle for bosses with a second form."""
from dataclasses import dataclass
import enemy_damage_balance as damage_balance

from enemy_animation_system import NEW_ENEMY_ANIMATIONS, phase_transition_duration


@dataclass(frozen=True)
class BossPhaseConfig:
    # An absolute HP value takes precedence over the encounter-scaled pool.
    phase2_hp: float | None = None
    phase2_hp_multiplier: float = 1.0
    transform_seconds: float | None = None
    death_seconds: float | None = None
    phase2_visual: str | None = None


# Only archetypes with an established second form opt in. Other bosses retain
# their existing single-pool behavior. HP tuning can be set per archetype.
BOSS_PHASES = {
    "astral_centaur": BossPhaseConfig(),
    "colossal_armadillo": BossPhaseConfig(),
    "corrupted_gryphon": BossPhaseConfig(),
    "dreadmaw_behemoth": BossPhaseConfig(),
    "obsidian_mantis": BossPhaseConfig(),
    "primordial_serpent": BossPhaseConfig(),
    "shadow_weave": BossPhaseConfig(),
    "spire_walker": BossPhaseConfig(),
    "void_lurker": BossPhaseConfig(),
    "lich_dragon": BossPhaseConfig(),  # standalone test-arena form
}


def phase_config(enemy):
    return BOSS_PHASES.get(getattr(enemy, "enemy_type", "")) if getattr(enemy, "is_boss", False) else None


def _clip_seconds(enemy, name):
    config = NEW_ENEMY_ANIMATIONS.get(enemy.enemy_type, {})
    clip = config.get("states", {}).get(name)
    return clip.columns * clip.rows / clip.fps if clip and clip.fps > 0 else 0.0


def begin_depletion(enemy):
    """Consume a depleted pool once. No overflow crosses the form boundary."""
    config = phase_config(enemy)
    has_death_clip = (getattr(enemy, "is_boss", False)
                      and "death" in NEW_ENEMY_ANIMATIONS.get(enemy.enemy_type, {}).get("states", {}))
    if ((not config and not has_death_clip) or enemy.hp > 0
            or getattr(enemy, "boss_phase_state", "combat") != "combat"):
        return None
    if config and getattr(enemy, "boss_phase", 1) == 1:
        enemy.boss_phase1_max_hp = enemy.max_hp
        enemy.boss_phase_state = "transforming"
        duration = config.transform_seconds
        if duration is None:
            duration = phase_transition_duration(enemy.enemy_type)
        enemy.boss_phase_duration = max(.001, duration or 1.0)
        enemy.boss_phase_timer = enemy.boss_phase_duration
        enemy.boss_phase_transition_t = enemy.boss_phase_timer
        enemy.boss_anim_state = "phase2_transform"
    else:
        enemy.boss_phase_state = "dying"
        duration = config.death_seconds if config else None
        if duration is None:
            duration = (_clip_seconds(enemy, "phase2_death")
                        or _clip_seconds(enemy, "death") or .65)
        enemy.boss_phase_duration = max(.001, duration)
        enemy.boss_phase_timer = enemy.boss_phase_duration
        enemy.boss_anim_state = "death"
    enemy.hp = 0.0
    enemy.boss_anim_elapsed = 0.0
    enemy.hurt_t = enemy.hit_flash = 0.0
    enemy.boss_anim_attack_t = enemy.boss_anim_impact_t = 0.0
    enemy.boss_attack_phase = "rest"
    enemy.boss_attack_timer = 0.0
    enemy.boss_attack_waves_left = 0
    enemy.boss_sequence_key = ""
    enemy.boss_sequence_facing_right = None
    enemy.boss_sequence_elapsed = 0.
    enemy.boss_sequence_wait = .35
    enemy.boss_sequence_cursor = 0
    enemy.armadillo_state = "approach"
    enemy.armadillo_timer = 0.0
    enemy.breath_phase = enemy.atk_kind = 0
    enemy.bomb_marks = enemy.spike_marks = None
    enemy.active_attack = None
    if enemy.enemy_type == "spire_walker":
        enemy.spire_state = "rest"
        enemy.spire_timer = 0.
        enemy.spire_extra_due = False
        enemy.spire_forced_sequence = False
    return enemy.boss_phase_state


def advance_phase(enemy, dt):
    """Return a lifecycle event when an animation completes."""
    state = getattr(enemy, "boss_phase_state", "combat")
    if state not in ("transforming", "dying"):
        return None
    enemy.boss_phase_timer = max(0.0, enemy.boss_phase_timer - max(0.0, dt))
    enemy.boss_anim_elapsed = enemy.boss_phase_duration - enemy.boss_phase_timer
    if state == "transforming":
        enemy.boss_phase_transition_t = enemy.boss_phase_timer
    if enemy.boss_phase_timer > 0:
        return None
    if state == "dying":
        enemy.boss_phase_state = "dead"
        return "death_complete"
    config = phase_config(enemy)
    base = enemy.boss_phase1_max_hp
    enemy.max_hp = max(1.0, config.phase2_hp if config.phase2_hp is not None
                       else base * config.phase2_hp_multiplier)
    enemy.hp = enemy.max_hp
    enemy.boss_phase = 2
    enemy.boss_phase_state = "combat"
    enemy.boss_anim_state = "idle"
    enemy.boss_anim_elapsed = 0.0
    enemy.hurt_t = enemy.hit_flash = 0.0
    enemy.enraged = True
    # Preserve the existing second-form bonuses at the new activation point.
    multiplier = (getattr(enemy, "boss_phase_damage_multiplier", None)
                  or damage_balance.phase_damage_multiplier(enemy.enemy_type))
    enemy.damage = int(enemy.damage * multiplier)
    enemy.speed += 8.0
    if config.phase2_visual:
        enemy.visual_type = config.phase2_visual
    return "phase_complete"


def phase_locked(enemy):
    return getattr(enemy, "boss_phase_state", "combat") in ("transforming", "dying", "dead")
