"""Short, isolated 30 Hz comparisons. No game data or persistent state is written."""
from contextlib import ExitStack
from dataclasses import replace
import json
from pathlib import Path
import random
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_build_diversity as builds
from tools.probe_mod01_concept import make_combat
import pve_system as pve
from endgame_combat import Director
from endgame import Mission
from skilltree_v2.arsenal import Loadout

MID = Loadout(hull=8, cannon=9, drive=10, shield=10, hull_module=13,
              reactor=9, hangar=10, radar=10, repair=11, player=24)
LATE = Loadout(hull=10, cannon=11, drive=12, shield=12, hull_module=18,
               reactor=11, hangar=12, radar=12, repair=13, player=40)
MAX = replace(builds.GEAR["r12"], cannon=15, drive=15, reactor=15, hangar=15,
              shield=15, hull_module=27, repair=15, radar=15)
R9 = replace(MID, hull=9, cannon=10, shield=11, hull_module=14, player=32)


def full_nexus(_tree):
    """Use the same 90 SP allocation as the interior energy comparison."""
    catalog = builds.load_catalog()
    service = builds.SkillService(catalog)
    evidence = builds.ProgressEvidence(60, frozenset((cycle, sector) for cycle in range(3)
                                                     for sector in range(1, 16)), catalog.awards.bosses)
    ranks = {}
    for key, points in zip(("A", "D", "B", "U", "K", "L"), (36, 24, 12, 6, 6, 6)):
        ranks.update(builds.TREES[key][1][points])
    profile = service.commit_draft(builds.Profile("probe", evidence), ranks)
    assert service.validate(profile)[1] == 90
    return {name: {k: v for k, v in ranks.items() if k.startswith(key)}
            for key, (name, _) in builds.TREES.items()}


def champions(c):
    for i, skill in enumerate(c.champ_skills):
        if skill["key"] != "ingenieur" or c.player_hp < c.max_player_hp * .8:
            c.activate_champ_skill(i)


def run(gear, sector, tree="A", points=24, ng=0, high=False, guard=True,
        seed=1901, area=5, precision=True, skills=True):
    random.seed(seed)
    with ExitStack() as stack:
        stack.enter_context(patch.object(pve.SFX, "play", return_value=False))
        if gear == MAX:
            stack.enter_context(patch.dict(builds.GEAR, r12=gear))
            if tree == "full":
                stack.enter_context(patch.object(builds, "allocation", full_nexus))
            c = builds.configure(tree, "r12")
            c.campaign_id, c.stage_id, c.ng_plus = sector, 15, ng
        else:
            c = make_combat(sector, gear, points, tree, 15)
            c.ng_plus = ng
        c.spawn_queue = 1
        c.spawn_timer = 0.
        if high:
            Director(Mission(area, 6, 1, ng, precision)).start(c)
        metrics, damage = builds.instrument(c)
        for tick in range(120*30):
            boss = c.boss_ref
            if boss and guard:
                if high and c.endgame_director.rift_pressure and not (precision and area == 5):
                    remaining = c.endgame_director.rift_pressure[0]
                    if remaining <= .35:
                        c.activate_shield_guard()
                state = boss.mantis_state or boss.dreadmaw_state
                if high and area in (1, 3):
                    c.main_fire_enabled = not (state and state.stage in ("prepare", "hold", "active"))
                if high and area == 2:
                    target = next((m for m in boss.boss_modules if not m.destroyed), None)
                    if target and c._in_player_range(boss):
                        c.set_manual_module(boss, target)
                if (boss.boss_sequence_key == "centaur_charge" and boss.boss_attack_phase == "fire"
                        or boss.boss_attack_phase == "telegraph" and boss.enemy_type != "astral_centaur"
                        or boss.armadillo_state == "rolling" and boss.armadillo_timer <= .55):
                    c.activate_shield_guard()
            if boss and gear == MAX and skills and c._in_player_range(boss):
                champions(c)
            c.update(1/30, (120, 270), [(150, 270)])
            if c.stage_cleared or c.is_defeated:
                break
        stats = c.arsenal_runtime.stats
        return (round(c.max_player_hp), round(stats.main_damage), round(stats.drone.damage),
                round(c.combat_time, 2), "W" if c.stage_cleared else "L" if c.is_defeated else "T",
                round(100*c.player_hp/c.max_player_hp, 3), round(metrics["applied"]),
                round(metrics["prevented"]), {k: round(v) for k,v in damage.items()},
                bool(high and c.endgame_director.precision_passed))


def replay_winners():
    from tools.economy_v3_boss_probe import run as replay
    path = Path(__file__).resolve().parents[1] / "reports" / "ECON_V3_BOSS_SNAPSHOTS.json"
    rows = [row for row in json.loads(path.read_text(encoding="utf-8")) if row["seed"] == 1901]
    for row in rows:
        row["snapshots"] = {"15:1": row["snapshots"]["15:1"]}
    with patch.object(pve.SFX, "play", return_value=False):
        for result in replay(rows):
            print("R9 replay", result["strategy"], result["control"], result["won"],
                  result["seconds"], result["hp"])


if __name__ == "__main__":
    replay_winners()
    for gear in (R9, LATE, MAX):
        print("Final", gear.hull, run(gear, 15))
    for tree in ("A", "B", "D", "full"):
        for ng in (0, 10):
            for guard in (False, True):
                print("High", tree, ng, guard, run(MAX, 15, tree, ng=ng, high=True, guard=guard))
    for area in range(1, 6):
        print("NG+10", area, run(MAX, 15, high=True, ng=10, area=area))
    for guard in (False, True):
        print("R10 High", guard, run(LATE, 15, high=True, guard=guard))
