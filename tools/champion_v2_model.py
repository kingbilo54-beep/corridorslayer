"""Champion V2 proposal model. Standalone, never imported by game runtime."""
from dataclasses import dataclass
from random import Random
from statistics import mean

HEROES = ("ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris")
RARITY = ("R", "E", "E", "R", "L", "L")
CAPS = (40, 50, 60, 70, 75, 80)
POLICIES = ("fixed", "reset", "none")
SEEDS = (1901, 2407, 5101)


def xp_step(level):
    if not 1 <= level < 80:
        raise ValueError("level must be in 1..79")
    n = level - 1
    return 60 + 8*n + n*n//5


def xp_total(level):
    if not 1 <= level <= 80:
        raise ValueError("level must be in 1..80")
    return sum(xp_step(n) for n in range(1, level))


def damage_scale(level, stars):
    if not 0 <= stars <= 5 or not 1 <= level <= CAPS[stars]:
        raise ValueError("invalid level or stars")
    return (1 + .006*(level-1)) * (1 + .08*stars)


def heal_fraction(level, stars):
    if not 0 <= stars <= 5 or not 1 <= level <= CAPS[stars]:
        raise ValueError("invalid level or stars")
    return min(.16, .08*(1+.002*(level-1))*(1+.08*stars) + .02)


def shard_event(rng, index, since, policy):
    if policy not in POLICIES:
        raise ValueError(policy)
    guaranteed = (policy == "fixed" and index % 70 == 0) or (policy == "reset" and since >= 69)
    if guaranteed:
        # A full legendary and 30 targeted shards are equivalent for progression.
        return rng.randrange(4, 6), 30, True, True
    roll = rng.random()
    if roll < .01:
        return rng.randrange(4, 6), 30, True, False
    if roll < .06:
        return rng.randrange(1, 3), 30, False, False
    if roll < .30:
        return rng.choice((0, 3)), 30, False, False
    if roll < .70:
        return rng.randrange(6), 10, False, False
    return None, 0, False, False


def simulate_trial(rng, policy):
    shards = [0]*6
    first = [0]*6
    complete = [0]*6
    since = 0
    index = 0
    while not all(complete):
        index += 1
        hero, amount, legendary, _ = shard_event(rng, index, since, policy)
        since = 0 if legendary else since+1
        if hero is None:
            continue
        shards[hero] += amount
        if shards[hero] >= 30 and not first[hero]:
            first[hero] = index
        if shards[hero] >= 180 and not complete[hero]:
            complete[hero] = index
    return first, complete


def percentile(values, p):
    if not values:
        raise ValueError("empty sample")
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered)-1, int((len(ordered)-1)*p)))]


def describe(values):
    return {"mean": round(mean(values), 2), "p10": percentile(values, .1),
            "median": percentile(values, .5), "p90": percentile(values, .9)}


def simulate(policy, trials_per_seed=4000):
    first = [[] for _ in HEROES]
    complete = [[] for _ in HEROES]
    for seed in SEEDS:
        rng = Random(seed)
        for _ in range(trials_per_seed):
            a, b = simulate_trial(rng, policy)
            for i in range(6):
                first[i].append(a[i])
                complete[i].append(b[i])
    result = {}
    for i, h in enumerate(HEROES):
        result[h] = {}
        for label, samples in (("first", first[i]), ("five_stars", complete[i])):
            result[h][label] = {**describe(samples),
                "single_cores": describe([4*n for n in samples]),
                "batch_cores": describe([batch_cost(n) for n in samples])}
    result["all_six"] = {
        "first": describe([max(row) for row in zip(*first)]),
        "five_stars": describe([max(row) for row in zip(*complete)])}
    return result


def batch_cost(draws):
    if draws < 0:
        raise ValueError("negative draws")
    # Stop on the required outcome; a purchased ten-pack still contains ten draws.
    q, r = divmod(draws, 10)
    return 36*q + min(4*r, 36)


@dataclass(frozen=True)
class Ability:
    name: str
    cd: float
    cast: float
    coefficients: tuple
    targets: int = 1
    hits_per_target: int = 1
    unlock: int = 0


