"""Reproducible, disposable PvE arena and economy measurements for Logistics."""
import argparse
import csv
import itertools
import os
import random
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix="cs_logistics_sim_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import campaign_system
import idle_economy
import pve_system as pve
import rpg_config as cfg
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal as a
from skilltree_v2.logistics import LOGISTICS_PRESETS, LogisticsStats, LogisticsEconomy

TREES = {"A": ("arsenal", a.PRESETS), "D": ("drone", a.DRONE_PRESETS),
         "B": ("bastion", a.BASTION_PRESETS), "U": ("survival", a.SURVIVAL_PRESETS),
         "K": ("commander", a.COMMANDER_PRESETS), "L": ("logistics", LOGISTICS_PRESETS)}
BUILDS = ["none", *TREES, *("".join(p) for p in itertools.combinations(TREES, 2))]
PROFILES = {"early": (1, 5), "mid": (8, 10), "late": (15, 15)}


def configure(build, profile, scenario, ranks=None, champions="none"):
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = profile
    arena.campaign, arena.stage = PROFILES[profile]
    arena.logistics_enabled = True  # Also makes the unskilled control use identical v2 equipment.
    arena.logistics_auto = True
    arena.commander_champions = champions
    for key, (attr, presets) in TREES.items():
        setattr(arena, attr + "_enabled", key in build or key == "L")
        setattr(arena, attr + "_ranks", dict(presets[36]) if key in build else {})
    if ranks is not None:
        arena.logistics_ranks = dict(ranks)
    if champions != "none":
        arena.commander_enabled = True
    if scenario in ("normal", "group", "economy"):
        arena.selected_kind = "normal"
        arena.stage = 8 if scenario == "economy" else 3
        arena.selected_id = campaign_system.PLANETS[arena.campaign]["roster"][0]
        arena.enemy_count = 1 if scenario != "group" else 5
    else:
        arena.selected_kind = "boss"
        if scenario == "modules":
            arena.campaign, arena.stage = 2, 10
        if scenario == "phase":
            arena.campaign, arena.stage = 2, 5
        arena.selected_id = pve.boss_cfg_for(arena.campaign, arena.stage)["type"]
    arena.reset()
    arena.spawn()
    return arena


def inputs(c):
    ar, b, k = c.arsenal_runtime, c.bastion_runtime, c.commander_runtime
    if ar.stats.overdrive and ar.cooldown_left <= 0:
        c.activate_overdrive()
    if b and b.energy >= 1.5 and b.discharge_cd <= 0:
        c.activate_bastion_discharge()
    if c.shield_guard_cd <= 0 and c.player_hp < .75*c.max_player_hp:
        c.activate_shield_guard()
    if k and k.stats.rank(7) and c.emp_cd <= 0:
        target = next((e for e in c._commander_targets() if c._commander_can_interrupt(e)), None)
        if target:
            c.activate_emp(target)
    if c.survival_runtime and c.repair_uses_left and c.player_hp < .5*c.max_player_hp:
        c.activate_repair_cell()
    for i, skill in enumerate(c.champ_skills):
        if c.champ_cd[i] <= 0 and (skill["key"] != "ingenieur" or c.player_hp < .7*c.max_player_hp):
            c.activate_champ_skill(i)


