"""Isolated Champion V2 revision model. No game state or runtime imports."""
from bisect import bisect_right
from random import Random
from statistics import mean
from tools.champion_v2_model import CAPS, SEEDS, batch_cost, percentile, mission_xp

RARITIES = ("R", "E", "L")
HEROES = {"ingenieur": "R", "lyra": "E", "nova": "E",
          "kuroi": "L", "lunara": "L", "solaris": "L"}
TARGETS = ((1, 10), (3, 20), (7, 30), (10, 40), (14, 50),
           (18, 60), (23, 70), (26, 75), (30, 80))
# Probability of a complete target and of a one-shard target on a normal draw.
FULL = {"R": .025, "E": .05/2, "L": .01/3}
SHARD = {"R": .18, "E": .10/2, "L": .02/3}
# A focused victorious mission can drop only the selected target's shards.
FOCUS = {"R": (.06, 1), "E": (.035, 1), "L": (.0195, 6)}
SPEND = (0, 20, 100, 200)
ITEM_XP = 80
WINS_DAY = 20


def victory_xp(index):
    """First 225 sequential missions; then replay S15/14 at half rate."""
    if index < 0:
        raise ValueError(index)
    if index < 225:
        return mission_xp(index//15+1, index%15+1)
    return mission_xp(15, 14, repeat=True)


MISSION_PREFIX = [0]
for _i in range(225):
    MISSION_PREFIX.append(MISSION_PREFIX[-1] + victory_xp(_i))


def xp_range(start, count):
    end = start + count
    a, b = min(225, start), min(225, end)
    return (MISSION_PREFIX[b] - MISSION_PREFIX[a]
            + (end-b - (start-a))*victory_xp(225))


def daily_mission_xp(day):
    return xp_range(day*WINS_DAY, WINS_DAY)


def xp_thresholds():
    # Calibrate on 20 wins/day, equal allocation of 80-XP items to five
    # deployed heroes, and 20 freely spent cores/day in 10-packs.
    cumulative = [0.]
    for day in range(30):
        cumulative.append(cumulative[-1] + daily_mission_xp(day)
                          + (20/3.6)*.615*ITEM_XP/5)
    anchors = ((0, 1), *TARGETS)
    table = [0]*81
    for (da, la), (db, lb) in zip(anchors, anchors[1:]):
        for level in range(la, lb+1):
            t = (level-la)/(lb-la)
            table[level] = round(cumulative[da] + t*(cumulative[db]-cumulative[da]))
    return tuple(table[1:])


XP = xp_thresholds()  # index 0 is level 1; index 79 is level 80


def level_at(total):
    return min(80, max(1, bisect_right(XP, total)))


def binomial(rng, n, p):
    if n <= 0 or p <= 0:
        return 0
    if p >= 1:
        return n
    method = getattr(rng, "binomialvariate", None)
    if method:
        return method(n, p)
    return sum(rng.random() < p for _ in range(n))


def draw_day(rng, rarity, first_draw, count):
    # Fixed 70th draw replaces the normal draw. Both guaranteed outcomes
    # are 30 target shards; target is one of three legendary identities.
    guarantees = (first_draw+count)//70 - first_draw//70
    ordinary = count-guarantees
    full = binomial(rng, ordinary, FULL[rarity])
    remaining = ordinary-full
    shard = binomial(rng, remaining, SHARD[rarity]/(1-FULL[rarity]))
    remaining -= shard
    # Conditional probability of an XP item assigned to this target.
    # Other identities' full/shard outcomes are part of remaining.
    xp = binomial(rng, remaining, (.615/5)/(1-FULL[rarity]-SHARD[rarity]))
    guaranteed_target = binomial(rng, guarantees, 1/3) if rarity == "L" else 0
    return 30*(full+guaranteed_target)+shard, xp*ITEM_XP


def trial(rng, rarity, cores_per_day, max_days=180, wins_per_day=20):
    shards = xp = bank = draws = 0
    wallet = 0
    wins_total = 0
    first = stars_day = level80_day = complete = None
    for day in range(1, max_days+1):
        wallet += cores_per_day
        packs, wallet = divmod(wallet, 36)
        n = packs*10
        gained, item_xp = draw_day(rng, rarity, draws, n)
        draws += n
        probability, amount = FOCUS[rarity]
        wins = rng.randint(round(.8*wins_per_day), round(1.2*wins_per_day))
        shards += gained + binomial(rng, wins, probability)*amount
        # Account campaign XP follows the frontier and then eligible repeats.
        xp += xp_range(wins_total, wins)
        wins_total += wins
        bank += item_xp
        if shards >= 30 and first is None:
            first = day
        if first is not None:
            xp += bank
            bank = 0
        if shards >= 180 and stars_day is None:
            stars_day = day
        if first is not None and xp >= XP[-1] and level80_day is None:
            level80_day = day
        if stars_day is not None and level80_day is not None:
            complete = max(stars_day, level80_day)
            break
    return {"first": first, "stars_only": stars_day, "level80": level80_day,
            "complete": complete}


def summarize(values):
    observed = [v for v in values if v is not None]
    if not observed:
        return {"n": 0, "censored": len(values)}
    return {"n": len(observed), "censored": len(values)-len(observed),
            "mean": round(mean(observed), 2), "p10": percentile(observed, .1),
            "median": percentile(observed, .5), "p90": percentile(observed, .9)}


def simulate(trials=1000):
    out = {}
    for spend in SPEND:
        out[str(spend)] = {}
        for rarity in RARITIES:
            rows = []
            for seed in SEEDS:
                rng = Random(seed)
                rows.extend(trial(rng, rarity, spend) for _ in range(trials))
            out[str(spend)][rarity] = {key: summarize([r[key] for r in rows])
                                       for key in rows[0]}
    return out


def old_stars_trial(rng, rarity, cores_per_day, max_days=180):
    full_p = {"R": .12, "E": .025, "L": .005}[rarity]
    shard_p = .4/6
    wallet = draws = shards = 0
    first = None
    for day in range(1, max_days+1):
        wallet += cores_per_day
        packs, wallet = divmod(wallet, 36)
        n = packs*10
        pity = (draws+n)//70 - draws//70
        ordinary = n-pity
        full = binomial(rng, ordinary, full_p)
        parts = binomial(rng, ordinary-full, shard_p/(1-full_p))
        guaranteed = binomial(rng, pity, .5) if rarity == "L" else 0
        shards += 30*(full+guaranteed) + 10*parts
        draws += n
        if shards >= 30 and first is None:
            first = day
        if shards >= 180:
            return first, day
    return first, None


def old_comparison(trials):
    result = {}
    for spend in (20, 100, 200):
        result[str(spend)] = {}
        for rarity in RARITIES:
            rows = []
            for seed in SEEDS:
                rng = Random(seed)
                rows.extend(old_stars_trial(rng, rarity, spend) for _ in range(trials))
            result[str(spend)][rarity] = {
                "first": summarize([r[0] for r in rows]),
                "stars_only": summarize([r[1] for r in rows])}
    return result


# Durations are sums of the existing body clips, in seconds.
CAST = {"engineer": 2., "lyra": 2., "nova": 5.,
        "kuroi": 1.5+1+2+32/24+1+1.5,
        "lunara": 2., "solaris": 2.}


def combat_reference():
    scale = (1+.006*79)*(1+.08*5)
    b = 50.
    return {
        "scale": scale,
        "cast_seconds": CAST,
        "nova_boss_module_bps": 3*scale*1.1/(18+CAST["nova"]),
        "kuroi_old_bps": 2.5*scale/(20+2),
        "kuroi_new_isolated_bps": (3*.55+1.35*1.65)*scale/(18+CAST["kuroi"]),
        "kuroi_new_group_bps": 3*scale/(18+CAST["kuroi"]),
        "lunar_crescent_bps": 1.8*scale/18,
        "lunar_eclipse_bps_per_target": 1.4*scale/24,
        "lunar_moonfall_bps_per_target": 2.3*scale/22,
        "solar_judgment_bps_per_target": 2.8*scale/26,
        "solar_radiance_bps": 3*scale/22,
        "solar_arsenal_module_bps": 2*1.0*1.6*scale/26,
        "solar_main_factor": 1.12*(1+.25/(2*10)),
        "lyra_crit_average_pp": 5+18*6/(24+CAST["lyra"]),
        "lunar_boss_prevented_example": 3*min(.2*80,.04*1120),
    }


def sensitivity(trials):
    result = {}
    for rate in (10, 50):
        result[str(rate)] = {}
        for rarity in RARITIES:
            rows = []
            for seed in SEEDS:
                rng = Random(seed)
                rows.extend(trial(rng, rarity, 100, wins_per_day=rate)
                            for _ in range(trials))
            result[str(rate)][rarity] = {
                k: summarize([r[k] for r in rows])
                for k in ("stars_only", "level80", "complete")}
    return result


def main():
    import argparse
    import json
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--trials", type=int, default=1000)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.trials < 1:
        p.error("positive trials required")
    result = {"seeds": SEEDS, "trials_per_seed": args.trials,
              "xp_thresholds": {str(i): XP[i-1] for i in range(1, 81)},
              "daily_mission_xp": [daily_mission_xp(i) for i in range(30)],
              "results": simulate(args.trials), "wins_sensitivity_at_100_cores": sensitivity(args.trials),
              "old_comparison": old_comparison(args.trials), "combat_reference": combat_reference()}
    text = json.dumps(result, indent=2, ensure_ascii=False)+"\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
