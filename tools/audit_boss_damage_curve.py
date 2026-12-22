"""Measure campaign boss damage through the real PvE update loop."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import csv
import json
import os
from pathlib import Path
import random
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import boss_phases
import campaign_system
import enemy_damage_balance as balance
import pve_system as pve
from module_system import FortressModules
from hull_progression import maximum_hp
from rpg_progression import PlayerProgress
from skill_tree import SkillTree
from tools.audit_enemy_damage_balance import defend
from tools.simulate_upgrade_unlocks import build_combat

DT = 1 / 30


def build(sector, stage, profile, snapshot):
    modules = FortressModules(persistence_enabled=False)
    player = PlayerProgress()
    if profile == "fixed":
        player.level = 30
        modules.cosmetic_hull = 6
        for module in modules.modules.values():
            module.level = min(7, module.max_level)
        combat = build_combat(modules, player, sector, stage)
        combat.ship_collision_level = modules.ship_hull_level
        return combat
    load = snapshot[(sector, stage)]
    player.level = load["player"]
    modules.cosmetic_hull = load["ship"]
    for key, level in load["modules"].items():
        modules.get(key).level = level
    combat = build_combat(modules, player, sector, stage)
    combat.ship_collision_level = modules.ship_hull_level
    skills = SkillTree(persistence_enabled=False)
    skills.levels = dict(load.get("skills", {}))
    skills.apply_to_combat(combat)
    mods = skills.modifiers()
    amp = 1 + mods.get("gear_amp", 0)
    bonus = player.stat_bonuses()["dmg_pct"]
    combat.gear_mods["dmg_pct"] = (combat.gear_mods["dmg_pct"] - bonus) * amp + bonus
    for key in ("crit_chance", "drone_dmg_pct", "credit_pct", "core_chance"):
        combat.gear_mods[key] *= amp
    combat.gear_mods["dr_pct"] = min(.45, .03 * (modules.get("schild").level - 1) * amp)
    combat.max_player_hp = maximum_hp(modules.ship_hull_level, modules.get("huelle").level,
                                      combat.mod("hp_pct", 0), mods.get("hp_flat", 0))
    combat.player_hp = combat.max_player_hp
    return combat


def phase(enemy):
    return 2 if enemy.boss_phase == 2 or enemy.enraged else 1


def source(frame, enemy):
    if frame.f_code.co_name == "_ship_damage" and frame.f_back:
        frame = frame.f_back
    local = frame.f_locals
    function = frame.f_code.co_name
    if function == "update" and isinstance(local.get("p"), projectile_class):
        p = local["p"]
        return getattr(p, "_audit_attack", p.projectile_type)
    if function == "_update_dreadmaw_special":
        return "dreadmaw_drain"
    if function == "_resolve_spire_beam":
        return "spire_weapon"
    if function == "_update_spire_walker":
        return "spire_stomp"
    if function == "_update_armadillo_cycle":
        return "armadillo_roll"
    action = local.get("action")
    if getattr(action, "key", None):
        return action.key
    if "b" in local and isinstance(local["b"], pve.BossBomb):
        return "legacy_bomb"
    if "s" in local and isinstance(local["s"], pve.BossSpike):
        return "legacy_spike"
    return getattr(enemy, "boss_attack_key", "") or frame.f_code.co_name


projectile_class = pve.Projectile


def run(sector, stage, profile, snapshot, mode, form, seconds, seed):
    random.seed(seed)
    combat = build(sector, stage, profile, snapshot)
    combat._spawn_single_enemy()
    enemy = combat.boss_ref
    combat.spawn_queue = 0
    combat.spawn_timer = 100000
    if mode == "rate":
        combat.main_fire_enabled = False
        combat.hangar_level = 1
        combat.skill_mods = {}
        combat.max_player_hp = combat.player_hp = 1e9
        enemy.x = pve.BOSS_HOLD_X.get(enemy.enemy_type, 440.)
        enemy.y = 270
        enemy.hp = enemy.max_hp = 1e9
        if form == 2:
            if boss_phases.phase_config(enemy):
                enemy.hp = 0
                pve.begin_depletion(enemy)
                pve.advance_phase(enemy, enemy.boss_phase_duration + 1)
            else:
                enemy.hp = enemy.max_hp * .49

    events = []
    tick = 0
    original_damage = combat._apply_player_damage
    def damage(raw, x, y, *, continuous=False):
        caller = sys._getframe(1)
        name = source(caller, enemy)
        applied = original_damage(raw, x, y, continuous=continuous)
        events.append((tick * DT, phase(enemy), name, float(raw), float(applied), continuous))
        return applied
    combat._apply_player_damage = damage

    def projectile(*args, **kwargs):
        p = projectile_class(*args, **kwargs)
        if p.kind == "enemy":
            frame = sys._getframe(1)
            action = frame.f_locals.get("action")
            owner = frame.f_locals.get("e") or frame.f_locals.get("enemy") or enemy
            special = getattr(owner, "dreadmaw_state", None)
            special_key = ("dreadmaw_absorption_discharge" if special and
                           special.stage == "discharge" else "")
            p._audit_attack = (special_key or getattr(action, "key", "") or
                getattr(owner, "boss_attack_key", "") or p.projectile_type)
        return p

    with patch.object(pve, "Projectile", projectile):
        for tick in range(round(seconds / DT)):
            if mode == "fight":
                defend(combat, enemy)
                if profile == "reachable" and combat.overdrive_cd <= 0 and combat._in_player_range(enemy):
                    combat.activate_overdrive()
            combat.update(DT, center=(100, 270), cannon_positions=[(130, 270)]
                          if mode == "fight" else [])
            if combat.is_defeated or combat.stage_cleared:
                break
    elapsed = (tick + 1) * DT
    groups = defaultdict(list)
    for event in events:
        groups[(event[1], event[2])].append(event)
    attacks = []
    for (phase_id, key), hits in sorted(groups.items()):
        exposures = []
        for t, _, _, raw, applied, continuous in hits:
            if continuous and exposures and t - exposures[-1][0] <= .12 and exposures[-1][3]:
                last, r, a, _ = exposures[-1]
                exposures[-1] = (t, r + raw, a + applied, True)
            else:
                exposures.append((t, raw, applied, continuous))
        attacks.append(dict(phase=phase_id, attack=key, ticks=len(hits),
                            exposures=len(exposures),
                            raw=sum(h[3] for h in hits), applied=sum(h[4] for h in hits),
                            max_raw_tick=max(h[3] for h in hits),
                            max_applied_tick=max(h[4] for h in hits),
                            max_raw_exposure=max(h[1] for h in exposures),
                            max_applied_exposure=max(h[2] for h in exposures)))
    raw = sum(e[3] for e in events)
    applied = sum(e[4] for e in events)
    bins = defaultdict(float)
    for t, _, _, _, value, _ in events:
        bins[int(t)] += value
    cfg = pve.boss_cfg_for(sector, stage)
    return dict(sector=sector, stage=stage, boss=cfg["type"], profile=profile,
                mode=mode, form=form, base=cfg["damage"],
                sector_mult=pve.boss_campaign_dmg_mult(sector),
                base_scale=balance.boss_base_scale(sector, stage),
                ng_mult=1., phase_mult=balance.phase_damage_multiplier(cfg["type"]),
                player_max_hp=round(combat.max_player_hp, 2),
                reduction=round(combat.mod("dr_pct", 0), 4),
                seconds=round(elapsed, 2), won=bool(combat.stage_cleared),
                died=bool(combat.is_defeated), remaining_hp=round(combat.player_hp, 2),
                raw=round(raw, 2), applied=round(applied, 2),
                peak_raw_tick=round(max((e[3] for e in events), default=0), 2),
                peak_applied_tick=round(max((e[4] for e in events), default=0), 2),
                applied_per_min=round(applied * 60 / elapsed, 2),
                peak_second=round(max(bins.values(), default=0), 2), attacks=attacks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", default="reports/progression_final_verified_seed1901.json")
    parser.add_argument("--out", required=True)
    parser.add_argument("--seed", type=int, default=821)
    parser.add_argument("--profiles", nargs="+", choices=("fixed", "reachable"),
                        default=("fixed", "reachable"))
    parser.add_argument("--modes", nargs="+", choices=("fight", "rate"), default=("fight", "rate"))
    parser.add_argument("--seconds", type=float, default=240.)
    parser.add_argument("--rate-seconds", type=float, default=75.)
    parser.add_argument("--baseline", action="store_true",
                        help="Disable this pass's boss curve and archetype adjustment")
    args = parser.parse_args()
    data = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    snapshot = {(a["sector"], a["stage"]): a["loadout"] for a in data["attempts"]
                if a["won"] and not a["repeat"] and a["stage"] in (5, 10, 15)}
    if len(snapshot) != 45:
        raise ValueError("The campaign snapshot must contain all 45 successful encounters")
    rows = []
    with ExitStack() as stack:
        if args.baseline:
            stack.enter_context(patch.object(pve, "_with_boss_damage_reference",
                                             side_effect=lambda cfg, sector: cfg))
            stack.enter_context(patch.object(balance, "BOSS_LATE_CAMPAIGN_MULT", {}))
            stack.enter_context(patch.object(balance, "BOSS_PHASE_FORM_FACTORS", {}))
        for sector, planet in sorted(campaign_system.PLANETS.items()):
            for stage, kind in sorted(planet["bosses"].items()):
                if kind is None:
                    continue
                for profile in args.profiles:
                    for mode in args.modes:
                        for form in ((1, 2) if mode == "rate" else (0,)):
                            rows.append(run(sector, stage, profile, snapshot, mode, form,
                                            args.rate_seconds if mode == "rate" else args.seconds,
                                            args.seed))
                print(f"{sector}/{stage} measured", flush=True)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    fields = [k for k in rows[0] if k != "attacks"]
    with path.with_suffix(".csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
