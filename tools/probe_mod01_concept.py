"""Isolated concept probes for MOD-01. No production mode or profile writes.

Run with python -B tools/probe_mod01_concept.py. The combat engine is used with
temporary encounter overrides; this is a bounded sample, not a complete run.
"""
import argparse
import csv
import math
import os
from pathlib import Path
import random
from statistics import median
import sys
import tempfile
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = tempfile.TemporaryDirectory(prefix="mod01_probe_")
os.environ["CS_DATA_DIR"] = DATA.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import boss_phases
import campaign_system as campaign
import pve_system as pve
from skilltree_v2 import arsenal as a
from skilltree_v2.logistics import LOGISTICS_PRESETS

TREES = {"A": ("arsenal", a.PRESETS), "D": ("drone", a.DRONE_PRESETS),
         "B": ("bastion", a.BASTION_PRESETS), "U": ("survival", a.SURVIVAL_PRESETS),
         "K": ("commander", a.COMMANDER_PRESETS), "L": ("logistics", LOGISTICS_PRESETS)}
PROFILES = {
    "early": (1, 5, 6, a.Loadout(player=5)),
    "mid": (7, 65, 24, a.Loadout(cannon=7, drive=7, hull=6, reactor=6, player=30,
                                 hangar=4, shield=5, hull_module=5, repair=5, radar=5)),
    "late": (15, 145, 36, a.Loadout(cannon=15, drive=15, hull=12, reactor=15, player=60,
                                    hangar=15, shield=15, hull_module=15, repair=15, radar=15)),
}
RISKS = ("standard", "storm", "armor", "ranged", "close", "switch", "boss")


def pool(s):
    level = min(60, 12 + 3 * (s - 1))
    return sorted(k for k in campaign.PLANETS[s]["roster"]
                  if k in pve.normal_enemies.PROFILES and k in pve.ENEMY_DATA
                  and float(pve.ENEMY_DATA[k].get("Spawn_Weight", 10)) > 0
                  and int(pve.ENEMY_DATA[k].get("Min_Ship_Level", 1)) <= level)


def boss_total(s, stage):
    kind = campaign.boss_type_for(s, stage)
    hp, damage, _ = pve.encounter_stats_for_stage(stage, s, 0)
    phase = boss_phases.BOSS_PHASES.get(kind)
    second = (phase.phase2_hp if phase and phase.phase2_hp is not None else
              hp * phase.phase2_hp_multiplier if phase else 0)
    return hp + second, damage, hp


def sector_total(s):
    # Retain the sector finale as a reference when a median would erase it.
    middle = median(boss_total(s, t)[0] for t in (5, 10, 15) if campaign.boss_type_for(s, t))
    return max(middle, boss_total(s, 15)[0]) if campaign.boss_type_for(s, 15) else middle


def sector_budget(s):
    # Early Endless should not inherit the entire campaign's boss endurance.
    return .05 + .95 * ((s - 1) / 14) ** 2


def first_boss(kind, sector):
    return next((s, t) for s in range(1, sector + 1) for t in (5, 10, 15)
                if campaign.boss_type_for(s, t) == kind)


def make_combat(s, gear, sp, tree, stage):
    c = pve.PvECombat(is_idle=False, campaign_id=s, stage_id=stage, ship_level=gear.hull)
    ranks = {name: None for name, _ in TREES.values()}
    ranks["logistics"] = {}
    if tree == "mixed90":
        for key, points in (("A", 30), ("D", 24), ("B", 12), ("U", 12), ("K", 6), ("L", 6)):
            name, presets = TREES[key]
            ranks[name] = dict(presets[points])
    elif tree != "none":
        name, presets = TREES[tree]
        ranks[name] = dict(presets[sp])
    main = ranks.pop("arsenal") or {}
    c.enable_arsenal(main, gear, drone_ranks=ranks["drone"], bastion_ranks=ranks["bastion"],
                     survival_ranks=ranks["survival"], commander_ranks=ranks["commander"],
                     logistics_ranks=ranks["logistics"])
    c.logistics_auto = tree in ("L", "mixed90")
    c.is_repeat = True
    c.repair_uses_left = 3
    if tree == "mixed90":
        c.configure_interior_hangar(5, ["hunter", "bomber", "siege", "shield", "jammer", "tech"])
        c.configure_interior_command(5, ["focus", "total", "bastion"])
        c.configure_interior_energy(2, 3, {"allocation": [4, 2, 2],
                                            "defense": ["kinetic", "beam"], "reserve_mode": "field"})
    return c


