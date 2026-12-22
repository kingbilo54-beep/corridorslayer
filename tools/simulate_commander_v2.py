"""Deterministic, disposable PvE arena comparisons for Commander v2."""
import argparse
import csv
import itertools
import os
import random
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

_data = tempfile.TemporaryDirectory(prefix='cs_commander_sim_', ignore_cleanup_errors=True)
os.environ['CS_DATA_DIR'] = _data.name
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import campaign_system
import pve_system as pve
from combat_test_arena import CombatTestArena
from skilltree_v2 import arsenal as a

PRESETS = {'A': a.PRESETS, 'D': a.DRONE_PRESETS, 'B': a.BASTION_PRESETS,
           'U': a.SURVIVAL_PRESETS, 'K': a.COMMANDER_PRESETS}
BUILDS = ['none'] + list(PRESETS) + [''.join(p) for p in itertools.combinations(PRESETS, 2)]
PROFILES = {'early': (1, 5), 'mid': (8, 10), 'late': (15, 15)}


def configure(build, profile, scenario, champions, ranks=None):
    arena = CombatTestArena(SimpleNamespace())
    arena.arsenal_equipment = profile
    arena.commander_enabled = True  # opt-in, also supplies identical champion interpretation
    arena.commander_champions = champions
    arena.commander_lab = 1 if scenario == 'scan' else 0
    arena.campaign, arena.stage = PROFILES[profile]
    for key, attr in [('A','arsenal'), ('D','drone'), ('B','bastion'), ('U','survival'), ('K','commander')]:
        setattr(arena, attr+'_enabled', key in build)
        setattr(arena, attr+'_ranks', dict(PRESETS[key][36]) if key in build else {})
    arena.commander_enabled = True
    if ranks is not None:
        arena.commander_ranks = a.validate_commander_build(ranks)
    if scenario in ('normal', 'group'):
        arena.selected_kind = 'normal'
        arena.selected_id = campaign_system.PLANETS[arena.campaign]['roster'][0]
        arena.enemy_count = 1 if scenario == 'normal' else 4
    else:
        arena.selected_kind = 'boss'
        if scenario == 'modules': arena.campaign, arena.stage = 2, 10
        if scenario in ('phase', 'control', 'scan', 'endurance'): arena.campaign, arena.stage = 2, 5
        arena.selected_id = pve.boss_cfg_for(arena.campaign, arena.stage)['type']
    arena.reset(); arena.spawn()
    return arena


