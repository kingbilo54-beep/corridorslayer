"""Experimental MOD-01 rules and real headless PvE probes. No save writes.

Run with python -B tools/probe_mod01_v2.py --help. Rules are proposals only.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import random
from statistics import median
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
# Each worker receives its own empty data directory before importing game code.
_data = tempfile.TemporaryDirectory(prefix="mod01_v2_probe_")
os.environ["CS_DATA_DIR"] = _data.name
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import campaign_system as campaign
import pve_system as pve
from champion_v2 import RARITY, XP
from summon_system import SummonSystem
from skilltree_v2 import arsenal
from tools.probe_mod01_concept import (PROFILES, TREES, boss_total, controls, make_combat,
                                       pool, sector_budget, sector_total)

WAVES = (10, 25, 50, 100, 200, 500, 1000)
RISKS = ("standard", "storm", "armor", "ranged", "close", "switch", "boss")


def rules(wave, pressure=0):
    """Fixed encounter rules. No player values enter these expressions."""
    if wave < 1 or pressure not in (0, 1, 2):
        raise ValueError("Invalid wave or pressure")
    k = (wave - 1) / 100
    z = math.log1p(k)
    hp = (1 + .35*z + .65*k**1.35) * (1 + .15*pressure)
    damage = (1 + .30*z + .85*k**1.45) * (1 + .20*pressure)
    count = min(24, 4 + int(2.5*math.log2(1 + wave/10)) + wave//100)
    active = min(6, 3 + int(math.log2(1 + wave/40)))
    slots = min(4, 1 + int(math.log2(1 + wave/20)) + pressure)
    interval = max(.8, 2.4/(1 + .18*math.log1p(wave/20)) / (1 + .08*pressure))
    tail = max(0, (wave-150)/100)
    hp *= 1 + .025*tail**2
    damage *= 1 + .006*tail**2
    period = 10 if wave <= 200 else 5
    return dict(hp=hp, damage=damage, boss_hp=hp*(1+.025*(wave//50)),
                boss_damage=damage*(1+.06*(wave//50)), count=count, active=active,
                slots=slots, interval=interval, period=period, boss=(wave % period == 0))


def risk_rules(base, risk):
    r = dict(base)
    if risk == "storm":
        r.update(count=min(28, r['count']+4), hp=r['hp']*.90,
                 interval=max(.8, r['interval']*.85))
    elif risk == "armor":
        r.update(count=max(2, r['count']-2), hp=r['hp']*1.25, boss_hp=r['boss_hp']*1.15)
    elif risk == "ranged":
        pass  # composition only
    elif risk == "close":
        r['slots'] = min(4, r['slots']+1)
    elif risk == "switch":
        pass
    elif risk == "boss":
        r.update(count=max(2, r['count']-3), boss_hp=r['boss_hp']*1.10,
                 boss_damage=r['boss_damage']*1.12)
    elif risk != "standard":
        raise ValueError(risk)
    return r


def boss_references(sector):
    # Latest already introduced encounter per archetype, in stable order.
    refs = {}
    for s in range(1, sector+1):
        for stage in (5, 10, 15):
            kind = campaign.boss_type_for(s, stage)
            if kind:
                refs[kind] = (s, stage)
    return [refs[k] for k in sorted(refs)]


def campaign_baseline():
    """Actual repeat-mission reference, without Endless reward overrides."""
    rows = []
    for profile, (sector, _, sp, gear) in PROFILES.items():
        for seed in (1901, 1729):
            for stage in (3, 15):
                random.seed(seed)
                c = make_combat(sector, gear, sp, 'none', stage)
                with patch.object(pve.SFX, 'play'):
                    for frame in range(180 * 30):
                        controls(c)
                        c.update(1/30, (100., 270.), [(155., 270.)])
                        if c.is_defeated or c.stage_cleared:
                            break
                rows.append(dict(profile=profile, sector=sector, seed=seed, stage=stage,
                                 result='loss' if c.is_defeated else 'win' if c.stage_cleared else 'timeout',
                                 seconds=round((frame+1)/30, 2), credits=round(c.credits),
                                 cores=c.data_cores_earned,
                                 hull_pct=round(100*c.player_hp/c.max_player_hp, 2)))
    return rows


def checkpoint_supply(c, index, ready, has_rooms):
    """Proposed supply policy, applied only after a living boss clear."""
    c._heal_player(.05*c.max_player_hp, "checkpoint")
    choices = []
    if c.player_hp < .70*c.max_player_hp:
        choices.append(("repair", lambda: c._heal_player(.10*c.max_player_hp, "checkpoint")))
    if c.energy_room:
        from interior_energy import SYSTEMS
        for key in sorted(c.energy_room.charges):
            room = c.energy_room
            if room.charges[key] < SYSTEMS[key].charges:
                choices.append(("defense", lambda k=key: room.charges.__setitem__(k, room.charges[k]+1)))
                break
    if has_rooms and c.repair_uses_left < 3 and c.repair_uses_left >= 0:
        choices.append(("cell", lambda: setattr(c, "repair_uses_left", c.repair_uses_left+1)))
    if has_rooms and c.room_scan_charges < 5:
        choices.append(("scan", lambda: setattr(c, "room_scan_charges", c.room_scan_charges+1)))
    if c.research.loadout.get("ammo"):
        from research_combat import MODE_LIMIT
        if c.research.ammo_left < MODE_LIMIT.get(c.research.mode, 3):
            choices.append(("ammo", lambda: setattr(c.research, "ammo_left", c.research.ammo_left+1)))
    if c.command_room and c.command_room.points <= 80:
        choices.append(("command", lambda: setattr(c.command_room, "points", c.command_room.points+20)))
    for key, apply in choices:
        if index >= ready.get(key, 0):
            apply()
            ready[key] = index + 2
            return key
    return None


def run_case(task):
    profile, tree, seed, wave_start, wave_end, risk, pressure, fps, limit, champions, *extra = task
    sector, _, sp, gear = PROFILES[profile]
    random.seed(seed)
    c = make_combat(sector, gear, sp, "mixed90" if tree == "mixed66" else tree, 3)
    if tree == "mixed66":
        c.enable_arsenal(dict(arsenal.PRESETS[30]), gear,
                         drone_ranks=dict(arsenal.DRONE_PRESETS[24]),
                         bastion_ranks=dict(arsenal.BASTION_PRESETS[12]))
        c.logistics_auto = False
    c.ng_plus = extra[0] if extra else (3 if tree == "mixed90" else 0)
    if champions:
        c.max_player_hp *= 1.12
        c.player_hp = c.max_player_hp
        c._captain_hull_factor = 1.12
        state = SummonSystem()
        keys = ("lunara", "ingenieur", "lyra", "nova", "kuroi")
        for key in keys:
            state.v2.stars[key], state.v2.xp[key] = 5, XP[80]
        c.champ_skills = [dict(state.skill(k), captain=k == "lunara") for k in keys]
        c.champ_cd = [0.] * len(keys)
    if tree not in ("mixed90", "mixed66"):
        c.repair_uses_left = 0
    else:
        c.room_scan_charges = 5
    ids = pool(sector)
    refs = boss_references(sector)
    dt = 1/fps
    rows = []
    original_spawn = c._spawn_single_enemy
    advance = pve.normal_enemies.advance
    next_attack = [0.]
    supply_ready, checkpoints = {}, 0
    with patch.object(pve.SFX, "play"):
        for wave in range(wave_start, wave_end+1):
            r = risk_rules(rules(wave, pressure), risk)
            boss = r['boss']
            selection = random.Random(f"{seed}:wave:{wave}")
            if boss:
                index = wave//10 if wave <= 200 else 20 + (wave-200)//5
                c.campaign_id, c.stage_id = refs[(index-1 + seed) % len(refs)]
            else:
                c.campaign_id, c.stage_id = sector, 3
            c.stage_cleared = False
            c.spawn_timer = 1e9
            spawned, next_spawn, elapsed = 0, 0., 0.
            next_attack[0] = c.combat_time
            c.spawn_queue = 1
            if boss:
                original_spawn()
                e = c.enemies[-1]
                ref_hp, ref_damage, _ = boss_total(c.campaign_id, c.stage_id)
                ref_sector_hp = sector_total(c.campaign_id)
                ratio = max(.8, min(1.2, ref_hp/ref_sector_hp))
                entry_budget = .015 if sector == 1 else sector_budget(sector)
                target_hp = sector_total(sector)*entry_budget*ratio
                _, sector_damage, _ = boss_total(sector, 15)
                _, ref_sector_damage, _ = boss_total(c.campaign_id, 15)
                damage_ratio = max(.8, min(1.2, ref_damage/ref_sector_damage))
                e.hp *= target_hp/ref_hp*r['boss_hp']
                e.max_hp = e.hp
                e.damage = max(1, round(sector_damage*damage_ratio*r['boss_damage']))
                c.spawn_queue = 0
            ranged = lambda key: bool(pve.normal_enemies.PROFILES[key].projectile)
            role = [x for x in ids if ranged(x) == (risk == "ranged")]
            if risk in ("ranged", "close") and not role:
                raise ValueError("Challenge requires a matching enemy role")
            if risk == "switch" and len({ranged(x) for x in ids}) < 2:
                raise ValueError("Challenge requires both enemy roles")
            def gated(combat, enemy, cx, cy, step, previous_player, **kw):
                action = enemy.normal_action
                before = action.stage if action else "approach"
                if before == "approach":
                    busy = sum(bool(x.normal_action and x.normal_action.stage == "attack")
                               for x in combat.enemies if not x.is_boss)
                    kw['attacks_enabled'] = busy < r['slots'] and combat.combat_time >= next_attack[0]
                result = advance(combat, enemy, cx, cy, step, previous_player, **kw)
                if before == "approach" and enemy.normal_action and enemy.normal_action.stage == "attack":
                    next_attack[0] = combat.combat_time + .45
                return result
            # The campaign settles command debt at every stage end. Endless
            # settles it only at a boss checkpoint, never between normal waves.
            from contextlib import nullcontext
            room = c.command_room
            settle = room.settle if room else None
            debt_gate = (patch.object(room, 'settle', side_effect=lambda pay: settle(pay) if boss else 0)
                         if room else nullcontext())
            with patch.object(pve.normal_enemies, "advance", side_effect=gated), debt_gate:
                for frame in range(round(limit*fps)):
                    elapsed = (frame+1)*dt
                    waiting = risk == 'switch' and spawned == (r['count']+1)//2 and bool(c.enemies)
                    if (not boss and spawned < r['count'] and elapsed >= next_spawn
                            and len(c.enemies) < r['active'] and not waiting):
                        if risk in ("ranged", "close") and role:
                            kind = selection.choice(role if spawned % 3 != 2 else ids)
                        elif risk == "switch":
                            second = spawned >= (r['count']+1)//2
                            kind = selection.choice([x for x in ids if ranged(x) == second])
                        else:
                            kind = selection.choices(ids, weights=[max(1, float(pve.ENEMY_DATA[x].get('Spawn_Weight', 10))) for x in ids])[0]
                        with patch.object(pve, 'normal_spawn_pool', return_value=[(kind, 1)]):
                            original_spawn()
                        e = c.enemies[-1]
                        e.hp *= r['hp']; e.max_hp *= r['hp']
                        e.damage = max(1, round(e.damage*r['damage']))
                        # Short approach for a fixed arena; real attack AI and collision remain enabled.
                        e.x = 560. + 24*(spawned % 3)
                        spawned += 1
                        next_spawn = elapsed + r['interval']
                        c.spawn_queue = int(spawned < r['count'])
                    controls(c)
                    if champions:
                        for i in range(len(c.champ_skills)):
                            if c.enemies and c.champ_cd[i] <= 0:
                                c.activate_champ_skill(i)
                    c.update(dt, (100., 270.), [(155., 270.)])
                    if c.is_defeated or c.stage_cleared:
                        break
            outcome = 'loss' if c.is_defeated else 'win' if c.stage_cleared else 'timeout'
            rows.append(dict(wave=wave, boss=boss, result=outcome, seconds=round(elapsed, 2),
                             hull_pct=round(100*c.player_hp/c.max_player_hp, 2),
                             credits=round(c.credits), cores=c.data_cores_earned))
            if outcome == "win" and boss and wave_end > wave_start:
                checkpoints += 1
                rows[-1]["supply"] = checkpoint_supply(c, checkpoints, supply_ready,
                                                       tree in ("mixed90", "mixed66"))
                rows[-1]["next_hull_pct"] = round(100*c.player_hp/c.max_player_hp, 2)
            if outcome != 'win':
                break
    return dict(profile=profile, tree=tree, seed=seed, start=wave_start, end=wave_end,
                ng_plus=c.ng_plus,
                risk=risk, pressure=pressure, fps=fps, champions=champions, waves=rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT/'reports/MOD_01_PVE_V2.json')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--suite', choices=('pilot', 'samples', 'continuous', 'extended', 'challenges', 'campaign'), default='pilot')
    p.add_argument('--limit', type=float, default=180)
    args = p.parse_args()
    if args.suite == 'campaign':
        args.out.write_text(json.dumps(dict(suite='campaign', results=campaign_baseline()), indent=2),
                            encoding='utf-8')
        return
    if args.suite == 'pilot':
        tasks = [(p, 'none', 1901, w, w, 'standard', 0, 30, args.limit, False)
                 for p in PROFILES for w in (10, 1000)]
    elif args.suite == 'samples':
        tasks = [(p, 'none', seed, w, w, 'standard', 0, 30, args.limit, False)
                 for p in PROFILES for seed in (1901, 1729) for w in WAVES]
        tasks += [('mid', tree, 1901, w, w, 'standard', 0, 30, args.limit, False)
                  for tree in TREES for w in (50, 200)]
        tasks += [('late', 'mixed90', 1901, w, w, 'standard', 2, 30, args.limit, True)
                  for w in (200, 500, 1000)]
        tasks += [('mid', 'none', 1901, 50, 50, risk, 0, 30, args.limit, False)
                  for risk in RISKS[1:]]
    elif args.suite == 'continuous':
        tasks = [(p, 'mixed90' if p == 'late' else 'none', seed, 1, 100,
                  'standard', 0, 30, args.limit, p == 'late')
                 for p in PROFILES for seed in (1901, 1729)]
    elif args.suite == 'challenges':
        tasks = [('mid', 'none', seed, w, w, risk, 0, 30, args.limit, False)
                 for seed in (1901, 1729) for w in (49, 50) for risk in RISKS]
    else:
        tasks = [('late', 'mixed90', seed, 1, 1000, 'standard', 0, 30, args.limit, True)
                 for seed in (1901, 1729)]
        tasks += [('late', 'mixed90' if ng >= 3 else 'mixed66', 1901, w, w, 'standard', pressure, 30, args.limit, True, ng)
                  for w in (200, 500, 1000) for pressure in (1, 2) for ng in (0, 1, 5)]
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(run_case, task) for task in tasks]
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(f"{len(results)}/{len(tasks)} {result['profile']} {result['start']}-{result['end']} "
                  f"{result['waves'][-1]['result']}", flush=True)
    results.sort(key=lambda x: (x['profile'], x['tree'], x['seed'], x['start'], x['risk']))
    args.out.write_text(json.dumps(dict(note='Experimental real PvE updates; fixed ship position, automated skills, '
        'shortened normal approach, no manual dodge. Credits/cores are raw engine counters, not proposed payouts.',
        suite=args.suite, results=results), indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
