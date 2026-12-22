"""Reproducible, disposable BAL-02/04/05 measurements. Never loads player saves."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import json
import os
from pathlib import Path
import random
from statistics import median
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import campaign_system as campaign
import hull_progression as hull
import pve_system as pve
import rpg_config as cfg
from module_system import FortressModules, module_upgrade_cost
from upgrade_unlocks import HULL_GATES, MODULE_GATES, campaign_progress
from tools.audit_boss_damage_curve import source
from tools.audit_enemy_damage_balance import defend
from tools.build_boss_hull_progression import make_combat
from tools.simulate_campaign_reachability import simulate

KEYS = ("kanonen", "antrieb", "huelle", "schild", "reaktor", "hangar")
SAMPLES = ((1, 15), (3, 15), (6, 15), (10, 15), (12, 5), (15, 15))
DT = 1 / 30


def snapshot(m):
    stages, sectors = campaign_progress(m)
    return dict(player=m.rpg_ref.progress.level, ship=m.ship_hull_level,
                modules={k: v.level for k, v in m.modules.items()},
                credits=m.credits, cores=m.data_cores, stages=stages, sectors=sectors,
                next_sector=m.highest_campaign, next_stage=m.highest_stage, ng=m.ng_plus)


def campaign_profiles(seed):
    from types import SimpleNamespace
    from rpg_progression import PlayerProgress
    first = FortressModules(persistence_enabled=False)
    first.rpg_ref = SimpleNamespace(progress=PlayerProgress())
    profiles = {1: snapshot(first)}
    holder = {}
    original = FortressModules.upgrade_ship

    def buy_ship(m):
        price = original(m)
        profiles[m.ship_hull_level] = snapshot(m)
        holder["modules"] = m
        return price

    with patch.object(FortressModules, "upgrade_ship", buy_ship), \
         patch("quest_system.day_key", return_value="2026-12-16"), \
         patch("quest_system.week_key", return_value="2026-W51"):
        result = simulate(seed=seed, sectors=15, minutes=1800, guard=True, policy="combat")
    if result["completed"] != 225:
        raise RuntimeError(f"Campaign stopped at {result['next_sector']}/{result['next_stage']}")
    m = holder["modules"]
    player = m.rpg_ref.progress
    m.ng_plus = 1  # The first finale unlocks NG+1 in the game.
    repeats = []
    while m.ship_hull_level < 12 and len(repeats) < 250:
        # Buy only the upgrades required for the next hull. Every purchase uses
        # the same quote and payment path as the game.
        while m.ship_hull_level < 12:
            gate = HULL_GATES[m.ship_hull_level + 1]
            missing = [(k, n) for k, n in gate.modules if m.get(k).level < n]
            if missing:
                k, _ = missing[0]
                q = m.upgrade_quote("module", k)
                if not q or not q.ready:
                    break
                m.upgrade(k)
            else:
                q = m.upgrade_quote("ship")
                if not q or not q.ready:
                    break
                buy_ship(m)
        if m.ship_hull_level == 12:
            break
        from tools.simulate_upgrade_unlocks import build_combat
        random.seed(seed + m.ng_plus)
        combat = build_combat(m, player, 15, 15)
        combat.ng_plus = m.ng_plus
        combat.ship_collision_level = m.ship_hull_level
        t = 0
        while t < 1800 / DT:
            if combat.boss_ref and combat.shield_guard_cd <= 0:
                defend(combat, combat.boss_ref)
            combat.update(DT, (120, 270), [(150, 270)])
            t += 1
            if combat.stage_cleared or combat.is_defeated:
                break
        won = combat.stage_cleared and not combat.is_defeated
        repeats.append(dict(ng=m.ng_plus, won=won, seconds=round(t * DT, 2)))
        if not won:
            raise RuntimeError(f"Repeat finale failed at NG+{m.ng_plus}")
        m.complete_stage(15, 15, combat.get_result()["credits_earned"], persist=False)
        m.data_cores += combat.data_cores_earned
        ups, _ = player.add_xp(cfg.campaign_xp(15, True))
        m.data_cores += ups * cfg.LEVEL_REWARD_CORES
        m.ng_plus += 1
    if len(profiles) != 12:
        raise RuntimeError(f"Only {len(profiles)} hull levels reached")
    summary = {k: result[k] for k in ("seed", "completed", "minutes", "losses", "repeats")}
    summary["repeat_finales"] = repeats
    return profiles, result, summary


def level_dict(p):
    return dict(player=p["player"], ship=p["ship"], **p["modules"])


def legal_level(key, level, p):
    if level <= 1:
        return True
    gate = MODULE_GATES.get(min(level, 15))
    return bool(gate and p["player"] >= gate.player and p["stages"] >= gate.stages
                and p["sectors"] >= gate.sectors)


def score(levels):
    """Fast, zero-skill v2 scores, checked against the real combat resolver."""
    common = (1 + .03 * (levels["ship"] - 1)
              + cfg.player_level_bonuses(levels["player"])["dmg_pct"])
    crit = 1 + min(.65, .02 * (levels["reaktor"] - 1))
    cannon = (cfg.cannon_base_damage(levels["kanonen"], 0, 0) * common * crit
              * cfg.drive_fire_rate_multiplier(levels["antrieb"]))
    cannon /= float(pve.PLAYER_DATA.get("base_fire_rate", .8)) * pve.BAL_PLAYER_RATE
    n = cfg.hangar_drone_count(levels["hangar"])
    drone = (.5 * cfg.support_cannon_base_damage(levels["kanonen"],
              float(pve.PLAYER_DATA.get("base_cannon_damage", 12)),
              float(pve.PLAYER_DATA.get("cannon_dmg_mult", 1.2))) * common * crit
              * cfg.hangar_damage_multiplier(levels["hangar"])
              * (1 + .06 * (levels["reaktor"] - 1))
              * sum(1 / (1.15 + .18 * (i % 3)) for i in range(n)))
    hp = hull.maximum_hp(levels["ship"], levels["huelle"],
                         cfg.player_level_bonuses(levels["player"])["hp_pct"])
    reduction = min(.45, .03 * (levels["schild"] - 1))
    return cannon + drone, hp / (1 - reduction)


def variant(p, mode):
    base = level_dict(p)
    if mode == "regular":
        return base
    levels = dict(base)
    minimum = {k: 1 for k in KEYS}
    for ship in range(2, p["ship"] + 1):
        for key, n in HULL_GATES[ship].modules:
            if key in minimum:
                minimum[key] = max(minimum[key], n)
    # Keep one role-relevant upgrade of the regular build as a viability floor.
    protect = ("kanonen", "antrieb") if mode == "defensive" else ("huelle", "schild")
    for key in protect:
        minimum[key] = max(minimum[key], base[key] - 1)
    costs = {k: [0] + [sum(module_upgrade_cost(k, i) for i in range(1, n))
                            for n in range(1, max(base[k] + 8, 28 if k == "huelle" else 16))]
             for k in KEYS}
    budget = sum(costs[k][base[k]] for k in KEYS)
    levels.update(minimum)
    spent = sum(costs[k][levels[k]] for k in KEYS)
    if spent > budget:
        raise ValueError("Role floors exceed the regular budget")
    index = 0 if mode == "offensive" else 1
    while True:
        current = score(levels)[index]
        choices = []
        for key in KEYS:
            n = levels[key] + 1
            maximum = hull.ARMOR_MAX_LEVEL if key == "huelle" else min(15, base[key] + 8)
            if n > maximum or not legal_level(key, n, p):
                continue
            price = costs[key][n] - costs[key][n - 1]
            if spent + price > budget:
                continue
            levels[key] = n
            gain = score(levels)[index] - current
            levels[key] -= 1
            choices.append((gain / price, key, price))
        if not choices or max(choices)[0] <= 0:
            break
        _, key, price = max(choices)
        levels[key] += 1
        spent += price
    assert spent <= budget and all(legal_level(k, levels[k], p) for k in KEYS)
    return levels


def metrics(levels, sector=15, stage=15):
    combat = make_combat(levels, sector, stage)
    dps, ehp = score(levels)
    assert abs(dps - combat.cannon_dps() - combat.drone_dps()) < max(1e-6, dps * 1e-8)
    return dict(hp=round(combat.max_player_hp, 1), hit=round(combat.cannon_damage, 2),
                cannon_dps=round(combat.cannon_dps(), 2), drone_dps=round(combat.drone_dps(), 2),
                total_dps=round(dps, 2), reduction=round(combat.mod("dr_pct"), 4),
                ehp=round(ehp, 1))


def fight(levels, sector, stage, seed, active):
    random.seed(seed)
    combat = make_combat(levels, sector, stage)
    max_hp = combat.max_player_hp
    incoming, outgoing = defaultdict(list), defaultdict(float)
    occurrences = defaultdict(lambda: [0., 0.])
    original_hit, original_deal = combat._apply_player_damage, combat._apply_enemy_damage
    enemy = None
    def hit(raw, x, y, **kwargs):
        caller = sys._getframe(1)
        name = source(caller, enemy) if enemy else "unknown"
        phase = getattr(enemy, "boss_phase", 1)
        before = combat.player_hp
        value = original_hit(raw, x, y, **kwargs)
        loss = max(0., before - combat.player_hp)
        label = f"P{phase}:{name}"
        incoming[label].append((float(raw), loss))
        attack_id = kwargs.get("attack_id")
        occurrence = (attack_id[1] if isinstance(attack_id, tuple) and len(attack_id) > 1
                      else getattr(enemy, "animation_attack_occurrence", None))
        if occurrence is not None:
            total = occurrences[(label, occurrence)]
            total[0] += float(raw)
            total[1] += loss
        return value
    def deal(target, raw, source="cannon", module=None):
        before = module.hp if module is not None else target.hp
        value = original_deal(target, raw, source, module)
        outgoing[source] += min(max(0., before), max(0., value))
        return value
    combat._apply_player_damage, combat._apply_enemy_damage = hit, deal
    for tick in range(round(600 / DT)):
        enemy = combat.boss_ref or enemy
        if active and enemy and combat.shield_guard_cd <= 0:
            defend(combat, enemy)
        combat.update(DT, (100, 270), [(130, 270)])
        if combat.stage_cleared or combat.is_defeated:
            break
    attacks = {k: dict(events=len(v), raw_median=round(median(x[0] for x in v), 2),
                       hp_loss_median=round(median(x[1] for x in v), 2),
                       raw_max=round(max(x[0] for x in v), 2),
                       hp_loss_max=round(max(x[1] for x in v), 2)) for k, v in incoming.items()}
    attack_totals = {}
    for label in sorted({k for k, _ in occurrences}):
        values = [v for (k, _), v in occurrences.items() if k == label]
        attack_totals[label] = dict(occurrences=len(values),
            raw_median=round(median(v[0] for v in values), 2),
            hp_loss_median=round(median(v[1] for v in values), 2),
            raw_max=round(max(v[0] for v in values), 2),
            hp_loss_max=round(max(v[1] for v in values), 2))
    return dict(seed=seed, active_guard=active, won=bool(combat.stage_cleared),
                lost=bool(combat.is_defeated), seconds=round((tick + 1) * DT, 2),
                hp_pct=round(100 * combat.player_hp / max_hp, 2),
                starts=getattr(enemy, "animation_attack_occurrence", 0),
                damage_events=sum(len(v) for v in incoming.values()), attacks=attacks,
                attack_totals=attack_totals,
                outgoing={k: round(v, 1) for k, v in outgoing.items()})



def followup(hulls, attempts):
    # Compare the first arrival with the actual winning finale loadout.
    winning = next(a for a in reversed(attempts) if a["sector"] == 15
                   and a["stage"] == 15 and not a["repeat"] and a["won"])
    load = winning["loadout"]
    finale = dict(player=load["player"], ship=load["ship"], **load["modules"])
    late = hulls["12"]["builds"]["regular"]["levels"]
    result = {}
    for label, levels, sector, stage in (
            ("final_winning", finale, 15, 15), ("backtrack_r12", late, 1, 15)):
        result[label] = dict(levels=levels, sector=sector, stage=stage,
            metrics=metrics(levels, sector, stage),
            runs=[fight(levels, sector, stage, seed, guard)
                  for seed in (821, 822, 823) for guard in (False, True)])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1901)
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts/BAL020405_measurements.json")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as data, \
         patch.dict(os.environ, {"CS_DATA_DIR": ""}):
        # Set the data path before constructing any game objects.
        os.environ["CS_DATA_DIR"] = data
        profiles, result, summary = campaign_profiles(args.seed)
        rows = {}
        for level, p in sorted(profiles.items()):
            rows[level] = {"progress": p, "builds": {}}
            for mode in ("regular", "defensive", "offensive"):
                values = variant(p, mode)
                rows[level]["builds"][mode] = dict(levels=values, **metrics(values))
        fights = []
        for sector, stage in SAMPLES:
            attempt = next(a for a in result["attempts"] if a["sector"] == sector
                           and a["stage"] == stage and not a["repeat"])
            load = attempt["loadout"]
            p = dict(player=load["player"], ship=load["ship"], modules=load["modules"],
                     stages=(sector - 1) * 15 + stage - 1, sectors=sector - 1)
            kind = campaign.boss_type_for(sector, stage)
            stats = pve.encounter_stats_for_stage(stage, sector)
            phase = pve.BOSS_PHASES.get(kind)
            entry = dict(sector=sector, stage=stage, boss=kind, phase1_hp=stats[0],
                         phase2_hp=stats[0] * phase.phase2_hp_multiplier if phase else None,
                         base_damage=stats[1], builds={})
            for mode in ("regular", "defensive", "offensive"):
                levels = variant(p, mode)
                runs = [fight(levels, sector, stage, seed, guard)
                        for seed in (821, 822, 823) for guard in (False, True)]
                entry["builds"][mode] = dict(levels=levels, metrics=metrics(levels, sector, stage), runs=runs)
            fights.append(entry)
            print(f"Measured {sector}/{stage}", flush=True)
        args.out.with_name(f"BAL020405_campaign_seed{args.seed}.json").write_text(
            json.dumps(result, indent=2), encoding="utf-8")
        args.out.write_text(json.dumps(dict(campaign=summary, hulls=rows, fights=fights,
                                       followup=followup(rows, result["attempts"])),
                                       indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