def run(build, profile, scenario, strategy, champions='none', fps=60, limit=90., ranks=None, seed=1729):
    random.seed(seed)
    arena = configure(build, profile, scenario, champions, ranks)
    c, boss = arena.combat, arena.combat.boss_ref
    k = c.commander_runtime
    k.assist = strategy == 'assisted'
    if scenario == 'endurance' and boss:
        # A long control test, with no change to production values.
        boss.hp = boss.max_hp = max(1e8, boss.max_hp*100)
    inputs = 0
    dt = 1./fps
    with patch.object(pve.SFX, 'play'):
        for frame in range(round(limit*fps)):
            if strategy == 'active':
                targets = c._commander_targets()
                threat = any(p.kind == 'enemy' and p.vx < 0 and 0 < p.x-100 < 115
                             and abs(p.y-270) < 38 for p in c.projectiles)
                telegraph = next((e for e in targets if c._commander_can_interrupt(e)), None)
                if telegraph and k.stats.rank(7) and c.emp_cd <= 0:
                    c.activate_emp(telegraph); inputs += 1
                elif threat and c.shield_guard_cd <= 0:
                    c.activate_shield_guard(); inputs += 1
                elif threat and k.stats.rank(3) and c.dodge_cd <= 0 and c.dodge_timer <= 0:
                    c.activate_dodge(1); inputs += 1
                if k.stats.rank(4) and c.room_scan_charges and c.room_scan_timer <= 0 and k.mark:
                    if c.activate_room_scan(): inputs += 1
                if c.arsenal_runtime.stats.overdrive and c.arsenal_runtime.cooldown_left <= 0:
                    if c.activate_overdrive(): inputs += 1
                if c.bastion_runtime and c.bastion_runtime.energy >= 1.5 and c.bastion_runtime.discharge_cd <= 0:
                    if c.activate_bastion_discharge(): inputs += 1
                for i, sk in enumerate(c.champ_skills):
                    if c.champ_cd[i] <= 0 and (sk['key'] != 'ingenieur' or c.player_hp < .7*c.max_player_hp):
                        if c.activate_champ_skill(i): inputs += 1
            c.update(dt, (100,270), [(155,270)])
            if c.player_hp <= 0 or c.stage_cleared:
                break
    seconds = (frame+1)*dt
    m, ar, fleet = c.arena_metrics, c.arsenal_runtime.metrics, c.drone_runtime.metrics
    b = c.bastion_runtime.metrics if c.bastion_runtime else {}
    u = c.survival_runtime.metrics if c.survival_runtime else {}
    km = k.metrics
    return dict(build=build, profile=profile, scenario=scenario, strategy=strategy, champions=champions,
        fps=fps, seed=seed, result='win' if c.stage_cleared else 'loss' if c.player_hp <= 0 else 'timeout',
        seconds=round(seconds,3), hp=round(c.player_hp,3), hp_max=round(c.max_player_hp,3),
        main_dps=round(sum(ar.get(x,0) for x in ('main_damage','side_damage','arsenal_pierce_damage','arsenal_splash_damage'))/seconds,3),
        drone_dps=round((fleet.get('damage',0)+fleet.get('strike_damage',0))/seconds,3),
        champion_dps=round(m['champion_damage']/seconds,3),
        skill_dps=round((sum(v for key,v in km.items() if key.endswith('_damage')) +
                         b.get('reflection_damage',0)+b.get('discharge_damage',0)+
                         u.get('bridge_damage',0)+u.get('pulse_damage',0))/seconds,3),
        marks=km['marks'], marked_seconds=round(km['marked_seconds'],3),
        tactical_success=km['tactical_success']+km['dodges'], tactical_failure=km['tactical_failure'],
        interruptions=km['interruptions'], dodges=km['dodges'], prevented=round(km['dodge_prevented'],3),
        champion_activations=km['champion_activations'], champion_cd_total=round(km['champion_cooldown_total'],3),
        chain=km['chain_triggers'], superiority=km['superiority_triggers'],
        inputs=inputs, inputs_per_min=round(inputs*60/seconds,3))


def jobs(mode):
    if mode == 'matrix':
        for build, profile, scenario, strategy in itertools.product(BUILDS, PROFILES,
                ('normal','group','boss','modules','phase'), ('passive','assisted','active')):
            yield dict(build=build, profile=profile, scenario=scenario, strategy=strategy,
                       champions={'early':'none','mid':'lyra','late':'all'}[profile], fps=30)
    elif mode == 'fps':
        for fps, strategy, scenario in itertools.product((30,60,144), ('passive','assisted','active'), ('phase','control','endurance')):
            yield dict(build='K', profile='mid', scenario=scenario, strategy=strategy, champions='all', fps=fps,
                       limit=180. if scenario == 'endurance' else 90.)
    elif mode == 'champions':
        for champ, build, strategy in itertools.product(('none','nova','lyra','ingenieur','all'), ('none','K','UK'), ('passive','active')):
            yield dict(build=build, profile='mid', scenario='phase', strategy=strategy, champions=champ)
    else:
        prerequisites = {1:{}, 2:{}, 3:{}, 4:{'K1':2,'K2':2}, 5:{'K1':2,'K2':2},
            6:{'K1':2,'K3':2}}
        for i in range(1,11):
            key = f'K{i}'
            before = dict(prerequisites.get(i, a.COMMANDER_PRESETS[36]))
            if i >= 7:
                before.pop(key, None)
                if i != 10: before.pop('K10', None)
            after = dict(before, **{key: 1})
            a.validate_commander_build(before); a.validate_commander_build(after)
            for label, ranks in (('before',before),('after',after)):
                yield dict(build=key+'-'+label, profile='mid', scenario='control', strategy='active', champions='all', ranks=ranks)


def run_job(job):
    return run(**job)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('matrix','fps','champions','skills'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--limit', type=float, default=90.)
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', newline='', encoding='utf-8') as f:
        writer = None
        tasks = [dict(job, limit=job.get('limit', args.limit)) for job in jobs(args.mode)]
        if args.workers > 1:
            pool = ProcessPoolExecutor(max_workers=min(4, args.workers))
            results = pool.map(run_job, tasks, chunksize=2)
        else:
            pool = None
            results = map(run_job, tasks)
        try:
            for row in results:
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=row.keys()); writer.writeheader()
                writer.writerow(row); f.flush()
        finally:
            if pool: pool.shutdown()
    _data.cleanup()