def controls(c):
    if c.arsenal_runtime.stats.overdrive and c.arsenal_runtime.cooldown_left <= 0:
        c.activate_overdrive()
    if c.bastion_runtime and c.bastion_runtime.energy >= 1.5 and c.bastion_runtime.discharge_cd <= 0:
        c.activate_bastion_discharge()
    telegraph = any(e.is_boss and e.boss_attack_phase == "telegraph" for e in c.enemies)
    if c.shield_guard_cd <= 0 and (telegraph or c.player_hp < .75 * c.max_player_hp):
        c.activate_shield_guard()
    if c.commander_runtime and c.commander_runtime.stats.rank(7) and c.emp_cd <= 0:
        target = next((e for e in c._commander_targets() if c._commander_can_interrupt(e)), None)
        if target:
            c.activate_emp(target)
    if c.survival_runtime and c.repair_uses_left and c.player_hp < .5 * c.max_player_hp:
        c.activate_repair_cell()
    if c.command_room:
        target = next(iter(c._command_targets()), None)
        if target:
            if c.activate_interior_command("total"):
                c.activate_interior_command("focus", target=target)
        if c.energy_room and c.player_hp < .8 * c.max_player_hp:
            c.energy_activate("kinetic")
        if c.shield_guard_cd > 1.5:
            c.activate_hangar_tech("shield")


