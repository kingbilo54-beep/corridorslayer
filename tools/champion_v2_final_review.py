"""Champion V2 decision model. Consumes the isolated PvE audit, never game saves."""
import argparse
from bisect import bisect_right
from collections import Counter
import json
import sys
from pathlib import Path
from random import Random
from statistics import median, mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RARITIES = ("R", "E", "L")
IDENTITIES = {"R": 1, "E": 2, "L": 3}
FULL = {"R": .01, "E": .05, "L": .01}  # B reference
# R full-hit rate is a design variable; E and L are fixed.
DISTRIBUTIONS = {
    "A": {"rare_full": .005, "shards": (.24, .16, .21), "size": (5, 3, 5), "xp": .325, "item": 160},
    "B": {"rare_full": .010, "shards": (.25, .18, .25), "size": (4, 3, 6), "xp": .250, "item": 240},
    "C": {"rare_full": .020, "shards": (.16, .14, .18), "size": (6, 4, 8), "xp": .440, "item": 200},
}

def full_probability(name, rarity):
    return (DISTRIBUTIONS["B" if name == "full_only" else name]["rare_full"] if rarity == "R" else FULL[rarity])

FOCUS = {"R": (.12, 2), "E": (.06, 2), "L": (.02, 3)}
MILESTONES = (15, 45, 75, 120, 180)
MILESTONE_SHARDS = {"R": 6, "E": 4, "L": 2}
SEEDS = (1901, 1902, 1903)


def binom(rng, n, p):
    if n <= 0 or p <= 0:
        return 0
    if p >= 1:
        return n
    method = getattr(rng, "binomialvariate", None)
    return method(n, p) if method else sum(rng.random() < p for _ in range(n))


def draw(rng, name, rarity, previous, count):
    """Marginal outcomes for one selected champion, with fixed 70th pity."""
    d = ({"shards": (0, 0, 0), "size": (0, 0, 0), "xp": 0, "item": 0}
         if name == "full_only" else DISTRIBUTIONS[name])
    i = RARITIES.index(rarity)
    pity = (previous + count) // 70 - previous // 70
    ordinary = count - pity
    full = binom(rng, ordinary, full_probability(name, rarity) / IDENTITIES[rarity])
    remaining = ordinary - full
    sp = d["shards"][i] / IDENTITIES[rarity]
    fp = full_probability(name, rarity) / IDENTITIES[rarity]
    packets = binom(rng, remaining, sp / (1 - fp))
    remaining -= packets
    # Allocate one fifth of XP items to the target, the rest to other slots.
    items = binom(rng, remaining, (d["xp"] / 5) / (1 - fp - sp))
    guaranteed = binom(rng, pity, 1 / 3) if rarity == "L" else 0
    return 30 * (full + guaranteed) + packets * d["size"][i], items * d["item"]


def profile(row, horizon=180):
    """Net cash after audited purchases; extend using the last week."""
    days = row["days"]
    balances = [d["cores"] for d in days]
    xp = [int(row["xp_by_day"].get(str(d["day"]), 0)) for d in days]
    unique, eligible = [], []
    last = absolute_last = 0
    for d in days:
        frontier = min(225, (d["sector"] - 1) * 15 + d["stage"] - 1)
        absolute = int(d["ng"]) * 225 + frontier
        eligible.append(sum(1 for k in range(absolute_last, absolute)
                            if (k % 15) + 1 not in (5, 10, 15)))
        absolute_last = max(absolute_last, absolute)
        first_frontier = 225 if d["ng"] else frontier
        unique.append(max(0, first_frontier - last))
        last = max(last, first_frontier)
    net = max(0, round((balances[-1] - balances[max(0, len(balances)-8)]) / max(1, min(7, len(balances)-1))))
    xp_rate = round(mean(xp[-7:]))
    eligible_rate = round(mean(eligible[-7:]))
    for _ in range(len(days), horizon):
        balances.append(balances[-1] + net)
        xp.append(xp_rate)
        unique.append(0)
        eligible.append(eligible_rate)
    # Reserve the unpurchased portion of the one-time room/research/craft
    # catalogue plus 72 cores. This is a conservative scenario, not a game rule.
    spent = row.get("spent", {})
    remaining = sum(max(0, total - spent.get(key + ":cores", 0))
                    for key, total in (("room", 475), ("research", 112), ("craft", 45))) if spent else 0
    reserve = 72 + remaining
    n = len(days)
    safe = [max(0, min(balances[i:n]) - reserve) for i in range(n)]
    safe += [max(0, b - reserve) for b in balances[n:]]
    return {"safe": safe, "xp": xp, "unique": unique, "eligible": eligible, "net": net, "reserve": reserve}


