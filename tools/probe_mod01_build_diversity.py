"""Experimental MOD-01 build comparison using the real PvE update path.

No production profiles or rewards are written. Run with --help for options.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import combinations
import json
from pathlib import Path
import random
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_v2 as base
from tools.probe_mod01_concept import TREES, boss_total, controls, pool, sector_total
from skilltree_v2 import Profile, ProgressEvidence, SkillService, load_catalog
from skilltree_v2.arsenal import Loadout

pve = base.pve
KEYS = tuple(TREES)
BUILDS = ("none", *KEYS, *(a+b for a, b in combinations(KEYS, 2)))
TYPES = ("swarm", "siege", "elite", "disruption", "boss", "mixed")
GEAR = {
    "r9": Loadout(cannon=8, drive=9, hull=9, reactor=8, player=40, hangar=7,
                  shield=8, hull_module=10, repair=8, radar=8),
    "r12": Loadout(cannon=12, drive=12, hull=12, reactor=12, player=60, hangar=12,
                   shield=12, hull_module=15, repair=12, radar=12),
}
SECTOR = 11


def allocation(build):
    """Use 24 SP total: one 24-SP preset or two 12-SP presets."""
    if build != "none" and build not in BUILDS:
        raise ValueError(build)
    keys = () if build == "none" else tuple(build)
    ranks = {}
    for key in keys:
        _, presets = TREES[key]
        ranks.update(presets[24 if len(keys) == 1 else 12])
    catalog = load_catalog()
    service = SkillService(catalog)
    progress = ProgressEvidence(40, frozenset((0, s) for s in range(1, 11)),
                                frozenset(x for x in catalog.awards.bosses if x[0] <= 10))
    profile = service.commit_draft(Profile("probe", progress), ranks)
    spent = service.validate(profile)[1]
    assert spent == (24 if keys else 0), (build, spent)
    return {name: {k: v for k, v in ranks.items() if k.startswith(key)}
            for key, (name, _) in TREES.items()}


def configure(build, gear_name):
    gear = GEAR[gear_name]
    ranks = allocation(build)
    c = pve.PvECombat(is_idle=False, campaign_id=SECTOR, stage_id=3, ship_level=gear.hull)
    c.enable_arsenal(ranks['arsenal'], gear, drone_ranks=ranks['drone'],
        bastion_ranks=ranks['bastion'] or None, survival_ranks=ranks['survival'] or None,
        commander_ranks=ranks['commander'] or None, logistics_ranks=ranks['logistics'] or None,
        captain_hull_factor=1.12 if gear_name == 'r12' else 1.)
    c.logistics_auto = bool(ranks['logistics'])
    c.repair_uses_left = 3
    c.room_scan_charges = 5
    if gear_name == 'r12':
        c.configure_interior_hangar(5, ['hunter', 'bomber', 'siege', 'shield', 'jammer', 'tech'])
        c.configure_interior_command(5, ['focus', 'total', 'bastion'])
        c.configure_interior_energy(2, 3, {'allocation': [3, 3, 2],
                                          'defense': ['kinetic', 'beam']})
        from champion_v2 import XP
        from summon_system import SummonSystem
        state = SummonSystem()
        keys = ('lunara', 'ingenieur', 'lyra', 'nova', 'kuroi')
        for key in keys:
            state.v2.stars[key], state.v2.xp[key] = 5, XP[80]
        c.champ_skills = [dict(state.skill(k), captain=k == 'lunara') for k in keys]
        c.champ_cd = [0.] * len(keys)
        c._champion_v2()
    else:
        c.configure_interior_hangar(2, ['hunter', 'bomber'])
        c.configure_interior_command(2, ['focus', 'barrage'])
    return c


def instrument(c):
    metrics, damage = Counter(), Counter()
    for name in ('activate_overdrive', 'activate_shield_guard', 'activate_dodge', 'activate_emp',
                 'activate_logistics', 'activate_bastion_discharge', 'activate_repair_cell',
                 'activate_interior_command', 'energy_activate', 'activate_hangar_tech', 'activate_champ_skill'):
        original = getattr(c, name)
        def counted(*args, _name=name, _original=original, **kwargs):
            result = _original(*args, **kwargs)
            success = result == '' if _name == 'activate_interior_command' else result is not False and result is not None
            if success:
                metrics[_name] += 1
            return result
        setattr(c, name, counted)
    c.record_player_damage_taken = lambda raw, applied: (metrics.update(raw=raw, applied=applied,
        prevented=max(0., raw-applied), hits=1))
    c.record_arena_damage = lambda source, raw, applied: damage.update({source: applied})
    heal = c._heal_player
    def healing(amount, source, *args, **kwargs):
        actual = heal(amount, source, *args, **kwargs)
        metrics['healing'] += actual
        return actual
    c._heal_player = healing
    return metrics, damage


def play_wave(c, kind, seed, wave):
    c.campaign_id, c.stage_id = SECTOR, 3
    c.stage_cleared = False
    spawn = c._spawn_single_enemy
    advance = pve.normal_enemies.advance
    rules = base.rules(wave)
    ids = pool(SECTOR)
    ranged = lambda x: bool(pve.normal_enemies.PROFILES[x].projectile)
    hp = lambda x: float(pve.ENEMY_DATA[x].get('Base_HP', 1))
    # Fixed role ordering and seeded choices, independent of the player's build.
    heavy = sorted(ids, key=lambda x: (-hp(x), x))
    ranged_ids = [x for x in ids if ranged(x)] or ids
    count = rules['count'] + (4 if kind == 'swarm' else -3 if kind == 'boss' else 0)
    count = max(2, count)
    selection = random.Random(f'{seed}:{kind}:{wave}')
    if kind == 'swarm':
        roster = [selection.choice(sorted(ids, key=lambda x: (hp(x), x))[:max(2, len(ids)-1)]) for _ in range(count)]
    elif kind == 'siege':
        roster = [selection.choice(heavy[:2]) for _ in range(count)]
    elif kind == 'elite':
        roster = [selection.choice(heavy[:2] if i % 3 == 0 else ids) for i in range(count)]
    elif kind == 'disruption':
        roster = [selection.choice(ranged_ids if i % 3 != 2 else ids) for i in range(count)]
    else:
        roster = [selection.choice(ids) for _ in range(count)]
    if kind == 'boss':
        c.stage_id = 15
        spawn()
        e = c.enemies[-1]
        ref_hp, ref_damage, _ = boss_total(SECTOR, 15)
        e.hp *= sector_total(SECTOR)*base.sector_budget(SECTOR)/ref_hp*rules['boss_hp']
        e.max_hp = e.hp
        e.damage = max(1, round(ref_damage*rules['boss_damage']))
    c.spawn_queue = 0 if kind == 'boss' else 1
    c.spawn_timer = 1e9
    spawned, next_spawn, next_attack = 0, 0., [0.]
    def gated(combat, enemy, cx, cy, dt, previous_player, **kw):
        before = enemy.normal_action.stage if enemy.normal_action else 'approach'
        if before == 'approach':
            busy = sum(bool(x.normal_action and x.normal_action.stage == 'attack')
                       for x in combat.enemies if not x.is_boss)
            kw['attacks_enabled'] = busy < rules['slots'] and combat.combat_time >= next_attack[0]
        result = advance(combat, enemy, cx, cy, dt, previous_player, **kw)
        if before == 'approach' and enemy.normal_action and enemy.normal_action.stage == 'attack':
            next_attack[0] = combat.combat_time + .45
        return result
    from contextlib import nullcontext
    room = c.command_room
    settle = room.settle if room else None
    debt_gate = (patch.object(room, 'settle', side_effect=lambda pay: settle(pay) if kind == 'boss' else 0)
                 if room else nullcontext())
    with patch.object(pve.SFX, 'play'), patch.object(pve.normal_enemies, 'advance', side_effect=gated), debt_gate:
        for frame in range(180*30):
            now = frame/30
            if kind != 'boss' and spawned < count and now >= next_spawn and len(c.enemies) < rules['active']:
                enemy_type = roster[spawned]
                with patch.object(pve, 'normal_spawn_pool', return_value=[(enemy_type, 1)]):
                    spawn()
                e = c.enemies[-1]
                factor = rules['hp'] * (.9 if kind == 'swarm' else 1.8 if kind == 'elite' and spawned % 3 == 0 else 1.)
                e.hp *= factor
                e.max_hp *= factor
                e.damage = max(1, round(e.damage*rules['damage']))
                e.x = 560. + 24*(spawned % 3)
                spawned += 1
                next_spawn = now + rules['interval']
                c.spawn_queue = int(spawned < count)
            # The same 10 Hz decision policy applies to every build; simulation remains 30 Hz.
            if frame % 3 == 0:
                controls(c)
                if c.command_room and c._command_targets():
                    target = c._command_targets()[0]
                    for key in c.command_room.loadout:
                        if key == 'barrage':
                            c.activate_interior_command(key, point=(target.x, target.y))
                        elif key == 'bastion' and c.player_hp <= .45*c.max_player_hp:
                            c.activate_interior_command(key)
                        elif key in ('focus', 'total'):
                            c.activate_interior_command(key, target=target)
                if c.commander_runtime and c.commander_runtime.stats.rank(3) and any(
                        e.is_boss and e.boss_attack_phase == 'telegraph' for e in c.enemies):
                    c.activate_dodge(1)
                if c.interior_hangar.rank >= 5 and c.player_hp < .6*c.max_player_hp:
                    c.activate_hangar_tech('repair')
                for i in range(len(getattr(c, 'champ_skills', ()))):
                    if c.enemies and c.champ_cd[i] <= 0:
                        c.activate_champ_skill(i)
            c.update(1/30, (100., 270.), [(155., 270.)])
            if c.is_defeated or c.stage_cleared:
                break
    return dict(result='loss' if c.is_defeated else 'win' if c.stage_cleared else 'timeout',
                seconds=round((frame+1)/30, 3), hull_pct=round(100*c.player_hp/c.max_player_hp, 2))


def run_case(task):
    gear, build, kind, seed, wave = task
    random.seed(seed)
    c = configure(build, gear)
    metrics, damage = instrument(c)
    outcome = play_wave(c, kind, seed, wave)
    runtimes = {name: dict(getattr(c, name).metrics) for name in (
        'arsenal_runtime', 'drone_runtime', 'bastion_runtime', 'survival_runtime',
        'commander_runtime', 'logistics_runtime', 'interior_hangar', 'command_room', 'energy_room')
        if getattr(c, name, None) is not None}
    win = outcome['result'] == 'win'
    b = int(40+25*(SECTOR-1)-(15/16)*max(0, SECTOR-7)**2+.5)
    logistics = c.logistics_runtime.stats if c.logistics_runtime else None
    bonus = min(.15, max(0., (logistics.credits(b, GEAR[gear].radar)[1] -
                              logistics.credits(b, GEAR[gear].radar)[0])/b)) if logistics else 0.
    # Nominal recurring wave value, conditional on eventual checkpoint settlement.
    return dict(gear=gear, build=build, type=kind, seed=seed, wave=wave, win=win, **outcome, metrics=dict(metrics),
        damage=dict(damage), runtimes=runtimes,
        resources=dict(repair_cells=3-c.repair_uses_left, command_debt=(c.command_room.debt if c.command_room else 0)),
        repeat_credit_nominal=int(b*(5 if kind == 'boss' else 1)*(1+bonus)) if win else 0,
        repeat_core_nominal=int(win and kind == 'boss'), first_gem_nominal=int(win))


def run_chain(task):
    gear, build, seed, start, end = task
    random.seed(seed)
    c = configure(build, gear)
    metrics, damage = instrument(c)
    ready, checkpoint, rows = {}, 0, []
    for wave in range(start, end+1):
        kind = wave_kind(wave)
        row = play_wave(c, kind, seed, wave)
        row.update(wave=wave, type=kind)
        rows.append(row)
        if row['result'] != 'win':
            break
        if kind == 'boss':
            checkpoint += 1
            row['supply'] = base.checkpoint_supply(c, checkpoint, ready, True)
    runtimes = {name: dict(getattr(c, name).metrics) for name in (
        'arsenal_runtime', 'drone_runtime', 'bastion_runtime', 'survival_runtime',
        'commander_runtime', 'logistics_runtime', 'interior_hangar', 'command_room', 'energy_room')
        if getattr(c, name, None) is not None}
    return dict(gear=gear, build=build, seed=seed, start=start, end=end, waves=rows,
                metrics=dict(metrics), damage=dict(damage), runtimes=runtimes,
                repair_cells=3-c.repair_uses_left)


def wave_kind(wave):
    if base.rules(wave)['boss']:
        return 'boss'
    bosses = wave//10 if wave <= 200 else 20 + (wave-200)//5
    return (*TYPES[:4], 'mixed')[(wave-bosses-1) % 5]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--seeds', type=int, nargs='+', default=[1901, 1729])
    parser.add_argument('--gear', choices=GEAR, nargs='+', default=list(GEAR))
    parser.add_argument('--builds', choices=BUILDS, nargs='+', default=BUILDS)
    parser.add_argument('--types', choices=TYPES, nargs='+', default=TYPES)
    parser.add_argument('--waves', type=int, nargs='+', default=[100, 500])
    parser.add_argument('--chain', action='store_true', help='20 consecutive waves from each starting wave')
    parser.add_argument('--resume', action='store_true', help='resume from completed rows in the output file')
    parser.add_argument('--out', type=Path, default=base.ROOT/'reports/MOD_01_BUILD_PROBES.json')
    args = parser.parse_args()
    tasks = ([(g, b, s, w, w+19) for g in args.gear for b in args.builds for s in args.seeds for w in args.waves]
             if args.chain else [(g, b, t, s, w) for g in args.gear for b in args.builds
                                 for t in args.types for s in args.seeds for w in args.waves])
    rows = []
    def key(r):
        return (r['gear'], r['build'], r.get('type', ''), r['seed'], r.get('wave', r.get('start')))
    def task_key(t):
        return (t[0], t[1], '' if args.chain else t[2], t[2] if args.chain else t[3],
                t[3] if args.chain else t[4])
    if args.resume and args.out.exists():
        rows = json.loads(args.out.read_text(encoding='utf-8'))['results']
        expected = {task_key(t) for t in tasks}
        if any(key(r) not in expected for r in rows) or len({key(r) for r in rows}) != len(rows):
            raise ValueError('Output does not match the requested task set')
        done = {key(r) for r in rows}
        tasks = [t for t in tasks if task_key(t) not in done]
    def save():
        import time
        rows.sort(key=key)
        temp = args.out.with_suffix('.tmp')
        temp.write_text(json.dumps({'note': 'Experimental isolated PvE probes, fixed ship and automatic actions. '
            'Nominal rewards are not actual persistent payouts.', 'results': rows}, indent=2), encoding='utf-8')
        for attempt in range(100):
            try:
                temp.replace(args.out)
                break
            except PermissionError:
                if attempt == 99:
                    raise
                time.sleep(.1)
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(run_chain if args.chain else run_case, task) for task in tasks]
        for f in as_completed(futures):
            rows.append(f.result())
            if len(rows) % 25 == 0:
                save()
                print(f'{len(rows)}/{len(tasks)}', flush=True)
    save()


if __name__ == '__main__':
    main()
