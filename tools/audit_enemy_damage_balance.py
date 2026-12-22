"""Incoming-damage audit using the real PvE update loop and disposable state.

The baseline switch disables only this balance pass. It does not reproduce an
older game version. No player fire is used, so results describe exposure to a
surviving enemy, not the damage expected in a won encounter.
"""
import argparse
import contextlib
import csv
import json
import os
import random
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("CS_DATA_DIR", tempfile.mkdtemp(prefix="cs_damage_audit_"))

import campaign_system
import enemy_damage_balance as balance
import normal_enemy_combat as normal
import pve_system as pve
from hull_progression import maximum_hp
from upgrade_unlocks import HULL_GATES

# Hull module, ship hull, shield module, repair module.
BUILDS = {"early": (1, 1, 1, 1), "mid": (5, 5, 6, 5),
          "late": (10, 10, 12, 10)}
REFINED_GUARD = False
PLAYER_LEVELS = {}
LEGACY = {"skitter": ("needle", 1, 0), "lancer": ("laser", 1, 0),
    "interceptor": ("needle", 2, 8), "stalker": ("pulse", 3, 24),
    "medusa": ("laser", 3, 32), "carrier": ("orb", 4, 38),
    "eye": ("orb", 1, 0), "crystal": ("ice", 5, 52),
    "shard": ("shard", 2, 10), "wraith": ("phase", 1, 0),
    "husk": ("rocket", 1, 0), "hive": ("plasma", 3, 28)}

@contextlib.contextmanager
def baseline(enabled):
    with contextlib.ExitStack() as stack:
        if enabled:
            stack.enter_context(patch.object(balance, "BOSS_BASE_SCALE", 1.0))
            stack.enter_context(patch.object(balance, "boss_base_scale", return_value=1.0))
            stack.enter_context(patch.object(balance, "BOSS_PHASE_ESCALATION", 1.0))
            stack.enter_context(patch.object(balance, "boss_hit_scale", return_value=1.0))
            stack.enter_context(patch.object(balance, "normal_hit_damage", side_effect=lambda k, d: d))
            stack.enter_context(patch.object(balance, "legacy_boss_effect_scale", return_value=1.0))
        yield

def legacy_advance(combat, enemy, cx, cy, dt, previous_player, **kwargs):
    if enemy.hp <= 0 or dt <= 0:
        return
    enemy.attack_cooldown -= dt
    enemy.x = max(400., enemy.x - enemy.speed * dt)
    enemy.y = enemy.base_y
    enemy.anim_state = "idle"
    if enemy.attack_cooldown <= 0:
        enemy.attack_cooldown = random.uniform(*pve.ENEMY_BEHAVIOR[enemy.enemy_type]["cd"])
        combat._fire_normal_attack(enemy, cx, cy)

def make_enemy(kind, sector, stage, boss, phase):
    if boss:
        hp, damage, _ = pve.boss_stats_for_stage(stage, sector)
        enemy = pve.Enemy(kind, hp, hp, int(damage), 0, 0, kind,
            x=pve.BOSS_HOLD_X.get(kind, 400), y=270, is_boss=True)
        enemy.base_y = 270
        enemy.boss_sequence_wait = .35
        enemy.atk_cd = 0
        if kind == "spire_walker":
            pve.configure_spire_generators(enemy)
        if phase == 2:
            if pve.phase_config(enemy):
                enemy.hp = 0
                pve.begin_depletion(enemy)
                pve.advance_phase(enemy, enemy.boss_phase_duration + 1)
            else:
                enemy.enraged = True
                enemy.damage = int(enemy.damage * balance.phase_damage_multiplier())
        return enemy
    data = pve.ENEMY_DATA[kind]
    damage = (float(data.get("Base_Damage", 5))
              + stage * float(data.get("Damage_Add_Per_Stage", 2)))
    damage *= (pve.BAL_ENEMY_DMG * pve.stage_late_dmg_factor(stage)
               * pve.campaign_dmg_mult(sector))
    enemy = pve.Enemy(kind, 100000, 100000, balance.normal_hit_damage(kind, int(damage)),
                      float(data.get("Base_Speed", 50)), 0, kind,
                      x=400, y=270, attack_cooldown=0)
    enemy.base_y = 270
    return enemy

def defend(combat, enemy):
    approaching = any(p.kind == "enemy" and 0 < p.x - 100 < 100
                      for p in combat.projectiles)
    action = normal.PROFILES.get(enemy.enemy_type) if not enemy.is_boss else None
    normal_window = (action and (not REFINED_GUARD or not action.projectile) and enemy.normal_action and enemy.normal_action.stage == "attack"
                     and .12 <= enemy.normal_action.elapsed <= .3)
    sequence = pve.authored_bosses.current_sequence(enemy) if enemy.is_boss else None
    boss_window = (sequence and (not REFINED_GUARD or sequence.kind != "projectile") and 0 <= (sequence.active_start - sequence.first) / sequence.fps
                   - enemy.boss_sequence_elapsed <= .22)
    special = (enemy.is_boss and
               (enemy.armadillo_state == "windup" and enemy.armadillo_timer < .25
                or enemy.spire_state == "charging" and enemy.spire_timer < .25
                or enemy.dreadmaw_state and enemy.dreadmaw_state.stage == "prepare"
                and enemy.dreadmaw_state.action == "drain"))
    if approaching or normal_window or boss_window or special:
        combat.activate_shield_guard()
    # Dodge is only used when the shipped game actually unlocks it.
    if pve.TACTICAL_ABILITY_UNLOCKS.get("dodge", False) and (normal_window or boss_window):
        combat.activate_dodge(-1)

