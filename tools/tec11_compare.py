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
import hull_progression as hull
import rpg_config as cfg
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
OLD_HP, OLD_CANNON = hull.armor_bonus, cfg.cannon_base_damage
R9 = replace(MID, hull=9, cannon=10, shield=11, hull_module=14, player=32)


def armor(level):
    return OLD_HP(level) if level <= 15 else round(OLD_HP(15) * 1.20**(min(27, level)-15))


def cannon(level, base, factor):
    return OLD_CANNON(min(level, 11), base, factor) * 1.45**max(0, level-11)


def armor_c(level):
    if level <= 18:
        return armor(level)
    return round(armor(18) * 1.10**(min(27, level)-18))


def variant(stack, curve):
    stack.enter_context(patch.object(pve.SFX, "play", return_value=False))
    if curve == "A":
        return
    if curve not in ("B", "C"):
        raise ValueError(curve)
    stack.enter_context(patch.object(hull, "armor_bonus", armor_c if curve == "C" else armor))
    stack.enter_context(patch.object(cfg, "cannon_base_damage", cannon))
    stack.enter_context(patch.object(pve, "cannon_base_damage", cannon))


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
        curve="A", seed=1901, pressure=False, area=5, precision=True, skills=True):
    random.seed(seed)
    with ExitStack() as stack:
        variant(stack, curve)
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
        if pressure and high and area == 5:
            apply = c._apply_player_damage
            def incoming(raw, x, y, **context):
                boss = c.boss_ref
                if boss and context.get("source") is boss:
                    if context.get("attack_kind") == "contact" and boss.boss_sequence_key == "centaur_charge":
                        raw *= 3
                    elif context.get("attack_kind") == "area" and context.get("event_id", (None,))[0] == "end_phase":
                        raw *= 3
                return apply(raw, x, y, **context)
            c._apply_player_damage = incoming
        metrics, damage = builds.instrument(c)
        for tick in range(120*30):
            boss = c.boss_ref
            if boss and guard:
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
    with ExitStack() as stack:
        variant(stack, "C")
        for result in replay(rows):
            print("R9 replay", result["strategy"], result["control"], result["won"],
                  result["seconds"], result["hp"])


if __name__ == "__main__":
    replay_winners()
    for curve in "ABC":
        for gear, sector in ((R9, 15), (LATE, 15), (MAX, 15)):
            print("Final", curve, gear.hull, run(gear, sector, curve=curve))
        for tree in ("A", "B", "D"):
            for guard in (False, True):
                print("High", curve, tree, guard, run(MAX, 15, tree, ng=10, high=True,
                      curve=curve, guard=guard, pressure=curve != "A"))
        print("High R10", curve, run(LATE, 15, high=True, curve=curve, pressure=curve != "A"))
    print("NG+1 R10", run(LATE, 15, ng=1))
    for curve in "AC":
        for skills in (False, True):
            print("Champion", curve, skills, run(MAX, 15, high=True, ng=10, curve=curve,
                  skills=skills))
    for curve in "AC":
        for guard in (True, False):
            print("Full", curve, guard, run(MAX, 15, tree="full", high=True, ng=10, curve=curve,
                  guard=guard, pressure=curve == "C"))
    for area in range(1, 6):
        print("No tactics", area, run(MAX, 15, high=True, ng=10, area=area, guard=False, curve="C"))
        print("Live", area, run(MAX, 15, high=True, ng=10, area=area))
        for ng in (0, 10):
            print("Precision", area, ng, run(MAX, 15, "A", ng=ng, high=True, area=area,
                  curve="C", pressure=True))
    for guard in (False, True):
        for tree in ("A", "B"):
            print("High normal pressure", tree, guard, run(MAX, 15, tree, ng=10, high=True,
                  guard=guard, curve="C"))
    for seed in (1901, 1902, 1903):
        for guard in (False, True):
            print("R10 High", seed, guard, run(LATE, 15, high=True, guard=guard, curve="C",
                  pressure=True, seed=seed))
