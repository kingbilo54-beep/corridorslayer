"""Short, isolated PvE checks. No save files or production rewards."""
from dataclasses import replace
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_build_diversity as builds
from endgame import Mission
from endgame_combat import Director


def run(build, area, precision=True, gear="r12", grade=1, active=True):
    random.seed(1901)
    c = builds.configure(build, gear)
    director = Director(Mission(area, 6, grade, 0, precision))
    director.start(c)
    for tick in range(120 * 30):
        boss = c.boss_ref
        if boss and active:
            state = boss.mantis_state or boss.dreadmaw_state
            c.main_fire_enabled = not (state and state.stage in ("prepare", "hold", "active")
                                        and area in (1, 3))
            if area == 2 and boss.boss_modules:
                target = next((m for m in boss.boss_modules if not m.destroyed), None)
                if target and c._in_player_range(boss):
                    c.set_manual_module(boss, target)
            if ((boss.boss_sequence_key == "centaur_charge" and boss.boss_attack_phase == "fire")
                    or (boss.armadillo_state == "rolling" and boss.armadillo_timer <= .55)):
                c.activate_shield_guard()
            if not precision:
                builds.controls(c)
        c.update(1/30, (120, 270), [(150, 270)])
        if c.stage_cleared or c.is_defeated:
            break
    return (build, area, c.stage_cleared, round(c.combat_time, 2),
            round(100*c.player_hp/c.max_player_hp, 4), director.precision_passed,
            director.failed, director.pressure_hits)


if __name__ == "__main__":
    builds.GEAR["r12"] = replace(builds.GEAR["r12"], cannon=15, drive=15, reactor=15,
                                 hangar=15, shield=15, hull_module=27, repair=15, radar=15)
    for key in builds.KEYS:
        print(run(key, 5), flush=True)
        print(run(key, 5, active=False), flush=True)
    for area in range(1, 5):
        print(run("A", area), flush=True)
    builds.GEAR["r9"] = replace(builds.GEAR["r9"], hull=10, cannon=11, drive=12, shield=12,
                                     hull_module=18, reactor=11, hangar=12, repair=13, radar=12)
    print(run("A", 5, False, "r9", 0), flush=True)
    print(run("A", 5, False, "r12", 1), flush=True)
    print(run("A", 5, False, "r12", 0), flush=True)