def simulate(kind, sector, stage, boss, phase, build, guarded, rate):
    random.seed(821)
    enemy = make_enemy(kind, sector, stage, boss, phase)
    combat = pve.PvECombat(False, campaign_id=sector, stage_id=stage)
    combat.spawn_queue = 0
    combat.spawn_timer = 100000
    combat.enemies = [enemy]
    if boss:
        combat.boss_ref = enemy
    hull, ship, shield, repair = BUILDS[build]
    import rpg_config
    hp_bonus = (rpg_config.player_level_bonuses(PLAYER_LEVELS[build])["hp_pct"]
                if build in PLAYER_LEVELS else 0.0)
    hp = maximum_hp(ship, hull, hp_bonus)
    combat.max_player_hp = 1e9 if rate else hp
    combat.player_hp = combat.max_player_hp
    combat.ship_collision_level = ship
    combat.gear_mods = {"dr_pct": min(.45, .03 * (shield - 1))}
    combat.repair_level = repair
    hits = []
    tick = 0
    combat.record_player_damage_taken = lambda raw, applied: hits.append(
        (tick / 30, float(raw), float(applied)))
    seconds = 60 if rate else 180
    for tick in range(seconds * 30):
        if guarded:
            defend(combat, enemy)
        combat.update(1 / 30, (100, 270), [])
        if combat.player_hp <= 0:
            break
    elapsed = (tick + 1) / 30
    bins = {}
    for t, _raw, applied in hits:
        i = int(t)
        bins[i] = bins.get(i, 0.) + applied
    return {"hp": hp, "base_damage": enemy.damage,
            "seconds": round(elapsed, 2), "died": combat.player_hp <= 0,
            "raw": round(sum(x[1] for x in hits), 2),
            "applied": round(sum(x[2] for x in hits), 2),
            "peak_1s": round(max(bins.values(), default=0), 2),
            "max_tick": round(max((x[2] for x in hits), default=0), 2)}

def normal_location(kind, target):
    choices = [i for i, p in campaign_system.PLANETS.items()
               if kind in p.get("roster", ())]
    return min(choices, key=lambda x: (abs(x - target), x))

def main():
    global REFINED_GUARD
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, help="CSV output path")
    parser.add_argument("--boss-only", action="store_true")
    parser.add_argument("--normal-only", action="store_true")
    parser.add_argument("--legacy-normal", action="store_true")
    parser.add_argument("--matched", action="store_true", help="Use progression-matched hull and module levels for bosses")
    parser.add_argument("--all-builds", action="store_true", help="Test all three builds against each boss archetype")
    args = parser.parse_args()
    REFINED_GUARD = args.matched or args.all_builds
    if args.all_builds:
        BUILDS.update({"early": (3, 3, 3, 2), "mid": (7, 7, 8, 6),
                       "late": (12, 10, 12, 10)})
    scenarios = []
    if not args.boss_only:
        for kind in normal.PROFILES:
            for build, target, stage in (("early", 1, 4), ("mid", 8, 9), ("late", 15, 14)):
                scenarios.append((kind, normal_location(kind, target), stage, False, 1, build))
    if args.all_builds:
        scenarios = [item for item in scenarios if not item[3]]
        encounters = {}
        for sector, planet in sorted(campaign_system.PLANETS.items()):
            for stage, kind in sorted(planet.get("bosses", {}).items()):
                if kind is None:
                    continue  # Elite encounters are not bosses.
                encounters.setdefault(kind, []).append((sector, stage))
        for kind, choices in sorted(encounters.items()):
            sector, stage = choices[len(choices) // 2]
            for phase in (1, 2):
                for build in ("early", "mid", "late"):
                    scenarios.append((kind, sector, stage, True, phase, build))
    elif not args.normal_only:
        for sector, planet in sorted(campaign_system.PLANETS.items()):
            for stage, kind in sorted(planet.get("bosses", {}).items()):
                if kind is None:
                    continue
                build = "early" if sector <= 3 else "mid" if sector <= 9 else "late"
                if args.matched:
                    cleared = (sector - 1) * 15 + stage - 1
                    ship = max([1] + [level for level, gate in HULL_GATES.items()
                                      if gate.stages <= cleared and gate.sectors <= sector - 1])
                    hull = shield = min(15, ship + 1)
                    repair = max(1, ship - 1)
                    build = f"R{ship}_H{hull}_S{shield}_Rep{repair}"
                    BUILDS[build] = (hull, ship, shield, repair)
                for phase in (1, 2):
                    scenarios.append((kind, sector, stage, True, phase, build))
    rows = []
    for kind, sector, stage, boss, phase, build in scenarios:
        for before in (True, False):
            with baseline(before):
                for guarded in (False, True):
                    legacy_specs = {k: dict(projectile=v[0], count=v[1], spread=v[2],
                        motion="homing" if k in ("carrier", "eye") else "straight")
                        for k, v in LEGACY.items()}
                    use_legacy = args.legacy_normal and before and not boss
                    with (patch.object(normal, "advance", legacy_advance) if use_legacy
                          else contextlib.nullcontext()), (patch.object(pve, "ENEMY_ATTACKS", legacy_specs)
                          if use_legacy else contextlib.nullcontext()):
                        rate = simulate(kind, sector, stage, boss, phase, build, guarded, True)
                        life = simulate(kind, sector, stage, boss, phase, build, guarded, False)
                    rows.append(dict(kind=kind, sector=sector, stage=stage, boss=boss,
                        phase=phase, build=build, balance="before" if before else "after",
                        guarded=guarded, hp=life["hp"], base_damage=rate["base_damage"],
                        raw_per_min=rate["raw"], applied_per_min=rate["applied"],
                        peak_1s=rate["peak_1s"], max_tick=rate["max_tick"],
                        survival_seconds=life["seconds"], died=life["died"]))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} rows written to {args.out}")

if __name__ == "__main__":
    main()
