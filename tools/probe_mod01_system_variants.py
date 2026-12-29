"""Targeted MOD-01 equipment, research and energy interaction probes."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_build_diversity as probe
from interior_research import clean, TECH

VARIANTS = {
    'standard': ({'weapon': 'standard', 'ammo': None, 'aux': None}, [3, 3, 2]),
    'druck': ({'weapon': 'F01', 'ammo': 'F09', 'aux': 'F10'}, [4, 2, 2]),
    'strahl': ({'weapon': 'F02', 'ammo': None, 'aux': 'F10'}, [2, 4, 2]),
    'schutz': ({'weapon': 'standard', 'ammo': None, 'aux': 'F11'}, [2, 2, 4]),
}


def run(task):
    variant, build, kind = task
    equipment, allocation = VARIANTS[variant]
    # Validate that the selected devices occupy the correct slots.
    inventory = [k for k in equipment.values() if k in TECH]
    clean(dict(researched=inventory, inventory=inventory, loadout=equipment))
    configure, controls = probe.configure, probe.controls
    captured = []

    def setup(build, gear):
        c = configure(build, gear)
        c.configure_research(equipment)
        c.configure_interior_energy(2, 3, {'allocation': allocation, 'defense': ['kinetic', 'beam'],
                                          'reserve_mode': 'field'})
        captured.append(c)
        return c

    def act(c):
        controls(c)
        if not c.enemies:
            return
        if equipment['ammo']:
            c.research_action('arm')
        if equipment['weapon'] == 'F02':
            if not c.research.secondary:
                c.research_action('secondary')
            c.research_action('relay')
        if equipment['aux'] == 'F10':
            c.research_action('mine')
        if equipment['aux'] == 'F11' and c.player_hp < .8*c.max_player_hp:
            c.research_action('field')

    with patch.object(probe, 'configure', side_effect=setup), patch.object(probe, 'controls', side_effect=act):
        row = probe.run_case(('r12', build, kind, 1901, 500))
    c = captured[0]
    row.update(variant=variant, research_metrics=dict(c.research.metrics), energy_allocation=allocation)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--out', type=Path, default=probe.base.ROOT/'reports/MOD_01_SYSTEM_VARIANTS.json')
    args = parser.parse_args()
    tasks = [(v, b, t) for v in VARIANTS for b in ('A', 'D', 'B', 'U', 'K', 'L', 'AD', 'BK', 'DL')
             for t in ('swarm', 'boss')]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = [f.result() for f in as_completed([pool.submit(run, task) for task in tasks])]
    rows.sort(key=lambda r: (r['variant'], r['build'], r['type']))
    args.out.write_text(json.dumps({'note': 'Isolated W500 r12, seed 1901; energy and equipment '
        'vary together. This does not isolate individual effects.', 'results': rows}, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