# Coefficients describe direct B damage; utility is evaluated separately.
ABILITIES = {
    "ingenieur": (Ability("Feldreparatur", 28, 1, ()),),
    "lyra": (Ability("Ziel-Overlay", 24, 1, ()),),
    "nova": (Ability("Plasmastoss", 18, 2, (3.0,)),),
    "kuroi": (Ability("Klingenfolge", 20, 2, (.5, .5, .5, 1.0), 1, 4),),
    "lunara": (Ability("Mondsichel", 16, 2, (.6, .6, .6), 1, 3),
               Ability("Eklipse", 22, 2, (1.4,), 3, 1, 2),
               Ability("Mondfall", 20, 2, (.5, .5), 2, 2, 4)),
    "solaris": (Ability("Sonnenurteil", 24, 2, (2.8,), 3),
                Ability("Göttliche Strahlung", 20, 2, (.8, .8, .8), 1, 3, 2),
                Ability("Himmelsarsenal", 24, 2, (.5, .5), 3, 2, 4)),
}


def cast_period(ability):
    return ability.cd + ability.cast


def ability_raw(hero, choice, level, stars, base, targets, module=False):
    a = ABILITIES[hero][choice]
    if stars < a.unlock:
        raise ValueError("ability locked")
    n = min(max(0, targets), a.targets)
    if not n:
        return 0.
    bonus = 1.1 if hero == "nova" and module else 1.
    if hero == "solaris" and n >= 2:
        bonus = 1.1
    return base * sum(a.coefficients) * n * damage_scale(level, stars) * bonus


def team_projection(captain, fighters, choices=None, stars=5, level=80,
                    targets=1, seconds=60., base=50., main_dps=100.,
                    drone_dps=40., hull=1000., incoming=16., armor=.2):
    if captain not in ("lunara", "solaris") or len(fighters) != 4:
        raise ValueError("invalid team")
    team = (captain, *fighters)
    if len(set(team)) != 5 or any(h not in HEROES for h in team):
        raise ValueError("duplicate or unknown hero")
    choices = choices or {}
    scale = damage_scale(level, stars)
    damage = main_dps * seconds + drone_dps * seconds
    if captain == "solaris":
        damage += .06 * main_dps * seconds
        # One 50-damage main volley every 12 seconds, first at t=12.
        damage += .12 * (main_dps/2) * int(seconds//12)
    heal = 0.
    for h in team:
        a = ABILITIES[h][choices.get(h, 0)]
        if stars < a.unlock:
            raise ValueError("ability locked")
        # First activation at t=0, effect after cast; no cast completing at horizon.
        casts = max(0, int((seconds-a.cast-1e-9)//cast_period(a))+1)
        if h == "ingenieur":
            heal += casts * hull * heal_fraction(level, stars)
        elif h == "lyra":
            # 4 s of +8..18 pp crit; reference crit multiplier 2, enough headroom.
            uptime = min(seconds, casts*4.)
            damage += main_dps * (.08+.02*stars) * uptime
            damage += .05 * main_dps * seconds  # passive on focused main target
        else:
            damage += casts * ability_raw(h, choices.get(h, 0), level, stars, base, targets)
            if h == "kuroi":
                damage += casts * .08 * (main_dps/2)
    effective = damage * (1-armor)
    max_hull = hull * (1.06 if captain == "lunara" else 1.)
    # Fluid upper bound; healing cannot revive or exceed missing HP in actual combat.
    remaining = max(0., min(max_hull, max_hull - incoming*.75*seconds + heal))
    return {"damage_after_armor": round(effective, 2), "dps": round(effective/seconds, 2),
            "heal_upper": round(heal, 2), "remaining_upper": round(remaining, 2),
            "max_hull": round(max_hull, 2)}


def mission_xp(sector, stage, repeat=False):
    if not (1 <= sector <= 15 and 1 <= stage <= 15):
        raise ValueError("invalid mission")
    base = 80 + 12*(sector-1) + 4*(stage-1)
    if stage == 15:
        base = base*3//2
    return base//2 if repeat else base


def main():
    import argparse
    import itertools
    import json
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--trials", type=int, default=4000, help="trials per seed and policy")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.trials < 1:
        p.error("--trials must be positive")
    data = {"seeds": SEEDS, "trials_per_seed": args.trials,
            "policies": {p: simulate(p, args.trials) for p in POLICIES},
            "xp": {str(l): xp_total(l) for l in (40, 50, 60, 70, 75, 80)},
            "teams": [],
            "mission_examples": {f"{s}/{m}": mission_xp(s, m)
                for s, m in ((1, 1), (8, 15), (15, 15))}}
    for captain in ("lunara", "solaris"):
        for fighters in itertools.combinations([h for h in HEROES if h != captain], 4):
            for targets in (1, 3):
                for variant in (0, 1, 2):
                    choices = {"lunara": variant, "solaris": variant}
                    data["teams"].append({"captain": captain, "fighters": fighters,
                        "targets": targets, "choice_index": variant,
                        **team_projection(captain, fighters, choices, targets=targets)})
    result = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
