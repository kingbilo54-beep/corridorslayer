"""Isolated Champion V2 decision model. Never reads or writes game saves."""
import argparse
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.economy_v3_champion_model import profile
from tools.champion_v2_final_review import binom
from tools.champion_v2_revision import TARGETS

NAMES = ("ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris")
RARITY = ("R", "E", "E", "L", "L", "L")
TEAM = (1, 2, 3, 4, 5)  # Lunara captain; five distinct identities
PACK = {"R": (0.16, 4), "E": (0.055, 2), "L": (0.15, 5)}
FULL = {"R": 0.01, "E": 0.05, "L": 0.01}
MILE = {"R": 6, "E": 7, "L": 10}
MARKS = (15, 45, 75, 120, 180)
XP_ITEM = 240
HORIZON = 180


def load_profiles():
    rows = json.loads((ROOT / "reports/ECON_V3_FINAL_PVE.json").read_text(encoding="utf-8"))
    refs = json.loads((ROOT / "reports/ECON_C2_VERIFIED_PVE.json").read_text(encoding="utf-8"))
    profiles = []
    for row in rows:
        ref = next(r for r in refs if (r["seed"], r["strategy"], r["mode"]) ==
                   (row["seed"], row["strategy"], "tuned"))
        p, _ = profile(row, ref)
        # Extrapolate the last seven modeled days beyond day 60.
        ds = round((p["safe"][-1] - p["safe"][-8]) / 7)
        dx = round(sum(p["xp"][-7:]) / 7)
        for _ in range(60, HORIZON):
            p["safe"].append(max(0, p["safe"][-1] + ds))
            p["xp"].append(dx)
            p["unique"].append(0)
        profiles.append(p)
    return profiles


