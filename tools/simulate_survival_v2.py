"""Reproducible arena comparisons. Outputs only explicitly requested QA files."""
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
from skilltree_v2 import arsenal as a

PARTIAL = {"U1": 3, "U2": 3, "U3": 3, "U4": 2, "U5": 1, "U7": 1}
BUILDS = ("none", "A", "D", "B", "U", "AD", "AB", "AU", "DB", "DU", "BU")
PROFILES = ("early", "mid", "late")


def pairs():
    bases = {"U1": {}, "U2": {}, "U3": {}, "U4": {"U1": 2, "U2": 2},
        "U5": {"U1": 2, "U2": 2}, "U6": {"U1": 2, "U3": 2},
        "U7": {"U1": 3, "U2": 3, "U3": 2, "U4": 2},
        "U8": {"U1": 3, "U2": 3, "U3": 3, "U4": 2, "U5": 2},
        "U9": {"U1": 3, "U2": 3, "U3": 2, "U6": 2},
        "U10": {k:v for k,v in a.SURVIVAL_PRESETS[36].items() if k != "U10"}}
    for key, before in bases.items():
        after = dict(before, **{key: 1})
        a.validate_survival_build(before)
        a.validate_survival_build(after)
        yield key, before, after


def run(profile, build, scenario, hp_fraction=1., fps=60, ranks=None, limit=120., seed=1729):
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = profile
    arena.arsenal_enabled = arena.drone_enabled = arena.bastion_enabled = arena.survival_enabled = True
    arena.arsenal_ranks = dict(a.PRESETS[36]) if "A" in build else {}
    arena.drone_ranks = dict(a.DRONE_PRESETS[36]) if "D" in build else {}
    arena.bastion_ranks = dict(a.BASTION_PRESETS[36]) if "B" in build else {}
    arena.survival_ranks = a.validate_survival_build(ranks if ranks is not None else
                             a.SURVIVAL_PRESETS[36] if "U" in build else {})
    if build == "four90":
        arena.arsenal_ranks, arena.drone_ranks = dict(a.PRESETS[24]), dict(a.DRONE_PRESETS[24])
        arena.bastion_ranks, arena.survival_ranks = dict(a.BASTION_PRESETS[24]), dict(PARTIAL)
    if not arena._budget_ok("survival", arena.survival_ranks):
        raise ValueError("Illegal budget")
    arena.campaign, arena.stage = {"early": (1,5), "mid": (8,10), "late": (15,15)}[profile]
    if scenario in ("normal", "group"):
        arena.selected_kind = "normal"
        arena.selected_id = campaign_system.PLANETS[arena.campaign]["roster"][0]
        arena.enemy_count = 1 if scenario == "normal" else 4
    else:
        arena.selected_kind = "boss"
        if scenario == "modules":
            arena.campaign, arena.stage = 2, 10
        if scenario in ("phase", "beam", "heavy", "endurance"):
            arena.campaign, arena.stage = 2, 5
        arena.selected_id = pve.boss_cfg_for(arena.campaign, arena.stage)["type"]
    arena.reset()
    arena.spawn()
    c, boss = arena.combat, arena.combat.boss_ref
    c.player_hp = hp_fraction * c.max_player_hp
    c.repair_uses_left = 3
    initial = c.player_hp
    if scenario == "endurance" and boss:
        boss.hp = boss.max_hp = max(1e8, boss.max_hp*100)
    if scenario == "endurance":
        c.champ_skills = [{"key": "ingenieur", "heal_pct": .12, "cd": 25}]
        c.champ_cd = [0.]
    dt, next_pressure, tick = 1/fps, 3., 0
    beam_end = 0.
    with patch.object(pve.SFX, "play"):
        for frame in range(round(limit*fps)):
            t = frame*dt
            if c.shield_guard_cd <= 0:
                c.activate_shield_guard()
            if c.bastion_runtime.energy >= 1.5 and c.bastion_runtime.discharge_cd <= 0:
                c.activate_bastion_discharge()
            if arena.arsenal_ranks and c.arsenal_runtime.cooldown_left <= 0:
                c.activate_overdrive()
            if scenario == "modules" and boss and (not c.manual_module or c.manual_module.destroyed):
                module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                if module:
                    c.set_manual_module(boss, module)
                else:
                    c.manual_target = c.manual_module = None
            if scenario in ("beam", "heavy", "endurance") and boss and not pve.phase_locked(boss) and boss.hp > 0:
                if t + 1e-9 >= next_pressure:
                    if scenario == "heavy":
                        c._apply_player_damage(.25*c.max_player_hp, 100, 270, source=boss,
                            attack_id=("heavy", tick), event_id=("heavy", tick))
                    else:
                        beam_end = next_pressure + 3.
                    next_pressure += 8.
                    tick += 1
                if scenario != "heavy" and t < beam_end:
                    c._apply_player_damage(.035*c.max_player_hp*dt, 100, 270, continuous=True,
                        duration=dt, source=boss, attack_id=("beam", tick))
            if scenario == "endurance" and c.player_hp < .55*c.max_player_hp:
                if c.champ_cd[0] <= 0:
                    c.activate_champ_skill(0)
                elif c.repair_uses_left:
                    c.activate_repair_cell()
            c.update(dt, (100,270), [(155,270)])
            if c.player_hp <= 0 or c.stage_cleared:
                break
    seconds = (frame+1)*dt
    ar, d, b, u = c.arsenal_runtime.metrics, c.drone_runtime.metrics, c.bastion_runtime.metrics, c.survival_runtime.metrics
    return dict(profile=profile, build=build, scenario=scenario, hp_fraction=hp_fraction, fps=fps, seed=seed,
        result="win" if c.stage_cleared else "loss" if c.player_hp <= 0 else "timeout",
        seconds=round(seconds,4), hp_max=round(c.max_player_hp,3), hp_start=round(initial,3), hp_end=round(c.player_hp,3),
        main_dps=round(sum(ar[k] for k in ("main_damage","side_damage","arsenal_pierce_damage","arsenal_splash_damage"))/seconds,3),
        drone_dps=round((d["damage"]+d["strike_damage"])/seconds,3),
        bastion_dps=round((b["reflection_damage"]+b["discharge_damage"])/seconds,3),
        survival_dps=round((u["bridge_damage"]+u["pulse_damage"])/seconds,3),
        raw=round(u["incoming_raw"],3), hp_lost=round(u["hp_lost"],3), prevented=round(b["prevented"],3),
        shield_absorbed=round(b["absorbed"],3), barrier=round(b["barrier_absorbed"],3),
        requested=round(u["requested"],3), actual=round(u["actual"],3), excess=round(u["excess"],3),
        healing_per_s=round(u["actual"]/seconds,3), leech=round(u["leech_actual"],3),
        leech_discarded=round(u["leech_discarded"],3), stored=round(u["energy_stored"],4),
        paid=round(u["energy_paid"],4), overflow=round(u["energy_overflow"],4),
        discarded=round(u["energy_discarded"],4), bridge=round(u["bridge_damage"],3),
        pulse=round(u["pulse_damage"],3), rescues=u["rescues"], cascades=u["cascade_triggers"])


