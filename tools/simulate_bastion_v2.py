"""Disposable Bastion PvE comparisons. Controlled pressure is explicitly labelled."""
import argparse
import csv
import os
import random
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import campaign_system
import pve_system as pve
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal as a

PROFILES = ('early', 'mid', 'late')
BUILDS = ('none', 'arsenal', 'drones', 'bastion', 'arsenal+bastion', 'drones+bastion',
          'arsenal+drones', 'three-90')
SCENARIOS = ('normal', 'group', 'boss', 'modules', 'phase', 'beam', 'heavy')
POLICIES = ('passive', 'early', 'precise', 'late')
PARTIAL = {'B1': 2, 'B2': 3, 'B3': 3, 'B4': 2, 'B5': 2, 'B6': 1}


def skill_pairs():
    base = {
        'B1': {}, 'B2': {}, 'B3': {}, 'B4': {'B1': 2, 'B2': 2},
        'B5': {'B1': 2, 'B2': 2}, 'B6': {'B1': 2, 'B3': 2},
        'B7': {'B1': 3, 'B2': 3, 'B3': 2, 'B4': 2},
        'B8': {'B1': 3, 'B2': 3, 'B3': 2, 'B5': 2},
        'B9': {'B1': 3, 'B2': 3, 'B3': 2, 'B6': 2},
        'B10': {k: v for k, v in a.BASTION_PRESETS[36].items() if k != 'B10'},
    }
    for key, before in base.items():
        after = dict(before, **{key: 1})
        a.validate_bastion_build(before)
        a.validate_bastion_build(after)
        yield key, before, after


def incoming_eta(combat):
    """Approximate visible incoming straight projectiles for the manual policy."""
    eta = float('inf')
    for p in combat.projectiles:
        if p.kind != 'enemy' or p.vx >= -.1 or abs(p.y-270) > 27:
            continue
        t = (p.x-135) / (-p.vx*p.speed)
        if t >= 0:
            eta = min(eta, t)
    return eta