def trial(rng, p, dist, farm, rarity, xp80, xp_mode="shared", duty=1., allocation=1.):
    shards = xp = draws = spent = wins = 0
    owned = first = stars = level = None
    share = 0.
    item_bank = 0
    for day, (budget, mission_xp, unique, eligible) in enumerate(zip(p["safe"], p["xp"], p["unique"], p["eligible"]), 1):
        # Ten-packs cost 36; leave the balance and reserve intact.
        count = max(0, (int(budget * allocation) - spent) // 36) * 10
        spent += (count // 10) * 36
        gained, item = draw(rng, dist, rarity, draws, count)
        draws += count
        shards += gained
        item_bank += item
        wins += unique
        if farm == "campaign":
            # Only eligible normal mission wins; frontier wins are a proxy.
            prob, amount = FOCUS[rarity]
            shards += binom(rng, eligible, prob) * amount
        elif farm == "milestones":
            shards += sum(MILESTONE_SHARDS[rarity] for m in MILESTONES
                          if wins - unique < m <= wins)
        share += mission_xp / 5
        if shards >= 30 and owned is None:
            owned = day
        if owned is not None:
            if xp_mode == "shared":
                xp = share + item_bank
            elif xp_mode == "deployed":
                xp += mission_xp / 5 * duty + item
                if owned == day:
                    xp += item_bank - item
            elif xp_mode == "hybrid":
                # One-time catch-up on first deployment, never above 80% of
                # historical campaign XP; subsequent rotations earn normally.
                if owned == day:
                    xp = .8 * (share - mission_xp / 5) + item_bank
                xp += mission_xp / 5 * duty
            if shards >= 180 and stars is None:
                stars = day
            if xp >= xp80 and stars is not None and level is None:
                level = day
            if stars is not None and level is not None:
                return first, stars, level, day
        first = owned
    return first, stars, level, None


def summary(values):
    observed = sorted(x for x in values if x is not None)
    if not observed:
        return {"n": 0, "censored": len(values)}
    def q(p):
        return observed[round((len(observed)-1)*p)]
    return {"n": len(observed), "censored": len(values)-len(observed),
            "p10": q(.1), "median": median(observed), "p90": q(.9)}


def run(rows, trials=100, horizon=180):
    profiles = [profile(r, horizon) for r in rows]
    # Calibrate anchors to a voluntary 10% allocation, not a game limit.
    curves = []
    for p in profiles:
        spent = draws = total = 0
        curve = [0.]
        for budget, mx in zip(p["safe"][:30], p["xp"][:30]):
            count = max(0, (int(budget * .1) - spent)//36)*10
            spent += count//10*36
            ordinary = count - ((draws+count)//70 - draws//70)
            total += mx/5 + ordinary * DISTRIBUTIONS["B"]["xp"] * DISTRIBUTIONS["B"]["item"]/5
            draws += count
            curve.append(total)
        curves.append(curve)
    from tools.champion_v2_revision import TARGETS
    anchors = [(0, 1)] + list(TARGETS)
    anchor_xp = [round(median(c[day] for c in curves)) for day, _ in anchors]
    thresholds = [0] * 81
    for (da, la), (db, lb), xa, xb in zip(anchors, anchors[1:], anchor_xp, anchor_xp[1:]):
        for level in range(la, lb+1):
            thresholds[level] = round(xa + (xb-xa)*(level-la)/(lb-la))
    xp80 = thresholds[80]
    out = {"xp80": xp80, "reference_allocation": .1, "xp_thresholds": thresholds[1:],
           "reference_xp30": [c[30] for c in curves], "trials_per_profile": trials,
           "horizon": horizon, "models": {}, "xp_comparison": {}, "allocation_comparison": {}}
    for dist in DISTRIBUTIONS:
        out["models"][dist] = {}
        for farm in ("summon", "campaign", "milestones"):
            out["models"][dist][farm] = {}
            for rarity in RARITIES:
                results = []
                for j, p in enumerate(profiles):
                    rng = Random(10000 + j*100 + RARITIES.index(rarity)*10)
                    results.extend(trial(rng, p, dist, farm, rarity, xp80) for _ in range(trials))
                out["models"][dist][farm][rarity] = {
                    k: summary([r[i] for r in results])
                    for i, k in enumerate(("first", "stars", "level80", "complete"))}
    out["reference_models"] = {}
    for dist in DISTRIBUTIONS:
        out["reference_models"][dist] = {}
        for farm in ("summon", "campaign", "milestones"):
            out["reference_models"][dist][farm] = {}
            for rarity in RARITIES:
                results = []
                for j, p in enumerate(profiles):
                    rng = Random(50000 + j*100 + RARITIES.index(rarity)*10)
                    results.extend(trial(rng, p, dist, farm, rarity, xp80, allocation=.1)
                                   for _ in range(trials))
                out["reference_models"][dist][farm][rarity] = {
                    k: summary([r[i] for r in results])
                    for i, k in enumerate(("first", "stars", "level80", "complete"))}
    out["full_only_bound"] = {}
    for rarity in ("E", "L"):
        results = []
        for j, p in enumerate(profiles):
            rng = Random(40000 + j*100 + RARITIES.index(rarity)*10)
            results.extend(trial(rng, p, "full_only", "summon", rarity, 0)
                           for _ in range(trials))
        out["full_only_bound"][rarity] = summary([r[1] for r in results])
    for allocation in (.1, .25, .5, 1.):
        key = str(allocation)
        out["allocation_comparison"][key] = {}
        for rarity in RARITIES:
            results = []
            for j, p in enumerate(profiles):
                rng = Random(30000 + j*100 + RARITIES.index(rarity)*10)
                results.extend(trial(rng, p, "B", "milestones", rarity, xp80,
                                     allocation=allocation) for _ in range(trials))
            out["allocation_comparison"][key][rarity] = {
                k: summary([r[i] for r in results])
                for i, k in enumerate(("first", "stars", "level80", "complete"))}
    for mode in ("shared", "deployed", "hybrid"):
        for duty in (1., .5):
            key = f"{mode}_{duty}"
            out["xp_comparison"][key] = {}
            for rarity in RARITIES:
                results = []
                for j, p in enumerate(profiles):
                    rng = Random(20000 + j*100 + RARITIES.index(rarity)*10)
                    results.extend(trial(rng, p, "B", "milestones", rarity, xp80, mode, duty)
                                   for _ in range(trials))
                out["xp_comparison"][key][rarity] = summary([r[2] for r in results])
    return out


def report_tables(rows, out):
    def number(n):
        return f"{n:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".") if n % 1 else f"{int(n):,}".replace(",", ".")
    def q(v):
        if not v.get("n"):
            return ">180"
        return "/".join(number(v[k]) for k in ("p10", "median", "p90")) + ("*" if v["censored"] else "")
    def day(row, key):
        e = row["first"].get(key)
        return str(int(e["day"]) + 1) if e else "–"
    lines = ["## Gemessene PvE-Wirtschaft", "",
             "Die Tabelle zeigt Cores aus den tatsächlichen isolierten Läufen. Das Endguthaben enthält noch keine Beschwörungsausgaben. R8 und R10 nennen den Kalendertag ab Profilstart.", "",
             "| Seed | Strategie | Tage | Einnahmen | Rumpf | Module | Räume | Forschung | Fertigung | Endguthaben | R8 / R10 |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for row in sorted(rows, key=lambda r: (r["seed"], r["strategy"])):
        earned = sum(v for k,v in row["earned"].items() if k.endswith(":cores"))
        spent = row["spent"]
        vals = [str(row["seed"]), row["strategy"], len(row["days"]), earned]
        vals += [spent.get(k+":cores", 0) for k in ("hull", "module", "room", "research", "craft")]
        vals += [row["final"]["cores"]]
        lines.append("| " + " | ".join(number(v) if isinstance(v, (int, float)) else str(v) for v in vals)
                     + f" | {day(row, 'hull_8')} / {day(row, 'hull_10')} |")
    lines += ["", "## Modellierte Entwicklungsdauer bei voller Budgetnutzung", "",
              "Tage als P10/Median/P90 für Level 80 und fünf Sterne einer gezielten Identität. Je Zelle werden alle Profile und Seeds gleich gewichtet. Ein Sternchen kennzeichnet zensierte Verläufe, deren Quantile nur die abgeschlossenen Läufe enthalten.", "",
              "| Verteilung | Shard-Pfad | R | E | L |", "| --- | --- | --- | --- | --- |"]
    for dist in DISTRIBUTIONS:
        for farm, label in (("summon", "Beschwörung"), ("campaign", "Missionsdrops"), ("milestones", "Meilensteine")):
            vals = [q(out["models"][dist][farm][r]["complete"]) for r in RARITIES]
            lines.append(f"| {dist} | {label} | " + " | ".join(vals) + " |")
    lines += ["", "## Variantenvergleich bei freiwillig 10 % Budget", "",
              "P10/Median/P90 bis Level 80 und fünf Sterne, mit derselben XP-Kurve wie oben.", "",
              "| Verteilung | Shard-Pfad | R | E | L |", "| --- | --- | --- | --- | --- |"]
    for dist in DISTRIBUTIONS:
        for farm, label in (("summon", "Beschwörung"), ("campaign", "Missionsdrops"), ("milestones", "Meilensteine")):
            vals = [q(out["reference_models"][dist][farm][r]["complete"]) for r in RARITIES]
            lines.append(f"| {dist} | {label} | " + " | ".join(vals) + " |")
    lines += ["", "## Volltreffer als Zeitobergrenze", "",
              "Nur Volltreffer und die feste Garantie liefern Fortschritt. Die Tabelle zeigt fünf Sterne ohne EXP als P10/Median/P90. Sie isoliert den Effekt der unveränderten Volltrefferchancen bei voller Budgetnutzung. Zusätzliche Pakete können die Dauer nur verkürzen.", "",
              "| Klasse | Tage bis fünf Sterne |", "| --- | --- |"]
    for rarity in ("E", "L"):
        lines.append(f"| {rarity} | {q(out['full_only_bound'][rarity])} |")
    lines += ["", "## Referenz bei freiwillig 10 % Beschwörungsbudget", "",
              "Verteilung B und Meilensteine, P10/Median/P90. Die XP-Kurve ist auf diesen Modellfall kalibriert. Der Anteil ist eine Annahme für den Vergleich und keine Spielregel.", "",
              "| Klasse | Erste Fusion | Fünf Sterne | Level 80 und fünf Sterne |", "| --- | --- | --- | --- |"]
    for rarity in RARITIES:
        row = out["allocation_comparison"]["0.1"][rarity]
        lines.append(f"| {rarity} | {q(row['first'])} | {q(row['stars'])} | {q(row['complete'])} |")
    lines += ["", "## EXP-Vergleich", "",
              "Tag der spielbaren Stufe 80 als P10/Median/P90, mit Verteilung B und Meilensteinen. Einsatzquote betrifft nur individuelle Missions-EXP.", "",
              "| Modell | Einsatz | R | E | L |", "| --- | --- | --- | --- | --- |"]
    for mode in ("shared", "deployed", "hybrid"):
        for duty in (1., .5):
            vals = [q(out["xp_comparison"][f"{mode}_{duty}"][r]) for r in RARITIES]
            label = {"shared": "Gemeinsam", "deployed": "Individuell", "hybrid": "Hybrid"}[mode]
            lines.append(f"| {label} | {int(duty*100)} % | " + " | ".join(vals) + " |")
    lines += ["", "## Freiwillige Budgetaufteilung", "",
              "Verteilung B und Meilensteine. Anteil des modellierten freien Budgets für Beschwörungen, keine Spielgrenze. Die Zellen zeigen die medianen Tage bis fünf Sterne und bis zur Gesamtentwicklung.", "",
              "| Anteil | R Sterne / gesamt | E Sterne / gesamt | L Sterne / gesamt |", "| --- | --- | --- | --- |"]
    for fraction, values in out["allocation_comparison"].items():
        vals = []
        for rarity in RARITIES:
            a = values[rarity]
            vals.append(" / ".join(number(a[k]["median"]) if "median" in a[k] else ">180" for k in ("stars", "complete")))
        lines.append(f"| {float(fraction)*100:g} % | " + " | ".join(vals) + " |")
    lines += ["", "## Vorgeschlagene EXP-Schwellen", "",
              f"Level 80 benötigt {number(out['xp80'])} kumulierte XP. Die vollständige Tabelle liegt in [den Modelldaten](CHM08_FINAL_MODEL.json).", "",
              "| Level | Gesamt-XP |", "| ---: | ---: |"]
    for level in (1, 10, 20, 30, 40, 50, 60, 70, 75, 80):
        lines.append(f"| {level} | {number(out['xp_thresholds'][level-1])} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit", type=Path, default=ROOT/"reports/CHM08_CORE_PVE.json")
    p.add_argument("--out", type=Path, default=ROOT/"reports/CHM08_FINAL_MODEL.json")
    p.add_argument("--trials", type=int, default=100)
    p.add_argument("--tables", type=Path, help="Optional Markdown tables output")
    args = p.parse_args()
    rows = json.loads(args.audit.read_text(encoding="utf-8"))
    out = run(rows, args.trials)
    args.out.write_text(json.dumps(out, indent=2), encoding="utf-8")
    if args.tables:
        args.tables.write_text(report_tables(rows, out), encoding="utf-8")


if __name__ == "__main__":
    main()