def jobs(mode):
    if mode == "matrix":
        for profile in PROFILES:
            for build in (*BUILDS, "four90"):
                for scenario in ("normal", "group", "boss", "modules", "phase"):
                    yield dict(profile=profile, build=build, scenario=scenario)
    elif mode == "stress":
        for profile in PROFILES:
            for scenario in ("beam", "heavy", "endurance"):
                for hp in (1., .6, .2):
                    yield dict(profile=profile, build="U", scenario=scenario, hp_fraction=hp,
                               limit=180. if scenario == "endurance" else 120.)
    elif mode == "fps":
        for fps in (30,60,144):
            for scenario in ("beam","heavy","endurance"):
                for hp in (1.,.2):
                    yield dict(profile="mid", build="BU", scenario=scenario, hp_fraction=hp, fps=fps, limit=60.)
    elif mode == "skills":
        for key,before,after in pairs():
            for state,ranks in (("before",before),("after",after)):
                for scenario in ("group","heavy"):
                    yield dict(profile="mid", build=key+"-"+state, scenario=scenario,
                               hp_fraction=.6, ranks=ranks)
    else:
        for sp,ranks in a.SURVIVAL_PRESETS.items():
            yield dict(profile="mid", build=str(sp)+"SP", scenario="group", hp_fraction=.6, ranks=ranks)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("matrix","stress","fps","skills","presets"), required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    work = list(jobs(args.mode))
    with args.output.open("x", encoding="utf-8", newline="") as out:
        writer = None
        for i, job in enumerate(work, 1):
            row = run(**job)
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            out.flush()
            if i % 25 == 0:
                print(f"{i}/{len(work)}", flush=True)
    print(f"{len(work)} Gefechte: {args.output}")