def run(profile, tree, scenario, risk, seed, fps, limit, tier, wave_override=None):
    s, wave, sp, gear = PROFILES[profile]
    if wave_override is not None:
        wave = wave_override
        s = min(15, 1 + (wave - 1) // 10)
    elif scenario == "normal":
        wave -= 1
    k = wave - 1
    u = 1 - math.exp(-k / 40)
    hn, hb, dn, db = 1 + .65*u, 1 + 1.20*u, 1 + .75*u, 1 + u
    hn *= 1 + .12 * tier; hb *= 1 + .18 * tier
    dn *= 1 + .18 * tier; db *= 1 + .25 * tier
    n = min(24, 4 + min(12, k // 8) + max(0, k - 120) // 80)
    active = min(8, 3 + k // 20 + tier)
    attacks = min(4, 1 + k // 20 + tier, 3 + max(0, k - 300) // 150)
    interval = max(.9, (2.2 - .02*k) * (1 - .08 * tier))
    ids = pool(s)
    ranged = lambda e: bool(pve.normal_enemies.PROFILES[e].projectile)
    available = True
    if risk == "storm":
        n = min(28, n + 4); active = min(8, active + 1); hn *= .90
        interval = max(.9, interval * .85)
    elif risk == "armor":
        n = max(2, n - 2); hn *= 1.25; hb *= 1.15
    elif risk == "ranged":
        available = any(map(ranged, ids))
        active = min(8, active)
    elif risk == "close":
        available = any(not ranged(x) for x in ids)
        active = min(8, active + 1); attacks = min(4, attacks + 1)
    elif risk == "switch":
        available = len(ids) >= 2
    elif risk == "boss":
        n = max(2, n - 3); hb *= 1.10; db *= 1.12
    if not available:
        return None
    random.seed(seed)
    c = make_combat(s, gear, sp, tree, 1 if scenario == "normal" else 15)
    raw_damage = c._apply_player_damage
    scale = dn if scenario == "normal" else db
    def damage(raw, x, y, **kw):
        return raw_damage(raw * scale if kw.get("hostile", True) else raw, x, y, **kw)
    c._apply_player_damage = damage
    original_spawn = c._spawn_single_enemy
    spawned, next_spawn, next_attack = 0, 0., [0.]
    announced, due = False, 0.
    selection = random.Random(f"{seed}:normal:{wave}")
    weights = [max(1, int(pve.ENEMY_DATA[x].get("Spawn_Weight", 10))) for x in ids]
    # Later waves rotate the emphasis without inventing new enemy attacks.
    if k > 150:
        pressure = 1 - math.exp(-(k - 150) / 160)
        emphasis = ((k - 150) // 5) % 3
        pair = {(k // 5) % len(ids), (k // 5 + 1) % len(ids)}
        for i, kind in enumerate(ids):
            matches = (ranged(kind) if emphasis == 0 else
                       not ranged(kind) if emphasis == 1 else i in pair)
            weights[i] *= 1 + pressure * matches
    if scenario == "boss":
        original_spawn()
        e = c.enemies[-1]
        kind = e.enemy_type
        first_s, first_t = first_boss(kind, s)
        first_total, first_dmg, _ = boss_total(first_s, first_t)
        ratio = max(.8, min(1.2, first_total / sector_total(first_s)))
        current_total, _, _ = boss_total(s, 15)
        factor = sector_total(s) * sector_budget(s) * ratio * hb / current_total
        e.hp *= factor; e.max_hp *= factor; e.damage = round(first_dmg)
        c.spawn_queue = 0
    else:
        c.spawn_queue = 1; c.spawn_timer = 1e9

    def spawn_normal():
        nonlocal spawned
        if risk == "ranged":
            preferred = [x for x in ids if ranged(x)]
            kind = (preferred if spawned % 3 != 2 else ids)[spawned % len(preferred if spawned % 3 != 2 else ids)]
        elif risk == "close":
            preferred = [x for x in ids if not ranged(x)]
            kind = (preferred if spawned % 4 != 3 else ids)[spawned % len(preferred if spawned % 4 != 3 else ids)]
        elif risk == "switch":
            kind = ids[0] if spawned < (n + 1) // 2 else ids[1]
        else:
            kind = selection.choices(ids, weights=weights, k=1)[0]
        with patch.object(pve, "normal_spawn_pool", return_value=[(kind, 1)]):
            original_spawn()
        e = c.enemies[-1]
        e.hp *= hn; e.max_hp *= hn
        e.x = 560. + 24 * (spawned % 3)
        spawned += 1

    advance = pve.normal_enemies.advance
    def gated(combat, enemy, cx, cy, dt, previous_player, **kw):
        action = enemy.normal_action
        before = action.stage if action else "approach"
        if before == "approach":
            busy = sum(bool(x.normal_action and x.normal_action.stage == "attack")
                       for x in combat.enemies if not x.is_boss)
            kw["attacks_enabled"] = busy < attacks and combat.combat_time + 1e-9 >= next_attack[0]
        result = advance(combat, enemy, cx, cy, dt, previous_player, **kw)
        if before == "approach" and enemy.normal_action and enemy.normal_action.stage == "attack":
            next_attack[0] = combat.combat_time + .45
        return result

    dt = 1 / fps
    result = "timeout"
    with patch.object(pve.SFX, "play"), patch.object(pve.normal_enemies, "advance", side_effect=gated):
        for frame in range(round(limit * fps)):
            now = frame * dt
            if scenario == "normal" and spawned < n:
                waiting_for_clear = risk == "switch" and spawned == (n + 1) // 2 and c.enemies
                if (not announced and now + 1e-9 >= next_spawn
                        and len(c.enemies) < active and not waiting_for_clear):
                    announced, due = True, now + .8
                if announced and now + 1e-9 >= due:
                    spawn_normal()
                    announced = False
                    next_spawn = now + max(0., interval - .8)
                    c.spawn_queue = int(spawned < n)
            controls(c)
            c.update(dt, (100., 270.), [(155., 270.)])
            if c.is_defeated or c.stage_cleared:
                result = "loss" if c.is_defeated else "win"
                break
    seconds = (frame + 1) * dt
    return (profile, tree, scenario, risk, tier, seed, fps, result, round(seconds, 2),
            round(c.max_player_hp, 1), round(100 * c.player_hp / c.max_player_hp, 2),
            round(c.cannon_dps(boss=scenario == "boss"), 2), round(c.drone_dps(), 2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1901)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--limit", type=float, default=180)
    parser.add_argument("--tier", type=int, choices=(0, 1, 2), default=0)
    parser.add_argument("--profile", choices=tuple(PROFILES))
    parser.add_argument("--tree", choices=("none", *TREES))
    parser.add_argument("--scenario", choices=("normal", "boss"))
    parser.add_argument("--risk", choices=RISKS)
    parser.add_argument("--wave", type=int, help="Override the sampled wave")
    parser.add_argument("--mixed", action="store_true", help="Test the 90-SP mix and interior")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    out = csv.writer(sys.stdout)
    out.writerow(("profile", "tree", "scenario", "risk", "tier", "seed", "fps", "result", "seconds",
                  "max_hp", "hull_pct", "cannon_dps_theory", "drone_dps_theory"))
    cases = [(p, t, s, "standard") for p in PROFILES for t in ("none", *TREES)
             for s in ("normal", "boss")]
    if args.tier == 0:
        cases += [("mid", "none", s, r) for r in RISKS[1:] for s in ("normal", "boss")]
    if args.wave is not None and args.wave < 1:
        parser.error("--wave must be positive")
    if args.mixed:
        cases = [("late", "mixed90", s, "standard") for s in ("normal", "boss")]
    if args.pilot:
        cases = [("early", "none", "normal", "standard"), ("early", "none", "boss", "standard"),
                 ("mid", "L", "normal", "standard"), ("late", "A", "boss", "standard")]
    if args.risk and args.risk != "standard" and not (args.mixed or args.pilot):
        cases = [(args.profile or "mid", args.tree or "none", s, args.risk)
                 for s in ("normal", "boss")]
    if args.profile:
        cases = [case for case in cases if case[0] == args.profile]
    if args.tree:
        cases = [case for case in cases if case[1] == args.tree]
    if args.scenario:
        cases = [case for case in cases if case[2] == args.scenario]
    if args.risk:
        cases = [case for case in cases if case[3] == args.risk]
    for case in cases:
        row = run(*case, args.seed, args.fps, args.limit, args.tier, args.wave)
        if row:
            out.writerow(row)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
