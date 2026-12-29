"""Reproducible headless Champion V2 PvE probes; never opens a player save."""
import argparse
import json
import os
from pathlib import Path
import random
import sys
import time
import tracemalloc

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from champion_v2 import RARITY, SKILLS, XP
from summon_system import SummonSystem
from combat_test_arena import ArenaCombat
from combat_tactics import BossModule
from pve_system import Enemy
from skilltree_v2.arsenal import Loadout


def run(keys, fps, variant=0, module=False, transition=False):
    random.seed(1901)
    state = SummonSystem()
    for key in RARITY:
        state.v2.stars[key] = 5
        state.v2.xp[key] = XP[80]
    c = ArenaCombat(is_idle=False)
    c.enable_arsenal({}, Loadout())
    c.spawn_queue = 0
    c.spawn_timer = 100000
    c.auto_fire_enabled = c.enemy_attacks_enabled = c.enemy_movement_enabled = False
    c.arena_tactical_enabled = False
    boss = Enemy("Probe", 1000000, 1000000, 0, 0, 0, "spire_walker",
                 x=350, y=270, is_boss=True)
    c.enemies = [boss]
    if module:
        boss.boss_modules = [BossModule("g1", "spire_walker", 0, 0, 20, 100000, 100000)]
        c.set_manual_module(boss, boss.boss_modules[0])
    else:
        c.manual_target = boss
    c._last_combat_center = (100., 270.)
    state.v2.selected.update({k: variant if variant < len(SKILLS[k]) else 0 for k in keys})
    c.champ_skills = [dict(state.skill(k), captain=k=="lunara") for k in keys]
    c.champ_cd = [0.] * len(keys)
    c._champion_v2()
    c.player_hp = c.max_player_hp * .5
    for i in range(len(keys)):
        assert c.activate_champ_skill(i)
    start = time.perf_counter()
    for _ in range(10*fps):
        c.update(1/fps, (100, 270), [(155, 270)])
    elapsed = time.perf_counter()-start
    result = dict(keys=keys, fps=fps, variant=variant, module=module,
                  seconds=10, wall_seconds=round(elapsed, 4),
                  metrics=dict(c._champion_v2().metrics),
                  boss_hp_lost=round(boss.max_hp-boss.hp, 2),
                  module_hp_lost=round(100000-boss.boss_modules[0].hp, 2) if module else 0)
    if transition:
        c._apply_enemy_damage(boss, 2000000, "probe")
        result["transition_started"] = boss.boss_phase_state == "transforming"
        result["actions_cleared"] = not c.champion_actions and not c._champion_v2().shots
        for _ in range(10*fps):
            c.update(1/fps, (100,270), [(155,270)])
        result["phase2"] = boss.boss_phase == 2
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"reports/CHM_V2_PVE_PROBE.json")
    args = parser.parse_args()
    tracemalloc.start()
    rows = [run([key], 30, i) for key in RARITY for i in range(len(SKILLS[key]))]
    rows += [run(["lunara","ingenieur","lyra","nova","kuroi"], fps,
                 module=True, transition=True) for fps in (30,60,144)]
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    args.out.write_text(json.dumps({"note":"Headless PvE updates, enemy actions and main fire disabled to isolate champions; Python allocation peak excludes native surfaces.",
                                    "python_peak_bytes":peak, "runs":rows}, indent=2), encoding="utf-8")
    print(f"{len(rows)} runs, Python peak {peak} bytes")


if __name__ == "__main__":
    main()
