"""Compare legal 6/18-SP solo trees in ordinary campaign waves, without saves."""
import argparse
import csv
import os
from pathlib import Path
import random
import sys
import tempfile
from collections import Counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pve_system as pve
import normal_enemy_combat as normal_enemies
from combat_test_arena import ArenaCombat
from skilltree_v2 import Profile, ProgressEvidence, SkillService, load_catalog
from skilltree_v2.arsenal import Loadout
from upgrade_unlocks import HULL_GATES, MODULE_GATES

TREES = ("A", "D", "B", "U", "K", "L")
EARLY = {
    "A": {"A1": 2, "A2": 2, "A4": 1}, "D": {"D1": 3, "D2": 3},
    "B": {"B1": 1, "B2": 3, "B5": 1}, "U": {"U1": 3, "U3": 3},
    "K": {"K1": 3, "K3": 3}, "L": {"L1": 3, "L2": 3},
}
MID = {p: {p+"1": 3, p+"2": 2, p+"3": 2, p+"4": 2, p+"5": 2, p+"8": 1}
       for p in TREES}
PROFILES = {
    6: (1, Loadout(player=8, hull=2, cannon=3, shield=2, hull_module=3,
                    reactor=1, drive=1, hangar=1, radar=2, repair=1)),
    18: (3, Loadout(player=23, hull=5, cannon=6, shield=4, hull_module=4,
                     reactor=4, drive=4, hangar=4, radar=5, repair=5)),
}
STAGES = (6, 8, 9)


def build_ranks(budget, tree, stage):
    if tree == "none":
        return {}
    sector, ship = PROFILES[budget]
    service = SkillService(load_catalog())
    bosses = frozenset((s, t) for s, t in service.catalog.awards.bosses
                       if s < sector or (s == sector and t < stage))
    progress = ProgressEvidence(ship.player, frozenset((0, s) for s in range(1, sector)), bosses)
    ranks = (EARLY if budget == 6 else MID)[tree]
    profile = service.commit_draft(Profile("stage-10-sandbox", progress), ranks)
    _, spent = service.validate(profile)
    if spent != budget:
        raise ValueError(f"{tree} spends {spent}, expected {budget}")
    return dict(profile.ranks)


def check_equipment(budget):
    sector, ship = PROFILES[budget]
    completed = 15 * (sector - 1) + min(STAGES) - 1
    modules = dict(kanonen=ship.cannon, schild=ship.shield, huelle=ship.hull_module,
                   reaktor=ship.reactor, antrieb=ship.drive, hangar=ship.hangar,
                   radar=ship.radar, reparatur=ship.repair)
    def meets(gate):
        return (ship.player >= gate.player and completed >= gate.stages
                and sector - 1 >= gate.sectors
                and all(modules[k] >= v for k, v in gate.modules))
    for level in range(2, ship.hull + 1):
        if not meets(HULL_GATES[level]):
            raise ValueError(f"Unreachable hull {level}")
    for level in modules.values():
        for target in range(2, level + 1):
            if not meets(MODULE_GATES[target]):
                raise ValueError(f"Unreachable module {target}")


def projectile_eta(combat):
    eta = float("inf")
    for p in combat.projectiles:
        if (p.kind == "enemy" and not p.cancelled and p.vx < -.1
                and abs(p.y - 270.) <= 27.):
            t = (p.x - 135.) / (-p.vx * p.speed)
            if t >= 0:
                eta = min(eta, t)
    return eta


def visible_threat(combat):
    """Use the same visible projectile/strike warning policy for every build."""
    if projectile_eta(combat) <= .20:
        return True
    for enemy in combat.enemies:
        action = enemy.normal_action
        spec = normal_enemies.PROFILES.get(enemy.enemy_type)
        if not action or action.stage != "attack" or not spec or spec.projectile:
            continue
        until_contact = spec.duration * spec.contact_first / normal_enemies.FRAME_COUNT - action.elapsed
        if 0 <= until_contact <= .20:
            return True
    return False


