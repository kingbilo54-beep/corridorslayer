"""Run isolated boss fights using the regular PvE firing and damage paths."""
import argparse
import csv
import os
import random
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_boss_fights_"))

import campaign_system
from module_system import FortressModules
from rpg_progression import PlayerProgress
from tools.audit_enemy_damage_balance import defend
from tools.simulate_upgrade_unlocks import build_combat
from upgrade_unlocks import HULL_GATES, MODULE_GATES


def build(sector, stage):
    cleared = (sector - 1) * 15 + stage - 1
    hull = max([1] + [n for n, g in HULL_GATES.items()
                      if g.stages <= cleared and g.sectors <= sector - 1])
    player = max([1] + [g.player for g in HULL_GATES.values()
                        if g.stages <= cleared and g.sectors <= sector - 1])
    module = max([1] + [n for n, g in MODULE_GATES.items()
                        if g.stages <= cleared and g.sectors <= sector - 1
                        and g.player <= player])
    modules = FortressModules(persistence_enabled=False)
    modules.cosmetic_hull = hull
    for item in modules.modules.values():
        item.level = min(module, item.max_level)
    progress = PlayerProgress()
    progress.level = player
    modules.rpg_ref = SimpleNamespace(progress=progress)
    return modules, progress


def fight(sector, stage, guarded, seed=821):
    random.seed(seed)
    modules, progress = build(sector, stage)
    combat = build_combat(modules, progress, sector, stage)
    combat.ship_collision_level = modules.ship_hull_level
    combat._spawn_single_enemy()
    combat.spawn_queue = 0
    boss = combat.boss_ref
    for tick in range(240 * 30):
        if guarded:
            defend(combat, boss)
        combat.update(1 / 30, (100, 270), [(130, 270)])
        if combat.is_defeated or combat.stage_cleared:
            break
    return dict(hull=modules.ship_hull_level, module=modules.get("kanonen").level,
                player=progress.level, hp=round(combat.max_player_hp),
                seconds=round((tick + 1) / 30, 2), won=combat.stage_cleared and not combat.is_defeated,
                died=combat.is_defeated, boss_hp_left=round(max(0, boss.hp), 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rows = []
    for sector, planet in sorted(campaign_system.PLANETS.items()):
        for stage, kind in sorted(planet.get("bosses", {}).items()):
            if kind is None:
                continue
            for guarded in (False, True):
                rows.append(dict(kind=kind, sector=sector, stage=stage, guarded=guarded,
                                 **fight(sector, stage, guarded)))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} fights written to {args.out}")


if __name__ == "__main__":
    main()
