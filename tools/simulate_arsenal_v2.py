"""Reproducible, save-free Arsenal tests through the arena's real PvE update.

The optional accuracy controls deliberately send selected salvos away from the
target. The recorded hit rates come from actual swept collisions.
"""
import argparse
import csv
import math
import os
import random
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import campaign_system
import pve_system as pve
from combat_test_arena import CombatTestArena
from skilltree_v2.arsenal import PRESETS

PROFILES = {"early": 1, "mid": 8, "late": 15}
SCENARIOS = ("normal", "group", "boss", "modules", "phase")


def run(profile, scenario, fps, accuracy=1.0, limit=120.0, seed=1729, ranks=None):
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_enabled = True
    arena.arsenal_equipment = profile
    arena.arsenal_ranks = dict(PRESETS[36] if ranks is None else ranks)
    arena.campaign = PROFILES[profile]
    arena.stage = 5 if profile == "early" else 10 if profile == "mid" else 15
    if scenario in ("normal", "group"):
        arena.selected_kind = "normal"
        arena.selected_id = campaign_system.PLANETS[arena.campaign]["roster"][0]
        arena.enemy_count = 1 if scenario == "normal" else 4
    else:
        arena.selected_kind = "boss"
        arena.enemy_count = 1
        if scenario == "modules":
            arena.campaign, arena.stage = 2, 10
        elif scenario == "phase" and profile == "early":
            arena.campaign, arena.stage = 2, 5
        cfg = pve.boss_cfg_for(arena.campaign, arena.stage)
        arena.selected_id = cfg["type"]
    arena.reset()
    arena.spawn()
    c = arena.combat
    runtime = c.arsenal_runtime
    initial_hp = c.player_hp
    boss = c.boss_ref
    phase_seen = False
    normal_base = c.cannon_dps()
    boss_base = c.cannon_dps(boss=True)
    drone_base = c.drone_dps()
    active_factor = (runtime.stats.interval() / runtime.stats.interval(True)
                     if runtime.stats.overdrive else 1.0)
    cycle_factor = 1.0 + 0.20 * (active_factor - 1.0)
    total_cycle = ((boss_base if boss else normal_base) * cycle_factor + drone_base) * (1 - (boss.dr if boss else 0))
    overdrive_seconds = 0.0
    fired = 0
    original_fire = c._fire_arsenal_salvo

    def fire(muzzle, targets, cx):
        nonlocal fired
        start = len(c.projectiles)
        original_fire(muzzle, targets, cx)
        fired += 1
        # Deterministic dispersion for controlled miss scenarios.
        if accuracy < 1 and (int(fired * accuracy) == int((fired - 1) * accuracy)):
            for shot in c.projectiles[start:]:
                shot.vx, shot.vy = 0.0, -1.0

    dt = 1.0 / fps
    elapsed = 0.0
    with patch.object(pve.SFX, "play"), patch.object(c, "_fire_arsenal_salvo", side_effect=fire):
        for frame in range(round(limit * fps)):
            if runtime.stats.overdrive and runtime.cooldown_left <= 0 and c._arsenal_targets(155):
                c.activate_overdrive()
            if scenario == "modules" and boss:
                current = c.manual_module
                if current is None or current.destroyed or not current.attackable:
                    module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                    if module:
                        c.set_manual_module(boss, module)
                    else:
                        c.manual_target, c.manual_module = None, None
            if runtime.active_left > 0:
                overdrive_seconds += dt
            c.update(dt, (100, 270), [(155, 270)])
            elapsed = (frame + 1) * dt
            if boss and boss.boss_phase >= 2:
                phase_seen = True
            if c.player_hp <= 0 or c.stage_cleared:
                break
    m = runtime.metrics
    ar = c.arena_metrics
    seconds = max(dt, elapsed)
    main = m["main_damage"] + m["side_damage"]
    secondary = m["arsenal_pierce_damage"] + m["arsenal_splash_damage"]
    return {
        "profile": profile, "scenario": scenario, "campaign": arena.campaign,
        "stage": arena.stage, "enemy": arena.selected_id, "fps": fps,
        "aim_control": accuracy, "seed": seed,
        "result": "win" if c.stage_cleared else "loss" if c.player_hp <= 0 else "timeout",
        "seconds": round(elapsed, 4), "phase2_seen": int(phase_seen),
        "player_hp_start": round(initial_hp, 2), "player_hp_end": round(c.player_hp, 2),
        "theory_main_dps_normal": round(normal_base, 3),
        "theory_main_dps_boss": round(boss_base, 3),
        "theory_main_dps_normal_cycle": round(normal_base * cycle_factor, 3),
        "theory_main_dps_boss_cycle": round(boss_base * cycle_factor, 3),
        "theory_drone_dps": round(drone_base, 3),
        "theory_total_cycle_vs_base_dr": round(total_cycle, 3),
        "overdrive_seconds": round(overdrive_seconds, 3),
        "measured_direct_dps": round(main / seconds, 3),
        "measured_main_dps": round((main + secondary) / seconds, 3),
        "measured_all_dps": round((main + secondary + ar["drone_damage"]) / seconds, 3),
        "salvos_per_s": round(m["salvos"] / seconds, 4),
        "projectiles_per_s": round((m["main_fired"] + m["side_fired"]) / seconds, 4),
        "main_fired": m["main_fired"], "main_hits": m["main_hits"],
        "main_hit_pct": round(100 * m["main_hits"] / max(1, m["main_fired"]), 2),
        "side_fired": m["side_fired"], "side_hits": m["side_hits"],
        "side_hit_pct": round(100 * m["side_hits"] / max(1, m["side_fired"]), 2),
        "pierce_damage": round(m["arsenal_pierce_damage"], 2),
        "splash_damage": round(m["arsenal_splash_damage"], 2),
        "critical_salvos": m["critical_salvos"], "critical_hits": m["critical_hits"],
        "cadence_salvos": m["cadence_salvos"],
        "modules_destroyed": c.modules_destroyed,
    }