def fight(build, profile, scenario, fps=30, limit=60, seed=1729, ranks=None, label="", champions="none"):
    random.seed(seed)
    arena = configure(build, profile, scenario, ranks, champions)
    arena.logistics_rng.seed(seed + 100000)
    arena.logistics_base_rng.seed(seed + 200000)
    c, dt = arena.combat, 1/fps
    c.is_repeat = True
    with patch.object(pve.SFX, "play"):
        for frame in range(round(limit*fps)):
            inputs(c)
            c.update(dt, (100, 270), [(155, 270)])
            if c.player_hp <= 0 or c.stage_cleared:
                break
    seconds = (frame+1)*dt
    m, l = c.arena_metrics, c.logistics_runtime.metrics
    stats = c.logistics_runtime.stats
    baseline, credit = stats.credits(1000, 9)
    d = c.drone_runtime.metrics if c.drone_runtime else {}
    return dict(build=build, profile=profile, scenario=scenario, fps=fps, seed=seed, label=label, champions=champions,
                result="win" if c.stage_cleared else "loss" if c.player_hp <= 0 else "timeout",
                seconds=round(seconds, 3), hp=round(c.player_hp, 2), hp_max=round(c.max_player_hp, 2),
                main_dps=round(m["cannon_damage"]/seconds, 3),
                drone_dps=round((m["drone_damage"]+m["drone_strike_damage"])/seconds, 3),
                champion_dps=round(m["champion_damage"]/seconds, 3),
                logistics_dps=round(l["damage"]/seconds, 3),
                bastion_dps=round(sum(v for k, v in (c.bastion_runtime.metrics.items()
                    if c.bastion_runtime else ()) if k.endswith("_damage"))/seconds, 3),
                survival_dps=round(sum(v for k, v in (c.survival_runtime.metrics.items()
                    if c.survival_runtime else ()) if k.endswith("_damage"))/seconds, 3),
                commander_dps=round(m["commander_damage"]/seconds, 3),
                charges_gained=l["charges_gained"], charges_spent=l["charges_spent"],
                charges_coalesced=l["charges_coalesced"],
                charges_discarded=l["charges_discarded"], healing=round(l["healing"], 3),
                supply_activations=l["supply_activations"], salvage_windows=l["salvage_windows"],
                supply_seconds=round(l["supply_seconds"], 3),
                reference_credit_bonus=round(credit-baseline, 3), passive_multiplier=stats.passive_rate(),
                module_price_10000=stats.price(10000), repair_bonus_at_5=round(stats.repair_bonus(11.5), 3),
                total_damage=round(m["damage_dealt"], 3), damage_taken=round(m["damage_taken"], 3))


def economy(build, seed, mode, count=50, duration=300, profile="mid", fps=30):
    random.seed(seed)
    arena = configure(build, profile, "economy")
    arena.logistics_rng.seed(seed+100000)
    arena.logistics_base_rng.seed(seed+200000)
    c, dt = arena.combat, 1/fps
    c.is_repeat = True
    c.invulnerable = True  # Isolate income from deaths; combat matrix uses normal damage.
    c.enemies.clear()
    c.spawn_queue = 0
    next_spawn, spawned = 0., 0
    with patch.object(pve.SFX, "play"):
        for frame in range(round(1800*fps)):
            now = frame*dt
            if now + 1e-9 >= next_spawn:
                state = random.getstate()
                random.seed(seed+10000+spawned)
                c._spawn_single_enemy()
                random.setstate(state)
                spawned += 1
                next_spawn += 2.5
            c.stage_cleared = False
            inputs(c)
            c.update(dt, (100, 270), [(155, 270)])
            if ((mode == "kills" and c.economy_metrics["eligible_kills"] >= count)
                    or (mode == "time" and now+dt >= duration)):
                break
    seconds = (frame+1)*dt
    m = c.economy_metrics
    wallet = LogisticsEconomy(c.logistics_runtime.stats, int(m["kill_credits"]))
    listed, price = wallet.quote("kanonen", arena._arsenal_loadout().cannon)
    return dict(build=build, seed=seed, mode=mode, profile=profile, seconds=round(seconds, 3),
                kills=int(m["eligible_kills"]), credits=int(m["kill_credits"]),
                baseline_credits=int(m["baseline_kill_credits"]), base_cores=int(m["base_cores"]),
                radar_cores=int(m["radar_cores"]), bonus_cores=int(m["bonus_cores"]),
                credits_per_min=round(m["kill_credits"]*60/seconds, 3),
                cores_per_hour=round(m["total_cores"]*3600/seconds, 3),
                listed_price=listed, next_price=price,
                minutes_to_price_from_zero=round(price/(m["kill_credits"]*60/seconds), 3)
                if m["kill_credits"] else "")


def skill_cases():
    prereq = {1: {}, 2: {}, 3: {}, 4: {"L1": 2, "L2": 2},
              5: {"L1": 2, "L2": 2}, 6: {"L1": 2, "L3": 2}}
    for n in range(1, 11):
        key = f"L{n}"
        before = dict(prereq.get(n, LOGISTICS_PRESETS[36]))
        before.pop(key, None)
        before.pop("L10", None)
        after = dict(before)
        after[key] = LOGISTICS_PRESETS[36][key]
        from skilltree_v2.logistics import validate_logistics_build
        validate_logistics_build(before)
        validate_logistics_build(after)
        for label, ranks in (("before", before), ("after", after)):
            yield (fight, dict(build="L", profile="mid", scenario="phase", ranks=ranks,
                               label=f"{key}-{label}", limit=35))