def thresholds(profiles):
    """Linear interpolation between target-day median shared XP plus expected items."""
    anchors = [(0, 1, 0)]
    for day, level in TARGETS:
        values = []
        for p in profiles:
            pulls = (int(p["safe"][day-1] * .5) // 36) * 10
            pity = pulls // 70
            values.append(sum(p["xp"][:day]) / 5 + (pulls-pity)*.35*XP_ITEM/5)
        anchors.append((day, level, round(median(values))))
    xp = [0] * 81
    for (_, a, x), (_, b, y) in zip(anchors, anchors[1:]):
        for level in range(a, b+1):
            xp[level] = round(x + (y-x)*(level-a)/(b-a))
    return xp, anchors


def draw(rng, count, previous):
    """One joint categorical draw; fixed pity replaces every 70th roll."""
    pity = (previous+count)//70 - previous//70
    remaining = count-pity
    probability = 1.0
    shards = [0]*6
    for i, rarity in enumerate(RARITY):
        population = RARITY.count(rarity)
        p = FULL[rarity]/population
        n = binom(rng, remaining, p/probability)
        shards[i] += 30*n
        remaining -= n
        probability -= p
        p = PACK[rarity][0]/population
        n = binom(rng, remaining, p/probability)
        shards[i] += PACK[rarity][1]*n
        remaining -= n
        probability -= p
    items = binom(rng, remaining, .35/probability)
    # Both pity outcomes give 30 shards of one uniformly chosen legend.
    for _ in range(pity):
        shards[rng.choice((3, 4, 5))] += 30
    return shards, items


def trial(rng, p, xp80):
    shards, team_shards = [0]*6, [0]*6
    shared_xp, item_xp, team_xp = 0., [0.]*6, [0.]*6
    deployed_xp, hybrid_xp = [0.]*6, [0.]*6
    draws = spent = unique = 0
    first, complete = [None]*6, [None]*6
    deployed_complete, hybrid_complete = [None]*6, [None]*6
    team_complete = None
    for day in range(1, HORIZON+1):
        count = max(0, (int(p["safe"][day-1]*.5)-spent)//36)*10
        spent += count//10*36
        gained, items = draw(rng, count, draws)
        draws += count
        daily_xp = p["xp"][day-1]/5
        previous_shared = shared_xp
        shared_xp += daily_xp
        for i in range(6):
            shards[i] += gained[i]
            team_shards[i] += gained[i]
            # Individual scenarios each assume one fifth of the same item pool.
            item_xp[i] += binom(rng, items, .2)*XP_ITEM
        # The real team shares the one item pool; allocate to least developed.
        for _ in range(items):
            i = min(TEAM, key=lambda k: (team_xp[k], k))
            team_xp[i] += XP_ITEM
        for i in range(6):
            if first[i] is None and shards[i] >= 30:
                first[i] = day
        new_unique = p["unique"][day-1]
        for mark in MARKS:
            if unique < mark <= unique+new_unique:
                # Individual counterfactuals each select that identity.
                for i in range(6):
                    shards[i] += MILE[RARITY[i]]
                    if first[i] is None and shards[i] >= 30:
                        first[i] = day
                # One reward only for the team. Prefer largest remaining deficit.
                i = min(TEAM, key=lambda k: (team_shards[k], -MILE[RARITY[k]], k))
                team_shards[i] += MILE[RARITY[i]]
        unique += new_unique
        for i in range(6):
            if complete[i] is None and shards[i] >= 180 and shared_xp+item_xp[i] >= xp80:
                complete[i] = day
            if first[i] is not None:
                # Deployment comparison assumes 50% duty after acquisition.
                deployed_xp[i] += .5*daily_xp
                if first[i] == day:
                    hybrid_xp[i] = .8*previous_shared
                hybrid_xp[i] += .5*daily_xp
                if deployed_complete[i] is None and shards[i] >= 180 and deployed_xp[i]+item_xp[i] >= xp80:
                    deployed_complete[i] = day
                if hybrid_complete[i] is None and shards[i] >= 180 and hybrid_xp[i]+item_xp[i] >= xp80:
                    hybrid_complete[i] = day
        if team_complete is None and all(team_shards[i] >= 180 and
                shared_xp+team_xp[i] >= xp80 for i in TEAM):
            team_complete = day
        if all(x is not None for x in hybrid_complete) and team_complete is not None:
            break
    return first, complete, team_complete, deployed_complete, hybrid_complete


def quantiles(values):
    ordered = sorted(HORIZON+1 if x is None else x for x in values)
    def at(q):
        x = ordered[max(0, __import__("math").ceil(q*len(ordered))-1)]
        return f">{HORIZON}" if x > HORIZON else x
    return {"p10": at(.1), "median": at(.5), "p90": at(.9),
            "censored": sum(x is None for x in values), "n": len(values)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=300)
    parser.add_argument("--out", type=Path, default=ROOT/"reports/CHM_V2_FINAL_MODEL.json")
    args = parser.parse_args()
    profiles = load_profiles()
    xp, anchors = thresholds(profiles)
    runs = []
    for j, p in enumerate(profiles):
        rng = Random(91000+j)
        runs.extend(trial(rng, p, xp[80]) for _ in range(args.trials))
    out = {"note": "V3 projected budgets; 50% voluntary, 10-packs only. Individual milestones are counterfactual; team spends each once.",
           "horizon": HORIZON, "trials_per_profile": args.trials, "anchors": anchors,
           "xp_thresholds": xp[1:], "team": [NAMES[i] for i in TEAM],
           "individual": {name: {"first": quantiles([r[0][i] for r in runs]),
                                  "complete": quantiles([r[1][i] for r in runs])}
                          for i, name in enumerate(NAMES)},
           "xp_modes_duty_50": {name: {
               "shared": quantiles([r[1][i] for r in runs]),
               "deployed": quantiles([r[3][i] for r in runs]),
               "hybrid": quantiles([r[4][i] for r in runs])}
               for i, name in enumerate(NAMES)},
           "team_complete": quantiles([r[2] for r in runs])}
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k:out[k] for k in ("anchors","individual","team_complete")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
