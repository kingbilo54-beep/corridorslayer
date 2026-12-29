"""Additional isolated phased-boss MOD-01 comparisons. No profile writes."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_build_diversity as probe


def run(task):
    sector, build, seed = task
    configure = probe.configure
    phases = []

    def setup(build, gear):
        c = configure(build, gear)
        resolve = c._resolve_boss_depletion
        def depletion(enemy):
            if enemy.is_boss:
                phases.append(enemy.boss_phase)
            return resolve(enemy)
        c._resolve_boss_depletion = depletion
        return c

    with patch.object(probe, 'SECTOR', sector), patch.object(probe, 'configure', side_effect=setup):
        row = probe.run_case(('r12', build, 'boss', seed, 500))
    row.update(sector=sector, depletion_phases=sorted(set(phases)))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--out', type=Path, default=probe.base.ROOT/'reports/MOD_01_BOSS_FORMS.json')
    args = parser.parse_args()
    tasks = [(s, b, seed) for s in (13, 14) for b in probe.BUILDS for seed in (1901, 1729)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = [f.result() for f in as_completed([pool.submit(run, task) for task in tasks])]
    rows.sort(key=lambda r: (r['sector'], r['build'], r['seed']))
    args.out.write_text(json.dumps({'note': 'Isolated fixed S13/S14 final bosses, R12 and W500 scaling.',
                                    'results': rows}, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