def central_effect(tree, budget, a, d, b, u, k, l, bonus):
    if tree == "A":
        return ("A4 Treffer", a["side_hits"]) if budget == 6 else ("A8 Salven", a["cadence_salvos"])
    if tree == "D":
        return ("D1/D2 Drohnentreffer", d["hits"]) if budget == 6 else ("D8 Synchronfenster", d["sync_salvos"])
    if tree == "B":
        return "B5 Entladungen", b["discharges"]
    if tree == "U":
        return ("U3 Impulsschaden", u["pulse_damage"]) if budget == 6 else ("U8 Brückenschaden", u["bridge_damage"])
    if tree == "K":
        return ("K1 Marken", k["marks"]) if budget == 6 else ("K8 Ketten", k["chain_triggers"])
    if tree == "L":
        return ("L2 Ladungen", l["charges_gained"]) if budget == 6 else ("L5 Ausgaben", l["spend_activations"])
    return "Kontrolle", 0


def run_one(budget, tree, stage, seed, fps, limit, spawn_reference):
    sector, ship = PROFILES[budget]
    ranks = build_ranks(budget, tree, stage)
    random.seed(seed)
    c = ArenaCombat(is_idle=False, campaign_id=sector, stage_id=stage,
                    ship_level=ship.hull, ng_plus=0, is_repeat=False)
    c.enable_arsenal(ranks if tree == "A" else {}, ship,
                     drone_ranks=ranks if tree == "D" else None,
                     bastion_ranks=ranks if tree == "B" else None,
                     survival_ranks=ranks if tree == "U" else None,
                     commander_ranks=ranks if tree == "K" else None,
                     logistics_ranks=ranks if tree == "L" else None)
    c.v2_radar_level = c.economy_radar = ship.radar
    if c.logistics_runtime:
        c.economy_stats = c.logistics_runtime.stats
        c.logistics_auto = True
    if c.commander_runtime:
        c.commander_runtime.assist = True
    c.economy_rng.seed(seed + 100000)
    c.economy_base_rng.seed(seed + 200000)
    spawn_count = 0
    spawn_rng = random.Random(f"interval:{seed}:{sector}:{stage}")
    original_spawn = c._spawn_single_enemy
    def spawn():
        nonlocal spawn_count
        state = random.getstate()
        try:
            random.seed(f"enemy:{seed}:{sector}:{stage}:{spawn_count}")
            original_spawn()
        finally:
            random.setstate(state)
        enemy = c.enemies[-1]
        identity = (enemy.enemy_type, round(enemy.base_y, 4))
        key = (sector, stage, seed, spawn_count)
        if key in spawn_reference and spawn_reference[key] != identity:
            raise AssertionError(f"Different spawn for {key}")
        spawn_reference[key] = identity
        spawn_count += 1
    c._spawn_single_enemy = spawn
    healed = Counter()
    original_heal = c._heal_player
    def heal(amount, source, *args, **kwargs):
        value = original_heal(amount, source, *args, **kwargs)
        healed[source] += value
        return value
    c._heal_player = heal
    guarded = Counter()
    original_hit = c._apply_player_damage
    def hit(raw, x, y, **kwargs):
        shield_active = c.shield_guard_timer > 0
        before = c.arena_metrics["shield_damage_prevented"]
        value = original_hit(raw, x, y, **kwargs)
        if shield_active or c.bastion_runtime:
            guarded["absorbed"] += c.arena_metrics["shield_damage_prevented"] - before
        return value
    c._apply_player_damage = hit
    dt = 1. / fps
    with patch.object(pve.SFX, "play"):
        for frame in range(round(limit * fps)):
            if visible_threat(c):
                # When learned, use the tree's active evasion before the
                # common shield. The base ship uses the same warning cue.
                evaded = c.dodge_timer > 0
                if (c.commander_runtime and c.commander_runtime.stats.rank(3)
                        and c.shield_guard_timer <= 0 and not evaded):
                    evaded = c.activate_dodge(-1)
                if not evaded and c.shield_guard_cd <= 0:
                    c.activate_shield_guard()
            if c.arsenal_runtime.stats.overdrive:
                c.activate_overdrive()
            b = c.bastion_runtime
            if b and b.stats.rank(5) and b.energy >= min(1.5, b.stats.capacity):
                c.activate_bastion_discharge()
            previous_spawns = spawn_count
            hp_before = c.player_hp
            loss_before = c.arena_metrics["damage_taken"]
            healing_before = sum(healed.values())
            c.update(dt, (100., 270.), [(155., 270.)])
            # The legacy regeneration path writes HP directly. Count only its
            # actual clamped gain after subtracting explicitly observed heals.
            if not c.survival_runtime:
                gain = (c.player_hp - hp_before
                        + c.arena_metrics["damage_taken"] - loss_before
                        - (sum(healed.values()) - healing_before))
                healed["direct_regen"] += max(0., gain)
            # Use the normal campaign interval distribution with a separate
            # random stream so combat decisions cannot change the wave schedule.
            if spawn_count != previous_spawns and c.spawn_queue > 0:
                c.spawn_timer = spawn_rng.uniform(1., 2.5) * pve.campaign_spawn_mult(sector)
            if c.is_defeated or c.stage_cleared:
                break
    elapsed = (frame + 1) * dt
    a = c.arsenal_runtime.metrics
    d = c.drone_runtime.metrics if c.drone_runtime else Counter()
    b = c.bastion_runtime.metrics if c.bastion_runtime else Counter()
    u = c.survival_runtime.metrics if c.survival_runtime else Counter()
    k = c.commander_runtime.metrics if c.commander_runtime else Counter()
    l = c.logistics_runtime.metrics if c.logistics_runtime else Counter()
    bonus = c.economy_metrics["kill_credits"] - c.economy_metrics["baseline_kill_credits"]
    label, uses = central_effect(tree, budget, a, d, b, u, k, l, bonus)
    return {
        "budget": budget, "tree": tree, "sector": sector, "stage": stage, "seed": seed,
        "fps": fps, "result": "loss" if c.is_defeated else "win" if c.stage_cleared else "timeout",
        "seconds": round(elapsed, 3), "hp_pct": round(100 * c.player_hp / c.max_player_hp, 2),
        "spawned": spawn_count, "kills": int(c.economy_metrics["eligible_kills"]),
        "central": label, "central_value": round(uses, 3), "central_used": int(uses > 0),
        "bonus_credits": round(bonus, 2), "bonus_cores": c.economy_metrics["bonus_cores"],
        "shield_absorbed": round(guarded["absorbed"], 2),
        "bastion_prevented": round(max(0., b["prevented"] - b["raw"] *
                                        min(.45, .03 * (ship.shield - 1))), 2),
        "healing": round(sum(healed.values()), 2),
        "dodge_successes": k["dodges"],
        "hp_lost": round(c.arena_metrics["damage_taken"], 2), "rescues": u["rescues"],
        "logistics_spends": l["spend_activations"], "logistics_salvage": l["salvage_windows"],
        "drone_intercepts": d["intercepts"], "prevented_drone_raw": round(d["prevented_raw"], 2),
        "damage_cannon": round(c.arena_metrics["cannon_damage"], 2),
        "damage_drone": round(c.arena_metrics["drone_damage"], 2),
        "damage_skills": round(b["discharge_damage"] + b["reflection_damage"] +
                               u["bridge_damage"] + u["pulse_damage"] +
                               k["chain_damage"] + k["signal_damage"] + l["damage"], 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1901, 1902, 1903])
    parser.add_argument("--stages", type=int, nargs="+", choices=STAGES, default=STAGES)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--limit", type=float, default=120.)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.fps < 1 or args.limit <= 0:
        parser.error("fps and limit must be positive")
    rows, spawn_reference = [], {}
    with tempfile.TemporaryDirectory(prefix="cs_stage10_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        for budget in PROFILES:
            check_equipment(budget)
            for stage in args.stages:
                for seed in args.seeds:
                    for tree in ("none", *TREES):
                        rows.append(run_one(budget, tree, stage, seed, args.fps,
                                            args.limit, spawn_reference))
            print(f"{budget} SP abgeschlossen ({len(rows)} Läufe)", flush=True)
        with args.out.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
