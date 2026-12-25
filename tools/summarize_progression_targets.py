"""Summarize synthetic 30 Hz runs and list undiscounted current module prices."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import module_system as modules
from tools.audit_progression_targets import PROPOSED_HULL, PROPOSED_MODULE_FACTOR
from upgrade_unlocks import HULL_GATES, MODULE_KEYS, minimum_hull


def load_runs(folder):
    return [r for p in sorted(Path(folder).glob("seed_*.json")) for r in json.loads(p.read_text(encoding="utf-8"))]


def minimum_cost(target, prices, module_factor=1.):
    """Minimum undiscounted legal path, including every prior hull and one-of gate."""
    def price(key, level):
        return max(1, round(modules.module_upgrade_cost(key, level) * module_factor))
    gates = [(h, HULL_GATES[h]) for h in range(2, target + 1)]
    fixed = max((n for _, g in gates for k, n in g.modules if k == "kanonen"), default=1)
    choices = [(h, g.alternatives) for h, g in gates if g.alternatives]
    full = (1 << len(choices)) - 1
    dp = {0: (0, {})}
    for key in MODULE_KEYS[1:]:
        levels = {1}
        for hull, opts in choices:
            levels.update(n for k, n in opts if k == key and minimum_hull(k, n) <= hull - 1)
        next_dp = {}
        for level in sorted(levels):
            mask = sum(1 << i for i, (h, opts) in enumerate(choices)
                       if any(k == key and n <= level and minimum_hull(k, n) <= h - 1 for k, n in opts))
            cost = sum(price(key, n) for n in range(1, level))
            for old, (total, picked) in dp.items():
                new = old | mask
                if new not in next_dp or total + cost < next_dp[new][0]:
                    next_dp[new] = (total + cost, {**picked, key: level})
        dp = next_dp
    cost, picked = dp[full]
    cost += sum(price("kanonen", n) for n in range(1, fixed))
    return cost + sum(prices[h] for h in range(2, target + 1)), picked | {"kanonen": fixed}


def price_csv(path):
    m = modules.FortressModules(persistence_enabled=False)
    with Path(path).open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out)
        w.writerow(["Modul", "Zielstufe", "Liste_aktuell", "Vorschlag", "Kumuliert_aktuell", "Kumuliert_Vorschlag"])
        for key in MODULE_KEYS:
            total = proposed_total = 0
            for n in range(1, m.get(key).max_level):
                price = modules.module_upgrade_cost(key, n)
                proposed = max(1, round(price * PROPOSED_MODULE_FACTOR))
                total += price
                proposed_total += proposed
                w.writerow([key, n + 1, price, proposed, total, proposed_total])


def runs_csv(path, groups):
    """Export each seed, including income and spending at the simulation horizon."""
    rows = []
    for label, runs in groups:
        for r in sorted(runs, key=lambda x: (x["strategy"], x["seed"])):
            win = r["first"].get("campaign_complete", {})
            row = {"Variante": label, "Strategie": r["strategy"], "Seed": r["seed"],
                   "Kampagne_erreicht": bool(win), "Abschluss_Minuten": win.get("minutes"),
                   "Abschluss_Tag": int(win["day"]) + 1 if win else None,
                   "Abschluss_Rumpf": win.get("hull"), "Abschluss_Niederlagen": win.get("losses"),
                   "Abschluss_Wiederholungen": win.get("repeats"),
                   "Abschluss_Credits": win.get("credits"),
                   "Abschluss_Einnahmen": win.get("earned_credits"),
                   "Abschluss_Offline_Credits": win.get("offline_credits"),
                   "Ende_Tag": r["days"][-1]["day"], "Ende_Rumpf": r["final"]["hull"],
                   "Ende_Credits": r["final"]["credits"], "Ende_Cores": r["final"]["cores"],
                   "Fights": r["fights"], "Niederlagen": r["losses"], "Wiederholungen": r["repeats"]}
            row.update({"Modul_" + k: v for k, v in win.get("modules", {}).items()})
            for h in range(2, 11):
                e = r["first"].get(f"hull_{h}")
                row[f"R{h}_Tag"] = int(e["day"]) + 1 if e else None
            for group in ("earned", "spent"):
                row.update({group + "_" + k: v for k, v in r[group].items()})
            rows.append(row)
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=Path, default=ROOT / "artifacts/progression_targets")
    p.add_argument("--candidate", type=Path, default=ROOT / "artifacts/progression_final")
    p.add_argument("--prices-csv", type=Path)
    p.add_argument("--runs-csv", type=Path)
    args = p.parse_args()
    if args.prices_csv:
        price_csv(args.prices_csv)
    current = load_runs(args.baseline)
    candidate = load_runs(args.candidate)
    expected = {(seed, policy) for seed in (1901, 1902, 1903)
                for policy in ("offense", "drones", "defense", "balanced", "hull")}
    for label, rows in (("baseline", current), ("candidate", candidate)):
        if len(rows) != 15 or {(r["seed"], r["strategy"]) for r in rows} != expected:
            raise SystemExit(f"Incomplete {label} results ({len(rows)}/15)")
    if args.runs_csv:
        runs_csv(args.runs_csv, (("Heute", current), ("Vorschlag", candidate)))
    print("| Ziel | Heute min. inkl. Pflichtpfad | Vorschlag min. inkl. Pflichtpfad |")
    print("|---|---:|---:|")
    import economy_pricing
    for h in range(2, 13):
        a = minimum_cost(h, economy_pricing.HULL_UPGRADE_PRICES)[0]
        b = minimum_cost(h, PROPOSED_HULL, PROPOSED_MODULE_FACTOR)[0]
        print(f"| R{h} | {a:,} | {b:,} |")
    print("\n| Strategie | Heute: Abschluss min / Rumpf / Niederlagen | Vorschlag: Abschluss min / Rumpf / Niederlagen |")
    print("|---|---|---|")
    for policy in ("offense", "drones", "defense", "balanced", "hull"):
        def summarize(rows):
            selected = [r for r in rows if r["strategy"] == policy]
            wins = [r["first"]["campaign_complete"] for r in selected if "campaign_complete" in r["first"]]
            if not wins:
                return f"0/{len(selected)}"
            return (f"{len(wins)}/{len(selected)} · {median(w['minutes'] for w in wins):.1f} · "
                    f"R{min(w['hull'] for w in wins)}–{max(w['hull'] for w in wins)} · "
                    f"{median(w['losses'] for w in wins):g}")
        print(f"| {policy} | {summarize(current)} | {summarize(candidate)} |")
    print("\n| Rumpf | Zieltag | Heute Tage (Median) | Vorschlag Tage (Median) |")
    print("|---|---:|---:|---:|")
    for h, goal in zip(range(2, 11), (1, 2, 3, 4, 5, 6, 7, 10, 14)):
        def days(rows):
            values = [int(e["day"]) + 1 for r in rows if (e := r["first"].get(f"hull_{h}"))]
            return f"{median(values):g} ({len(values)}/{len(rows)})" if values else f"– (0/{len(rows)})"
        print(f"| R{h} | {goal} | {days(current)} | {days(candidate)} |")


if __name__ == "__main__":
    main()