def idle_rows():
    for profile, radar, hull, player in (("early", 1, 1, 1), ("mid", 5, 6, 30), ("late", 15, 12, 60)):
        for sp, ng in itertools.product((0, 6, 12, 24, 30, 36), (0, 1)):
            s = LogisticsStats.resolve(LOGISTICS_PRESETS[sp], 100)
            for hours in (1, 2, 4, 8, 12, 24):
                # Use the same nominal and cap for each skill allocation.
                sector, stage = PROFILES[profile]
                nominal = pve.idle_nominal_reward(stage, hull, campaign_id=sector) * cfg.ng_reward_mult(ng)
                cap = pve.stage_nominal_reward(stage, hull, campaign_id=sector) * cfg.ng_reward_mult(ng)
                power = min(cfg.IDLE_POWER_MAX_MULT, max(.1, 1 + cfg.player_level_bonuses(player)["dmg_pct"])
                            ** cfg.IDLE_POWER_MULT_EXP)
                state = idle_economy.initial_state(100)
                baseline = idle_economy.initial_state(100)
                credits, cores = s.passive(state, 100, 100+hours*3600, nominal,
                                           power=power, cap_nominal=cap)
                b, _ = idle_economy.advance(baseline, 100, 100+hours*3600, nominal,
                                            power=power, cap_nominal=cap)
                yield dict(profile=profile, radar=radar, ng=ng, sp=sp, hours=hours, nominal=nominal,
                           power=power, credits=credits, baseline=b, cores=cores,
                           paid_hours=round(state["paid_seconds"]/3600, 3),
                           credit_cap=state["credit_cap"])


def price_rows():
    for key in CombatTestArena.LOGISTICS_MODULES:
        for level in range(1, 15):
            for sp in (0, 30, 36):
                stats = LogisticsStats.resolve(LOGISTICS_PRESETS[sp], 100)
                listed, final = LogisticsEconomy(stats).quote(key, level)
                yield dict(module=key, from_level=level, to_level=level+1, sp=sp,
                           listed=listed, price=final, saved=listed-final)


def run_task(task):
    fn, kwargs = task
    return fn(**kwargs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("matrix", "fps", "skills", "economy", "idle", "prices", "champions"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--replace", action="store_true", help="Replace a previous measurement output")
    args = parser.parse_args()
    if args.mode == "matrix":
        jobs = [(fight, dict(build=b, profile=p, scenario=s))
                for b, p, s in itertools.product(BUILDS, PROFILES, ("normal", "group", "boss", "modules", "phase"))]
    elif args.mode == "fps":
        jobs = [(fight, dict(build=b, profile="mid", scenario="phase", fps=fps))
                for b, fps in itertools.product(("none", "L", "AL", "DL", "BL", "UL", "KL"), (30, 60, 144))]
    elif args.mode == "skills":
        jobs = list(skill_cases())
    elif args.mode == "economy":
        jobs = [(economy, dict(build=b, seed=seed, mode=mode))
                for b, seed, mode in itertools.product(("none", "A", "L", "AL"),
                                                      (101, 202, 303, 404, 505), ("kills", "time"))]
    elif args.mode == "champions":
        jobs = [(fight, dict(build=b, profile="mid", scenario=s, champions="all"))
                for b, s in itertools.product(("none", "L", "AL", "DL", "BL", "UL", "KL"),
                                              ("group", "phase"))]
    else:
        jobs = []
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w" if args.replace else "x", encoding="utf-8", newline="") as out:
        rows = idle_rows() if args.mode == "idle" else price_rows() if args.mode == "prices" else (
            ProcessPoolExecutor(max_workers=min(4, args.workers)).map(run_task, jobs, chunksize=2)
            if args.workers > 1 else map(run_task, jobs))
        writer = None
        for row in rows:
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=row.keys())
                writer.writeheader()
            writer.writerow(row)
            out.flush()
    _data.cleanup()


if __name__ == "__main__":
    main()