# Each pair differs by exactly one purchased skill rank. All prerequisites
# remain in place so the comparison uses legal builds.
def skill_pairs():
    bases = {
        "A1": {}, "A2": {}, "A3": {},
        "A4": {"A1": 2, "A2": 2},
        "A5": {"A1": 2, "A2": 2},
        "A6": {"A1": 2, "A3": 2},
        "A7": {"A1": 2, "A2": 2, "A3": 2, "A4": 2, "A5": 1},
        "A8": {"A1": 2, "A2": 2, "A3": 2, "A4": 1, "A5": 2},
        "A9": {"A1": 2, "A2": 2, "A3": 2, "A4": 1, "A6": 2},
        "A10": {k: v for k, v in PRESETS[30].items() if k != "A10"},
    }
    for skill, before in bases.items():
        yield skill, before, dict(before, **{skill: 1})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=float, default=120)
    parser.add_argument("--quick", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--skill-matrix", action="store_true")
    mode.add_argument("--preset-matrix", action="store_true")
    args = parser.parse_args()
    cases = [(p, s, fps, 1.0) for p in PROFILES for s in SCENARIOS for fps in (30, 60, 144)]
    cases += [(p, s, 60, q) for p in PROFILES for s in ("group", "phase") for q in (.8, .5)]
    if args.quick:
        cases = [("early", "normal", 60, 1.0), ("mid", "modules", 60, .8),
                 ("late", "phase", 60, 1.0)]
    jobs = [(None, p, s, fps, q, None) for p, s, fps, q in cases]
    if args.skill_matrix:
        jobs = [(f"{skill}-{state}", "mid", scenario, 60, 1.0, ranks)
                for skill, before, after in skill_pairs()
                for state, ranks in (("before", before), ("after", after))
                for scenario in ("group", "boss")]
    if args.preset_matrix:
        jobs = [(f"{sp}SP", profile, scenario, 60, 1.0, ranks)
                for sp, ranks in PRESETS.items() for profile in PROFILES
                for scenario in ("group", "boss")]
    stream = args.output.open("x", encoding="utf-8", newline="") if args.output else sys.stdout
    try:
        writer = None
        for i, (label, profile, scenario, fps, accuracy, ranks) in enumerate(jobs, 1):
            row = run(profile, scenario, fps, accuracy, args.limit, ranks=ranks)
            if args.skill_matrix or args.preset_matrix:
                row = {"build": label, **row}
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            stream.flush()
            print(f"{i}/{len(jobs)} {label or "full"} {profile} {scenario} {fps} {accuracy}: {row['result']} {row['seconds']}s",
                  file=sys.stderr, flush=True)
    finally:
        if args.output:
            stream.close()


if __name__ == "__main__":
    main()
