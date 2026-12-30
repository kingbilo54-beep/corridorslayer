"""Paired, in-memory PvE series for TEC-11. No persistent profile is opened."""
from contextlib import ExitStack
from pathlib import Path
import random
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.tec11_compare import MAX, builds, champions, variant
from tools.probe_mod01_concept import controls
import endless_combat as ec
import endless_system as es
import mode_series as series
import expedition_system as exp
import pve_system as pve

SEED = 1901
DT = 1 / 30


def act(c):
    boss = c.boss_ref
    if boss:
        target = c._hangar_module(boss) if boss.boss_modules else None
        if target and target is not c.manual_module and c._in_player_range(boss):
            c.set_manual_module(boss, target)
        mantis, dread = boss.mantis_state, boss.dreadmaw_state
        c.main_fire_enabled = not ((mantis and mantis.stage in ("prepare", "hold")) or
                                    (dread and dread.action == "absorb" and dread.stage in ("prepare", "active")))
        if boss.boss_sequence_key == "centaur_charge" and boss.boss_attack_phase == "fire":
            c.activate_shield_guard()
    controls(c)
    if c.enemies:
        champions(c)


def fight(c, director):
    director.start(c)
    director.remember_resources(c)
    for frame in range(180 * 30):
        with director.random_scope():
            if frame % 3 == 0:
                act(c)
            c.update(DT, (120., 270.), [(150., 270.)])
        if c.stage_cleared or c.is_defeated or getattr(director, "integrity", 1) <= 0:
            break
    return (frame + 1) * DT, c.stage_cleared and not c.is_defeated


def clear(c):
    c.set_manual_target(None)
    c.main_fire_enabled = True
    c.projectiles.clear()
    c.boss_bombs.clear()
    c.boss_spikes.clear()
    c.boss_active_beams.clear()


def endless(c, start, count):
    ledger = es.empty()
    ledger["highest_wave"] = start - 1
    run = es.begin(ledger, 15, 0, 0, "standard", 15, 0, "probe")
    run.update(next_wave=start, seed=SEED)
    lowest = 100.
    elapsed = 0.
    for _ in range(count):
        run["at_checkpoint"] = False
        director = ec.Director(run)
        seconds, won = fight(c, director)
        elapsed += seconds
        lowest = min(lowest, 100*c.player_hp/c.max_player_hp)
        metrics = director.result(c)
        metrics.update(sources=dict(director.sources), abilities=dict(director.abilities))
        director.stop(c)
        if not won:
            break
        _, boss = es.complete_wave(ledger, run, seconds, metrics)
        if boss:
            es.bank(ledger, run, int(elapsed))
            c._heal_player(.05*c.max_player_hp, "checkpoint")
            for key in ("repair", "defense", "command"):
                if key in ec.supply_choices(c, run):
                    ec.apply_supply(c, run, key)
                    break
        clear(c)
    stats = run["stats"]
    return (run["next_wave"]-1, round(elapsed, 2), round(lowest, 2), round(100*c.player_hp/c.max_player_hp, 2),
            stats.get("credits", 0), stats.get("cores", 0), round(stats["damage"]),
            round(stats["healing"]), {k: round(v) for k,v in stats.get("sources", {}).items()})


def finite(c, mode):
    ledger = series.empty()
    route, grade = (2, 3) if mode is series.rush else (1, 1)
    for i in range(route):
        ledger["clears"][series.record_key(mode, i, 0)] = 1
    for i in range(grade):
        ledger["clears"][series.record_key(mode, route, i)] = 1
    run = series.begin(ledger, mode, route, grade, set(range(1, 16)), "probe", {}, 0.)
    count = len(mode.ROUTES[route][4])
    for i in range(1, count+1):
        run.update(position=i, state="fight")
        director = series.Director(run)
        seconds, won = fight(c, director)
        row = director.result_row(c, won)
        director.stop(c)
        run["elapsed"] += seconds
        run["fights"].append(row)
        if not won:
            break
        run["seals"] += int(row["seal"])
        run["kept"] += int(row["seal"])
        run["state"] = "choice"
        if i % 2 == 0 or i == count:
            series.bank(ledger, run, int(run["elapsed"]), i == count)
        clear(c)
    rows = run["fights"]
    return (sum(r["won"] for r in rows), round(run["elapsed"], 2), round(100*c.player_hp/c.max_player_hp, 2),
            run["seals"], round(100*sum(r["loss"] for r in rows), 2), run["credits"], run["cores"],
            rows[-1]["integrity"])


def expedition(c):
    ledger = exp.empty()
    ledger["serial"] = SEED-1
    plan = exp.begin(ledger, 15, 0, 4, 0, 15, exp.reward_base(15))
    route = exp.ExpeditionRun(plan, plan["base"], 1.)
    elapsed = 0.
    for stage in exp.STAGES:
        choice = route.start_node(2)
        c.stage_id = stage
        c.stage_cleared = False
        c.spawn_queue = pve.stage_enemy_count(stage) + exp.RISK_GROUPS[choice.risk]
        c.spawn_timer = .1
        for frame in range(180*30):
            if not c.stage_cleared:
                if frame % 3 == 0:
                    act(c)
                route.random_call(c.update, DT, (120., 270.), [(150., 270.)])
            elapsed += DT
            route.advance(DT, c)
            if route.anomaly_target and route.anomaly_target.hp > 0:
                c.set_manual_target(route.anomaly_target)
            if c.is_defeated:
                break
            if c.stage_cleared and route.objective_done():
                route.finish_node(c)
                clear(c)
                break
        if c.is_defeated or route.current:
            break
    return (len(route.completed), round(elapsed, 2), round(100*c.player_hp/c.max_player_hp, 2),
            route.reward()[:2] if route.done else None)


def measure(curve, tree, fn, *args):
    with ExitStack() as stack:
        variant(stack, curve)
        stack.enter_context(patch.dict(builds.GEAR, r12=MAX))
        random.seed(SEED)
        c = builds.configure(tree, "r12")
        c.campaign_id = 15
        c.ng_plus = 0
        c.v2_radar_level = MAX.radar
        return fn(c, *args)


if __name__ == "__main__":
    for curve in "ABC":
        for tree in ("A", "B"):
            print("Rush", curve, tree, measure(curve, tree, finite, series.rush), flush=True)
            print("Endless", curve, tree, measure(curve, tree, endless, 91, 20), flush=True)
        for mode in (series.defense, series.anomalies):
            print(mode.KEY, curve, measure(curve, "A", finite, mode), flush=True)
        print("Expedition", curve, measure(curve, "A", expedition), flush=True)
