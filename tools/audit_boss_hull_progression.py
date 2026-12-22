"""Compare fixed boss curves in the real PvE update loop using disposable builds.

No saves are loaded. The previous curve is replayed from the frozen baseline data.
"""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from itertools import product
import json
import os
from pathlib import Path
import random
from statistics import median
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import boss_progression as curve
import pve_system as pve
import rpg_config as cfg
from hull_progression import maximum_hp
from module_system import module_upgrade_cost
from upgrade_unlocks import HULL_GATES, MODULE_GATES
from tools.audit_boss_damage_curve import source
from tools.audit_enemy_damage_balance import defend
from tools.build_boss_hull_progression import make_combat

SAMPLES = ((2, 10, 0), (1, 15, 0), (5, 10, 0), (8, 15, 0), (12, 5, 0),
           (15, 15, 0), (1, 15, 1), (15, 15, 5), (12, 5, 10), (15, 15, 15),
           (15, 15, 20), (15, 15, 25), (15, 15, 30), (15, 15, 40))
DT = 1 / 30


def late_variants(sector=15, stage=15):
    """Reallocate four modules within three levels, using the same credit budget."""
    base = curve.reference(sector, stage)[5]
    keys = ("kanonen", "antrieb", "schild", "huelle")
    completed = (sector - 1) * 15 + stage - 1
    minimum = {key: 1 for key in keys}
    for level in range(2, base["ship"] + 1):
        for key, required in HULL_GATES[level].modules:
            if key in minimum:
                minimum[key] = max(minimum[key], required)
    costs = {key: {level: sum(module_upgrade_cost(key, i) for i in range(1, level))
                   for level in range(1, (27 if key == "huelle" else 15) + 1)} for key in keys}
    budget = sum(costs[key][base[key]] for key in keys)
    combat = make_combat(base, sector, stage)
    main, drone = combat.cannon_dps(boss=True), combat.drone_dps()
    base_cannon = cfg.cannon_base_damage(base["kanonen"], pve.PLAYER_DATA["base_cannon_damage"],
                                        pve.PLAYER_DATA["cannon_dmg_mult"])
    base_drive = cfg.drive_fire_rate_multiplier(base["antrieb"])
    hp_pct = cfg.player_level_bonuses(base["player"])["hp_pct"]
    candidates = []
    ranges = [range(max(minimum[key], base[key] - 3), min(max(costs[key]), base[key] + 3) + 1)
              for key in keys]
    for values in product(*ranges):
        levels = dict(zip(keys, values))
        legal = True
        for key, level in levels.items():
            if level < 2:
                continue
            gate = MODULE_GATES[min(level, 15)]
            if (base["player"] < gate.player or completed < gate.stages
                    or sector - 1 < gate.sectors):
                legal = False
        cost = sum(costs[key][levels[key]] for key in keys)
        if not legal or cost > budget:
            continue
        cannon = cfg.cannon_base_damage(levels["kanonen"], pve.PLAYER_DATA["base_cannon_damage"],
                                        pve.PLAYER_DATA["cannon_dmg_mult"]) / base_cannon
        dps = cannon * (main * cfg.drive_fire_rate_multiplier(levels["antrieb"]) / base_drive + drone)
        ehp = maximum_hp(base["ship"], levels["huelle"], hp_pct) / (
            1 - min(.45, .03 * (levels["schild"] - 1)))
        candidates.append((dps, ehp, cost, levels))
    offensive = max(candidates, key=lambda x: (x[0], x[1]))
    base_dps = main + drone
    defensive = max((x for x in candidates if x[0] >= base_dps * .75),
                    key=lambda x: (x[1], x[0]))
    return {name: ({**base, **chosen[3]}, chosen[2], budget)
            for name, chosen in (("offensive", offensive), ("defensive", defensive))}


