"""INT-11 cross-system comparisons with identical champion policy and seeds."""
import csv
from pathlib import Path
from int11_validation import NEXUS, ROOT, play


def main():
    out = ROOT / "artifacts/INT11_KOMMANDO"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for nexus in NEXUS:
        for scenario in ("group", "late_boss"):
            for variant in ("none", "focus", "fleet", "total"):
                row = play(scenario, variant, 1901, 60, nexus=nexus, champions=True)
                rows.append(dict(nexus=nexus, champions=True, **row))
    with (out / "synergien.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} Vergleiche: {out / 'synergien.csv'}")


if __name__ == "__main__":
    main()
