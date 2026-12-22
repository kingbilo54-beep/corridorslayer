"""Reproducible, disposable PvE simulations for Drohnenkommando v2.

No saves are loaded. The interception scenario additionally injects explicitly
labelled eligible and ineligible test projectiles. All hits use the PvE path.
"""
import argparse
import csv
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
from skilltree_v2 import arsenal


PROFILES = ("early", "mid", "late")
BUILDS = ("none", "arsenal", "drones", "both")
SCENARIOS = ("normal", "group", "boss", "modules", "phase", "intercept", "switch")


def run(profile, build, scenario, fps=60, hangar=None, drone_ranks=None, limit=60, seed=1729):
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = profile
    arena.arsenal_enabled = build in ("arsenal", "both")
    arena.drone_enabled = True  # D0 gives the same stat baseline for all four builds.
    arena.arsenal_ranks = dict(arsenal.PRESETS[36]) if arena.arsenal_enabled else {}
    arena.drone_ranks = dict(arsenal.DRONE_PRESETS[36] if drone_ranks is None else drone_ranks
                             ) if build in ("drones", "both") else {}
    arena.campaign = {"early": 1, "mid": 8, "late": 15}[profile]
    arena.stage = {"early": 5, "mid": 10, "late": 15}[profile]
    if scenario in ("normal", "group", "intercept", "switch"):
        arena.selected_kind = "normal"
        arena.selected_id = campaign_system.PLANETS[arena.campaign]["roster"][0]
        arena.enemy_count = 1 if scenario == "normal" else 4
    else:
        arena.selected_kind = "boss"
        if scenario == "modules":
            arena.campaign, arena.stage = 2, 10
        elif scenario == "phase" and profile == "early":
            arena.campaign, arena.stage = 2, 5
        arena.selected_id = pve.boss_cfg_for(arena.campaign, arena.stage)["type"]
    arena.reset()
    arena.spawn()
    c = arena.combat
    if hangar is not None:
        from dataclasses import replace
        load = replace(arena._arsenal_loadout(), hangar=hangar)
        c.enable_arsenal(arena.arsenal_ranks, load, drone_ranks=arena.drone_ranks)
    f = c.drone_runtime
    boss = c.boss_ref
    initial_hp = c.player_hp
    theoretical_main = c.cannon_dps(boss=bool(boss))
    theoretical_drone = c.drone_dps()
    phase2 = False
    next_inject = 1.0
    next_switch = .05 if scenario == "switch" else 0.0
    if scenario == "boss" or scenario == "modules" or scenario == "phase":
        if f.stats.rank(5):
            f.toggle_formation()
    dt = 1 / fps
    with patch.object(pve.SFX, "play"):
        for frame in range(round(limit * fps)):
            t = frame * dt
            if arena.arsenal_enabled and c.arsenal_runtime.cooldown_left <= 0:
                c.activate_overdrive()
            if scenario in ("switch", "intercept") and t >= next_switch and f.stats.rank(5):
                c.toggle_fleet_formation()
                next_switch += 4.0 if scenario == "switch" else 3.5
            if scenario == "intercept" and t >= next_inject:
                for eligible, y in ((True, 270), (False, 270)):
                    c.projectiles.append(pve.Projectile(235, y, -1, 0, 20, (255, 70, 90), 4,
                        speed=220, kind="enemy", interceptable=eligible))
                next_inject += 3.0
            if scenario == "modules" and boss:
                module = c.manual_module
                if module is None or module.destroyed or not module.attackable:
                    module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                    if module:
                        c.set_manual_module(boss, module)
                    else:
                        c.manual_target = c.manual_module = None
            c.update(dt, (100, 270), [(155, 270)])
            phase2 |= bool(boss and boss.boss_phase >= 2)
            if c.player_hp <= 0 or c.stage_cleared:
                break
    seconds = (frame + 1) * dt
    m, ar = f.metrics, c.arena_metrics
    a = c.arsenal_runtime.metrics
    main_fired = a["main_fired"] + a["side_fired"]
    main_hits = a["main_hits"] + a["side_hits"]
    return {
        "profile": profile, "build": build, "scenario": scenario, "fps": fps,
        "hangar": c.hangar_level, "drones": f.active_count, "fleet_capacity": f.stats.count, "seed": seed,
        "result": "win" if c.stage_cleared else "loss" if c.player_hp <= 0 else "timeout",
        "seconds": round(seconds, 4), "phase2": int(phase2),
        "hp_start": round(initial_hp, 2), "hp_end": round(c.player_hp, 2),
        "theory_main_dps": round(theoretical_main, 3), "theory_drone_direct_dps": round(theoretical_drone, 3),
        "strike_max_dps": round(.70 * f.stats.reference_dps / 8, 3) if f.stats.rank(10) else 0,
        "actual_main_dps": round((a["main_damage"] + a["side_damage"] +
                                  a["arsenal_pierce_damage"] + a["arsenal_splash_damage"]) / seconds, 3),
        "actual_drone_dps": round((m["damage"] + m["strike_damage"]) / seconds, 3),
        "drone_shots": m["shots"], "drone_hits": m["hits"],
        "drone_hit_pct": round(100 * m["hits"] / max(1, m["shots"]), 2),
        "shots_per_s_by_drone": ";".join(f"{m[f'shots_{i}']/seconds:.3f}" for i in range(f.stats.count)),
        "intercepts": m["intercepts"], "prevented_raw": round(m["prevented_raw"], 2),
        "prevented_effective_estimate": round(m["prevented_effective_estimate"], 2),
        "sync_salvos": m["sync_salvos"], "strike_triggers": m["strike_triggers"],
        "strike_hits": m["strike_hits"], "strike_damage": round(m["strike_damage"], 2),
        "main_salvos": a["salvos"], "main_fired": main_fired, "main_hits": main_hits,
        "main_hit_pct": round(100 * main_hits / max(1, main_fired), 2),
        "module_damage": round(ar["module_damage"], 2),
    }