def previous_stats(stage, sector=1, ng_plus=0):
    row = curve.ENCOUNTERS.get(f"{sector}/{stage}")
    if row is None:
        return None
    hp, damage = row["previous"]
    config = pve.boss_cfg_for(sector, stage)
    reward = round(config["reward"] * pve.campaign_reward_mult(sector))
    ng = max(0, int(ng_plus))
    return (hp * cfg.ng_hp_mult(ng),
            round(int(damage) * cfg.ng_dmg_mult(ng)) if ng else damage,
            round(reward * cfg.ng_reward_mult(ng)) if ng else reward)


def measure(sector, stage, ng, version, seed, levels=None, limit=600):
    ref = curve.reference(sector, stage, ng)
    levels = levels or ref[5]
    random.seed(seed)
    combat = make_combat(levels, sector, stage)
    combat.ng_plus = ng
    initial_hp, dr = combat.max_player_hp, combat.mod("dr_pct", 0.)
    incoming, outgoing = defaultdict(list), defaultdict(float)
    original_in, original_out = combat._apply_player_damage, combat._apply_enemy_damage
    tick = 0

    def hit(raw, x, y, **kwargs):
        enemy = combat.boss_ref
        name = source(sys._getframe(1), enemy) if enemy else "unknown"
        phase = getattr(enemy, "boss_phase", 1) if enemy else 1
        attack_id = kwargs.get("attack_id")
        occurrence = (attack_id[1] if isinstance(attack_id, tuple) and len(attack_id) > 1
                      else getattr(enemy, "animation_attack_occurrence", 0))
        before = combat.player_hp
        result = original_in(raw, x, y, **kwargs)
        incoming[phase, name].append((tick * DT, float(raw), max(0., before - combat.player_hp),
                                     bool(kwargs.get("continuous", False)), occurrence))
        return result

    def deal(enemy, raw, source="cannon", module=None):
        before = module.hp if module is not None else enemy.hp
        applied = original_out(enemy, raw, source, module)
        if enemy.is_boss:
            outgoing[source] += min(max(0., before), max(0., applied))
        return applied

    combat._apply_player_damage, combat._apply_enemy_damage = hit, deal
    with ExitStack() as stack:
        if version == "before":
            stack.enter_context(patch.object(pve, "boss_stats_for_stage", side_effect=previous_stats))
            old_base = curve.ENCOUNTERS[f"{sector}/{stage}"]["previous"][1]
            old_fx = (old_base / pve.boss_cfg_for(sector, stage)["damage"] * 1.25
                      * cfg.ng_dmg_mult(ng))
            stack.enter_context(patch.object(combat, "_boss_fx_dmg", return_value=old_fx))
        combat._spawn_single_enemy()
        enemy = combat.boss_ref
        if version == "before":
            enemy.damage = round(int(old_base) * cfg.ng_dmg_mult(ng)) if ng else int(old_base)
        combat.spawn_queue = 0
        combat.spawn_timer = 100000
        for tick in range(round(limit / DT)):
            defend(combat, enemy)
            combat.update(DT, center=(100, 270), cannon_positions=[(130, 270)])
            if combat.is_defeated or combat.stage_cleared:
                break
    seconds = (tick + 1) * DT
    attacks = []
    for (phase, name), hits in sorted(incoming.items()):
        exposures = []
        totals = defaultdict(lambda: [0., 0.])
        for t, raw, loss, continuous, occurrence in hits:
            totals[occurrence][0] += raw
            totals[occurrence][1] += loss
            if continuous and exposures and exposures[-1][3] and t - exposures[-1][0] <= .12:
                old_t, old_raw, old_loss, _ = exposures[-1]
                exposures[-1] = (t, old_raw + raw, old_loss + loss, True)
            else:
                exposures.append((t, raw, loss, continuous))
        attacks.append(dict(phase=phase, attack=name, contacts=len(exposures),
                            median_hp_loss=round(median(x[2] for x in exposures), 2),
                            max_hp_loss=round(max(x[2] for x in exposures), 2),
                            attack_occurrences=len(totals),
                            median_raw_attack=round(median(x[0] for x in totals.values()), 2),
                            max_raw_attack=round(max(x[0] for x in totals.values()), 2),
                            median_attack_hp_loss=round(median(x[1] for x in totals.values()), 2),
                            max_attack_hp_loss=round(max(x[1] for x in totals.values()), 2),
                            raw=round(sum(x[1] for x in exposures), 2),
                            hp_loss=round(sum(x[2] for x in exposures), 2)))
    stats = (previous_stats(stage, sector, ng) if version == "before" else
             pve.boss_stats_for_stage(stage, sector, ng))
    return dict(sector=sector, stage=stage, ng=ng, version=version, seed=seed, build=levels,
                reference_hp=round(initial_hp, 2), shield_dr=round(dr, 4),
                theoretical_dps=round(combat.total_dps(pve.boss_cfg_for(sector, stage)["dr"]), 2),
                phase1_hp=round(stats[0], 2), base_damage=round(stats[1], 2),
                seconds=round(seconds, 2), won=bool(combat.stage_cleared),
                lost=bool(combat.is_defeated), remaining_hp=round(combat.player_hp, 2),
                remaining_pct=round(100 * combat.player_hp / initial_hp, 2),
                hp_loss=round(sum(a["hp_loss"] for a in attacks), 2),
                outgoing={k: round(v, 2) for k, v in outgoing.items()}, attacks=attacks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=[821, 822, 823])
    parser.add_argument("--limit", type=float, default=600)
    parser.add_argument("--refresh-before", action="store_true",
                        help="Refresh baseline rows in an existing output, retaining measured new rows")
    parser.add_argument("--refresh-ng", action="store_true",
                        help="Refresh NG+ rows while retaining unchanged NG+0 measurements")
    parser.add_argument("--repeat-finale", action="store_true",
                        help="Also test every NG grade with the first seed and its repeat-finale build")
    args = parser.parse_args()
    if args.refresh_before and args.refresh_ng:
        parser.error("Choose only one refresh mode.")
    existing = (json.loads(args.out.read_text(encoding="utf-8"))
                if args.refresh_before or args.refresh_ng else [])
    rows = ([row for row in existing if row["version"] != "before"] if args.refresh_before
            else [row for row in existing if row["ng"] == 0] if args.refresh_ng else [])
    for sector, stage, ng in SAMPLES:
        if args.refresh_ng and ng == 0:
            continue
        for seed in args.seeds:
            for version in (("before",) if args.refresh_before else ("before", "after")):
                rows.append(measure(sector, stage, ng, version, seed, limit=args.limit))
        print(f"{sector}/{stage} NG+{ng} measured", flush=True)
    if not args.refresh_before:
        if not args.refresh_ng:
            for name, (levels, cost, budget) in late_variants().items():
                for seed in args.seeds:
                    row = measure(15, 15, 0, "after", seed, levels, args.limit)
                    row.update(variant=name, module_cost=cost, comparison_budget=budget)
                    rows.append(row)
            late_build = curve.reference(15, 15)[5]
            for seed in args.seeds:
                row = measure(1, 5, 0, "after", seed, late_build, args.limit)
                row["variant"] = "late_ship_revisiting_1_5"
                rows.append(row)
        projection = json.loads((ROOT / "reports/hull_progression_projection.json").read_text(encoding="utf-8"))
        projected = projection["benchmark"]
        levels = dict(player=projected["player"], ship=projected["ship"], **projected["modules"])
        for ng in (1, 15):
            for seed in args.seeds:
                row = measure(15, 15, ng, "after", seed, levels, args.limit)
                row["variant"] = f"projected_long_term_hull_at_ng{ng}"
                rows.append(row)
        first_clear = curve.reference(15, 15, 1)[5]
        for seed in args.seeds:
            row = measure(15, 15, 15, "after", seed, first_clear, args.limit)
            row["variant"] = "first_clear_without_upgrades_at_ng15"
            rows.append(row)
    if args.repeat_finale:
        for ng in range(1, curve.MAX_REFERENCE_NG + 1):
            row = measure(15, 15, ng, "after", args.seeds[0], limit=args.limit)
            row["variant"] = "repeat_finale_sweep"
            rows.append(row)
            print(f"Repeat finale NG+{ng} {'won' if row['won'] else 'failed'}", flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