def run(profile, build, scenario, policy, fps=60, ranks=None, limit=40., seed=1729):
    random.seed(seed)
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = profile
    arena.arsenal_enabled = True  # Clean equipment reference even for the unskilled control.
    arena.arsenal_ranks = dict(a.PRESETS[36]) if build in ('arsenal','arsenal+bastion','arsenal+drones','three-90') else {}
    arena.drone_enabled = build in ('drones','drones+bastion','arsenal+drones','three-90')
    arena.drone_ranks = dict(a.DRONE_PRESETS[36]) if arena.drone_enabled else {}
    arena.bastion_enabled = True  # B0 retains identical hull and incoming-damage accounting.
    if ranks is not None:
        arena.bastion_ranks = a.validate_bastion_build(ranks)
    elif build == 'three-90':
        arena.bastion_ranks = a.validate_bastion_build(PARTIAL)
    else:
        arena.bastion_ranks = dict(a.BASTION_PRESETS[36]) if 'bastion' in build else {}
    if not arena._budget_ok('bastion', arena.bastion_ranks):
        raise ValueError('Illegal total budget')
    arena.campaign = {'early':1, 'mid':8, 'late':15}[profile]
    arena.stage = {'early':5, 'mid':10, 'late':15}[profile]
    if scenario in ('normal','group'):
        arena.selected_kind = 'normal'
        arena.selected_id = campaign_system.PLANETS[arena.campaign]['roster'][0]
        arena.enemy_count = 1 if scenario == 'normal' else 4
    else:
        arena.selected_kind = 'boss'
        if scenario == 'modules': arena.campaign, arena.stage = 2, 10
        if scenario == 'phase': arena.campaign, arena.stage = 2, 5
        if scenario in ('beam','heavy'): arena.campaign, arena.stage = 2, 5
        arena.selected_id = pve.boss_cfg_for(arena.campaign, arena.stage)['type']
    arena.reset()
    arena.spawn()
    c, dt = arena.combat, 1/fps
    b = c.bastion_runtime
    boss = c.boss_ref
    initial_hp = c.player_hp
    next_pressure = 3. if scenario == 'heavy' else 4.
    beam_end, beam_id = 0., 0
    next_late = None
    if c.drone_runtime and c.drone_runtime.stats.rank(5): c.toggle_fleet_formation()
    with patch.object(pve.SFX, 'play'):
        for frame in range(round(limit*fps)):
            t = frame*dt
            if policy == 'early' and c.shield_guard_cd <= 0:
                c.activate_shield_guard()
            elif policy in ('precise','late'):
                eta = incoming_eta(c)
                if scenario in ('beam','heavy'):
                    eta = min(eta, next_pressure-t if next_pressure >= t else float('inf'))
                if policy == 'precise' and 0 <= eta <= .20 and c.shield_guard_cd <= 0:
                    c.activate_shield_guard()
                if policy == 'late' and ((next_late is not None and t >= next_late) or eta <= .005):
                    if c.shield_guard_cd <= 0: c.activate_shield_guard()
                    next_late = None
            if policy != 'passive' and b.energy >= 1.5 and b.discharge_cd <= 0:
                c.activate_bastion_discharge()
            if arena.arsenal_enabled and arena.arsenal_ranks and policy != 'passive':
                if c.arsenal_runtime.cooldown_left <= 0: c.activate_overdrive()
            if scenario == 'modules' and boss and (not c.manual_module or c.manual_module.destroyed):
                module = next((m for m in boss.boss_modules if not m.destroyed and m.attackable), None)
                if module: c.set_manual_module(boss, module)
                else: c.manual_target = c.manual_module = None
            # Controlled pressure supplements real boss actions. Each beam shares
            # one attack ID; heavy strikes enter the same incoming-damage path.
            if scenario in ('beam','heavy') and boss and boss.hp > 0 and not pve.phase_locked(boss):
                if t + 1e-9 >= next_pressure:
                    if scenario == 'heavy':
                        c._apply_player_damage(.35*initial_hp, 100, 270, source=boss,
                            attack_id=(id(boss), 'qa-heavy', beam_id), event_id=('qa-heavy', beam_id))
                        next_late = t + .05
                        next_pressure += 6.; beam_id += 1
                    else:
                        beam_end = t + 3.
                        next_late = t + .05
                        next_pressure += 8.; beam_id += 1
                if scenario == 'beam' and t < beam_end:
                    c._apply_player_damage(.10*initial_hp*dt, 100, 270, continuous=True,
                        source=boss, attack_id=(id(boss), 'qa-beam', beam_id))
            c.update(dt, (100,270), [(155,270)])
            if c.player_hp <= 0 or c.stage_cleared: break
    seconds = (frame+1)*dt
    ar, br = c.arsenal_runtime.metrics, b.metrics
    dr = c.drone_runtime.metrics if c.drone_runtime else {}
    return dict(profile=profile, build=build, scenario=scenario, policy=policy, fps=fps, seed=seed,
        result='win' if c.stage_cleared else 'loss' if c.player_hp <= 0 else 'timeout',
        seconds=round(seconds,4), hp_max=round(initial_hp,3), hp_end=round(c.player_hp,3),
        reference_dps=round(b.stats.reference_dps,3),
        main_dps=round(sum(ar[k] for k in ('main_damage','side_damage','arsenal_pierce_damage','arsenal_splash_damage'))/seconds,3),
        drone_dps=round((dr.get('damage',0)+dr.get('strike_damage',0))/seconds,3),
        bastion_dps=round((br['reflection_damage']+br['discharge_damage'])/seconds,3),
        raw=round(br['raw'],3), prevented=round(br['prevented'],3), absorbed=round(br['absorbed'],3),
        barrier_absorbed=round(br['barrier_absorbed'],3), hp_lost=round(br['hp_lost'],3),
        energy_stored=round(br['energy_stored'],4), energy_paid=round(br['energy_paid'],4),
        energy_overflow=round(br['energy_overflow'],4), energy_discarded=round(br['energy_discarded_on_discharge'],4),
        reflect=round(br['reflection_damage'],3), precision=br['precision_blocks'],
        shield_activations=br['shield_activations'], barriers=br['barrier_activations'],
        discharges=br['discharges'], discharge=round(br['discharge_damage'],3))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=('matrix','fps','skills','presets'), default='matrix')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--limit', type=float, default=40.)
    p.add_argument('--replace-qa-output', action='store_true')
    args = p.parse_args()
    if args.output.exists() and not args.replace_qa_output: raise FileExistsError(args.output)
    if args.mode == 'matrix':
        jobs = [(pr, bu, sc, po, 60, None, '') for pr in PROFILES for bu in BUILDS
                for sc in SCENARIOS for po in POLICIES]
    elif args.mode == 'fps':
        jobs = [(pr, 'bastion', sc, po, fps, None, '') for pr in PROFILES
                for sc in ('boss','beam','heavy') for po in POLICIES for fps in (30,60,144)]
    elif args.mode == 'skills':
        jobs = [('mid','bastion',sc,po,60,r,f'{key}-{state}') for key, before, after in skill_pairs()
                for state,r in (('before',before),('after',after)) for sc in ('group','heavy')
                for po in ('passive','precise')]
    else:
        jobs = [('mid','bastion','group','precise',60,r,f'{sp}SP') for sp,r in a.BASTION_PRESETS.items()]
    rows = []
    for pr,bu,sc,po,fps,r,label in jobs:
        row = run(pr,bu,sc,po,fps,r,args.limit)
        row['case'] = label
        rows.append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w' if args.replace_qa_output else 'x', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    print(f'{len(rows)} Gefechte: {args.output}')


if __name__ == '__main__': main()
