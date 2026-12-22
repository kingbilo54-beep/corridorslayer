"""Measure normal enemies only where a progression-eligible build can spawn them."""
import argparse
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import audit_enemy_damage_balance as audit
from tools.simulate_boss_damage_balance import build
import campaign_system
import normal_enemy_combat as normal
import pve_system as pve


def available(sector, stage, ship_level):
    roster = set(campaign_system.PLANETS[sector]["roster"])
    keys = [k for k, data in pve.ENEMY_DATA.items() if k in roster
            and ship_level >= int(data.get("Min_Ship_Level", 1)) and k in normal.PROFILES]
    if len(keys) > 2:
        order = list(range(len(keys)))
        random.Random(f"pool::{sector}::{stage}").shuffle(order)
        keys = [keys[i] for i in sorted(order[:2])]
    return keys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    audit.REFINED_GUARD = True
    candidates = []
    for sector in sorted(campaign_system.PLANETS):
        for stage in range(1, 16):
            if stage in (5, 10, 15):
                continue
            modules, progress = build(sector, stage)
            candidates.append((sector, stage, modules, progress.level,
                               available(sector, stage, modules.ship_level)))
    rows = []
    for kind in normal.PROFILES:
        for profile, target, target_stage in (("early", 1, 4), ("mid", 8, 9), ("late", 15, 14)):
            choices = [c for c in candidates if kind in c[4]]
            if not choices:
                continue
            sector, stage, modules, level, _ = min(choices, key=lambda c: (
                abs(c[0] - target), abs(c[1] - target_stage), c[0], c[1]))
            hull = modules.ship_hull_level
            shield = modules.get("schild").level
            repair = modules.get("reparatur").level
            name = f"{profile}_{kind}"
            audit.BUILDS[name] = (hull, hull, shield, repair)
            audit.PLAYER_LEVELS[name] = level
            for before in (True, False):
                with audit.baseline(before):
                    damage = audit.make_enemy(kind, sector, stage, False, 1).damage
                    for guarded in (False, True):
                        rate = audit.simulate(kind, sector, stage, False, 1, name, guarded, True)
                        life = audit.simulate(kind, sector, stage, False, 1, name, guarded, False)
                        rows.append(dict(kind=kind, sector=sector, stage=stage, profile=profile,
                            player=level, hull=hull, ship_level=modules.ship_level, shield=shield,
                            repair=repair, balance="before" if before else "after", guarded=guarded,
                            hp=round(life["hp"], 2), damage_per_hit=damage,
                            raw_per_min=rate["raw"], applied_per_min=rate["applied"],
                            survival_seconds=life["seconds"], died=life["died"]))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {args.out}")


if __name__ == "__main__":
    main()
