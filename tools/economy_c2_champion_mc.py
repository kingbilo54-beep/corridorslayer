"""Champion MC using measured 14-day PvE budgets and explicit 60-day projections."""
import argparse
import csv
import json
from math import ceil
from pathlib import Path
import sys
from random import Random

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.champion_v2_final_review import trial
from tools.economy_progression_model import NAMES
from tools.economy_progression_review import EXTRA_C
from upgrade_unlocks import HULL_GATES
import rpg_config as cfg

RARITIES = ("R", "E", "E", "L", "L", "L")
TARGETS = ((30,35),(35,45),(35,45),(45,60),(45,60),(45,60))


def amount(values, currency):
    return sum(v for k,v in values.items() if k.endswith(":"+currency))


def percentile(values, p):
    ordered = sorted(61 if x is None else x for x in values)
    value = ordered[max(0, ceil(p*len(ordered))-1)]
    return ">60" if value > 60 else str(value)


def triplet(values):
    return "/".join(percentile(values, p) for p in (.1,.5,.9))


def mission_xp_ng(fights, expected):
    """Reconstruct NG+ mission XP from the recorded wins and repeat flags."""
    seen=set()
    total=ng=0
    for fight in fights:
        if not fight["won"]:
            continue
        key=(fight["sector"],fight["stage"])
        xp=cfg.campaign_xp(fight["stage"],key in seen)
        seen.add(key)
        total+=xp
        if fight["ng"]>0:
            ng+=xp
    if total!=expected:
        raise ValueError(f"Missions-EXP weichen ab {total} != {expected}")
    return ng


def projection(row, reference):
    """Reserve remaining one-time costs. Extrapolate only observed NG+ rates."""
    days = row["days"]
    end = row["first"]["campaign_complete"]["day"]
    if not 0 < end < days:
        raise ValueError("An abgeschlossener erster Durchlauf wird benötigt")
    ng = row["phase_earned"]["NG+"]
    total = row["earned"]
    core_total = amount(total, "cores")
    ng_cores = amount(ng, "cores")
    xp_total = total.get("mission:xp", 0)
    ng_xp = mission_xp_ng(row["fights"], xp_total)
    spent = amount(row["spent"], "cores")
    hull = row["final"]["hull"]
    hull_reserve = sum(HULL_GATES[i].cores + EXTRA_C.get(i,0)
                       for i in range(hull+1, 13))
    other_reserve = sum(max(0, reference["spent"].get(k+":cores",0)
                              - row["spent"].get(k+":cores",0))
                        for k in ("room","research","craft"))
    reserve = hull_reserve + other_reserve
    rate_c = ng_cores / (days-end)
    rate_x = ng_xp / (days-end)
    safe, xp, unique = [], [], []
    old_xp = old_unique = 0
    for day in range(1,61):
        t = min(day, days)
        before = min(1., t/end)
        after = max(0., t-end)/(days-end)
        gross = (core_total-ng_cores)*before + ng_cores*after
        cumulative_xp = (xp_total-ng_xp)*before + ng_xp*after
        if day > days:
            gross += (day-days)*rate_c
            cumulative_xp += (day-days)*rate_x
        # Reserve all measured purchases and the estimated remaining one-off
        # costs before spending anything on optional summons.
        available = max(0, int(gross-spent-reserve))
        safe.append(available)
        current_xp = round(cumulative_xp)
        xp.append(current_xp-old_xp)
        old_xp = current_xp
        current_unique = min(225, round(225*day/end))
        unique.append(current_unique-old_unique)
        old_unique = current_unique
    return dict(safe=safe, xp=xp, unique=unique, eligible=[0]*60,
                reserve=reserve, ng_core_rate=rate_c)


def evaluate(rows, trials, xp80, share=1.):
    if {r["seed"] for r in rows} != {1901,1902,1903}:
        raise ValueError("Drei Seeds erforderlich")
    result = []
    for i, name in enumerate(NAMES):
        runs = []
        for row in rows:
            p = row["projection"]
            p = dict(p, safe=[int(x*share) for x in p["safe"]])
            rng = Random(row["seed"]*100000 + i*1000)
            runs.extend(trial(rng,p,"B","milestones",RARITIES[i],xp80)
                        for _ in range(trials))
        lo, hi = TARGETS[i]
        complete = [r[3] for r in runs]
        result.append(dict(name=name, first=triplet([r[0] for r in runs]),
            stars=triplet([r[1] for r in runs]), complete=triplet(complete),
            within_pct=round(100*sum(v is not None and lo<=v<=hi for v in complete)/len(runs),2),
            by60_pct=round(100*sum(v is not None for v in complete)/len(runs),2)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=500)
    args = parser.parse_args()
    reports = ROOT/"reports"
    rows = json.loads((reports/"ECON_C2_VERIFIED_PVE.json").read_text(encoding="utf-8"))
    refs = json.loads((reports/"CHM08_CORE_PVE.json").read_text(encoding="utf-8"))
    xp80 = json.loads((reports/"CHM08_FINAL_MODEL.json").read_text(encoding="utf-8"))["xp80"]
    for row in rows:
        ref = next(r for r in refs if r["seed"]==row["seed"] and r["strategy"]==row["strategy"])
        row["projection"] = projection(row, ref)
        if row["mode"] == "final":
            row["mode"] = "tuned"
    results = [(mode,strategy,share,result)
        for mode in ("before","tuned")
        for strategy in ("offense","defense","balanced")
        for share in (1.,.1)
        for result in evaluate([r for r in rows if r["mode"]==mode and r["strategy"]==strategy],
                               args.trials,xp80,share)]
    with (reports/"ECON_C2_CHAMPION_MC.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=("mode","strategy","budget_share","name","first",
                                           "stars","complete","within_pct","by60_pct"))
        writer.writeheader()
        writer.writerows(dict(mode=m,strategy=s,budget_share=b,**r) for m,s,b,r in results)
    print(f"{len(rows)} PvE-Verläufe, {len(results)*3*args.trials} Champion-Modellläufe")


if __name__ == "__main__":
    main()
