"""Headless combat and body-selection audit. Uses synthetic HP and no saves.

Run with ``python -B tools/audit_boss_animation_priorities.py --output PATH``.
Counts of incomplete attacks refer to authored sequences that were replaced
before their completion event. Legacy controllers without completion events
are reported separately. An attack still running at the sample end is excluded.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
_temporary_data = tempfile.TemporaryDirectory(prefix="cs_boss_priority_audit_")
os.environ["CS_DATA_DIR"] = _temporary_data.name

import boss_attack_sequences as sequences
import boss_animation
from boss_phases import BOSS_PHASES
from enemy_animation_system import NEW_ENEMY_ANIMATIONS
import main
import pve_system as pve


def busy(enemy):
    return bool(getattr(enemy, "boss_sequence_key", "") or
                getattr(enemy, "boss_attack_phase", "rest") != "rest" or
                getattr(enemy, "breath_phase", 0) or
                getattr(enemy, "armadillo_state", "approach") in
                ("windup", "rolling", "recovery") or
                getattr(enemy, "spire_state", "rest") in
                ("charging", "firing", "stomp_telegraph", "recovery") or
                getattr(getattr(enemy, "mantis_state", None), "stage", "") in
                ("prepare", "hold", "triggered", "attack", "recovery") or
                getattr(getattr(enemy, "dreadmaw_state", None), "action", ""))


def legacy_controller(key):
    return key if key in ("fire_bombs", "ice_spikes", "dragon_breath") else "main"


def legacy_running(enemy, controller):
    if controller == "fire_bombs":
        return enemy.atk_kind == 2
    if controller == "ice_spikes":
        return enemy.atk_kind == 3
    if controller == "dragon_breath":
        return bool(enemy.breath_phase)
    return bool(getattr(enemy, "boss_sequence_key", "") or
                getattr(enemy, "boss_attack_phase", "rest") != "rest" or
                getattr(enemy, "armadillo_state", "approach") in
                ("windup", "rolling", "recovery", "returning") or
                getattr(enemy, "spire_state", "rest") in
                ("charging", "firing", "stomp_telegraph", "recovery") or
                getattr(getattr(enemy, "dreadmaw_state", None), "action", "") or
                getattr(getattr(enemy, "mantis_state", None), "stage", ""))


def run_case(kind, phase, fire, seconds=12, replay_previous=False):
    random.seed(3817)
    combat = pve.PvECombat(False)
    combat.spawn_queue = 0
    combat.main_fire_enabled = False
    combat.enemies.clear()
    combat.projectiles.clear()
    combat.player_hp = combat.max_player_hp = 1e12
    enemy = pve.Enemy("audit", 1e12, 1e12, 20, 0, 0, kind,
                      x=pve.BOSS_HOLD_X.get(kind, 400), y=270, is_boss=True,
                      boss_phase=phase, enraged=phase == 2)
    enemy.base_y = 270
    enemy.visual_type = kind
    enemy.boss_sequence_wait = 0
    combat.enemies = [enemy]
    counts = Counter()
    pending = set()
    legacy_pending = set()
    begin, emit = pve.begin_attack_occurrence, pve.emit_combat_event
    hurt, advance = pve.request_boss_hurt, pve.advance_boss_animation
    load, old_load, art = main._load_new_enemy_clip, main.load_enemy_anim, main._load_boss_art_frames

    def on_begin(e, key=""):
        if e is enemy:
            counts["starts"] += 1
            if sequences.current_sequence(e):
                counts["tracked_starts"] += 1
            else:
                controller = legacy_controller(key)
                if controller in legacy_pending:
                    if legacy_running(e, controller):
                        counts["legacy_aborted_observed"] += 1
                    else:
                        counts["legacy_completed_observed"] += 1
                legacy_pending.add(controller)
                counts["legacy_starts"] += 1
        return begin(e, key)

    def on_event(e, event, **kwargs):
        result = emit(e, event, **kwargs)
        if e is enemy and result:
            counts[event] += 1
            if event == "attack_complete":
                pending.discard(getattr(e, "animation_attack_occurrence", 0))
        return result

    pve.begin_attack_occurrence, pve.emit_combat_event = on_begin, on_event
    if replay_previous:
        # Reproduce the previous hit policy in memory. The old legacy visual
        # clock stopped on hurt; gameplay clocks continue in the PvE update.
        pve.request_boss_hurt = lambda e, duration: setattr(e, "hurt_t", duration)

        def previous_advance(e, dt):
            remaining = getattr(e, "hurt_t", 0.)
            if remaining <= 0 or sequences.current_sequence(e):
                return advance(e, dt)
            fields = ("boss_anim_attack_t", "boss_anim_impact_t",
                      "boss_anim_interrupted_t", "boss_phase_transition_t")
            clocks = {key: getattr(e, key, 0.) for key in fields}
            e.hurt_t = 0.
            advance(e, dt)
            e.hurt_t = remaining
            if e.enemy_type not in NEW_ENEMY_ANIMATIONS:
                for key, value in clocks.items():
                    setattr(e, key, value)
            boss_animation.set_animation_state(e, "hurt")
            return "hurt"

        pve.advance_boss_animation = previous_advance
    # Inspect the real renderer's selection without repeatedly decoding art.
    main._load_new_enemy_clip = lambda *_: [None]
    main.load_enemy_anim = lambda *_: [None]
    main._load_boss_art_frames = lambda *_: []
    try:
        dt = 1 / 30
        for tick in range(round(seconds / dt)):
            shots = {"none": 0, "normal": int(tick % 8 == 0), "high": 1,
                     "drone_multi": 3}[fire]
            for n in range(shots):
                combat.projectiles.append(pve.Projectile(
                    enemy.x, enemy.y, 0, 0, 1, (255, 0, 0), 3, speed=0,
                    is_drone=fire == "drone_multi" and n == 0))
            combat.update(dt, (100, 270), [])
            for controller in tuple(legacy_pending):
                if not legacy_running(enemy, controller):
                    counts["legacy_completed_observed"] += 1
                    legacy_pending.remove(controller)
            occurrence = getattr(enemy, "animation_attack_occurrence", 0)
            if sequences.current_sequence(enemy):
                pending.add(occurrence)
            if busy(enemy) or phase == 2:
                selected, _, _, _ = main._boss_animation_frames(enemy, kind)
                spec = NEW_ENEMY_ANIMATIONS.get(kind, {}).get("states", {}).get(selected)
                if busy(enemy) and selected in ("hurt", "phase2_hurt"):
                    counts["hurt_during_action_frames"] += 1
                if phase == 2 and kind in BOSS_PHASES and (not spec or spec.phase != 2):
                    counts["phase1_or_unknown_frames"] += 1
        current = getattr(enemy, "animation_attack_occurrence", 0)
        still_running = int(current in pending and bool(sequences.current_sequence(enemy)))
        counts["uncompleted_tracked"] = max(0, len(pending) - still_running)
        counts["in_flight"] = still_running
        counts["legacy_in_flight"] = len(legacy_pending)
        counts["damage_received"] = int(1e12 - enemy.hp)
        return dict(counts)
    finally:
        pve.begin_attack_occurrence, pve.emit_combat_event = begin, emit
        pve.request_boss_hurt, pve.advance_boss_animation = hurt, advance
        main._load_new_enemy_clip, main.load_enemy_anim, main._load_boss_art_frames = load, old_load, art


def main_cli():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replay-previous-hit-policy", action="store_true",
                        help="Replay the former visual hit policy in memory for legacy cycle counts")
    args = parser.parse_args()
    kinds = sorted(set(pve.BOSS_ATTACKS) | set(sequences.BOSS_SEQUENCES) | set(BOSS_PHASES))
    result = {}
    for kind in kinds:
        result[kind] = {}
        for phase in ((1, 2) if kind in BOSS_PHASES else (1,)):
            result[kind][str(phase)] = {fire: run_case(kind, phase, fire,
                                                      replay_previous=args.replay_previous_hit_policy)
                                       for fire in ("none", "normal", "high", "drone_multi")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Audited {len(result)} archetypes; wrote {args.output}")


if __name__ == "__main__":
    main_cli()