def skill_pairs():
    bases = {
        "D1": {}, "D2": {}, "D3": {}, "D4": {"D1": 2, "D2": 2},
        "D5": {"D1": 2, "D2": 2}, "D6": {"D1": 1, "D2": 2, "D3": 2},
        "D7": {"D1": 2, "D2": 2, "D3": 3, "D4": 2, "D5": 1},
        "D8": {"D1": 2, "D2": 2, "D3": 2, "D4": 1, "D5": 2, "D6": 1},
        "D9": {"D1": 2, "D2": 2, "D3": 2, "D4": 2, "D5": 2, "D6": 2},
        "D10": dict(arsenal.DRONE_PRESETS[30]),
    }
    for skill, before in bases.items():
        after = dict(before, **{skill: 1})
        arsenal.validate_drone_build(before)
        arsenal.validate_drone_build(after)
        yield skill, before, after


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("matrix", "skills", "hangars", "presets"), default="matrix")
    parser.add_argument("--limit", type=float, default=60)
    parser.add_argument("--replace-qa-output", action="store_true")
    args = parser.parse_args()
    if args.output.exists() and not args.replace_qa_output:
        raise FileExistsError(args.output)
    if args.mode == "matrix":
        jobs = [(p, b, s, fps, None, None, "") for p in PROFILES for b in BUILDS
                for s in SCENARIOS for fps in (30, 60, 144)]
    elif args.mode == "skills":
        jobs = [("mid", "drones", s, 60, None, ranks, f"{skill}-{state}")
                for skill, before, after in skill_pairs() for state, ranks in
                (("before", before), ("after", after)) for s in ("group", "boss")]
    elif args.mode == "hangars":
        jobs = [("mid", "both", "group", fps, h, None, "") for h in (1, 2, 4, 7, 15)
                for fps in (30, 60, 144)]
    else:
        jobs = [("mid", "drones", "group", 60, None, r, f"{sp}SP")
                for sp, r in arsenal.DRONE_PRESETS.items()]
    rows = []
    for p, b, s, fps, h, ranks, label in jobs:
        row = run(p, b, s, fps, h, ranks, args.limit)
        row["case"] = label
        rows.append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w" if args.replace_qa_output else "x", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} Gefechte: {args.output}")


if __name__ == "__main__":
    main()
