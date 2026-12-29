"""Compare a fixed late-wave pressure curve without changing game values."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import probe_mod01_build_diversity as probe


def revise_rules(rules, wave, variant):
    """Return a fixed wave-only variant; never mutate the original rules."""
    hp_slope, damage_slope = {1: (.07, .17), 2: (.15, .45), 3: (.15, .45), 4: (.15, .45)}[variant]
    r = dict(rules)
    tail = max(0., (wave-150)/100)
    for key in ('hp', 'boss_hp'):
        r[key] /= 1 + hp_slope*tail
    for key in ('damage', 'boss_damage'):
        r[key] /= 1 + damage_slope*tail
    if variant >= 3:
        r['boss_hp'] /= 1 + (.12 if variant == 3 else .35)*tail
        r['boss_damage'] /= 1 + .60*tail
    return r


def run(task):
    variant, chain, args = task
    original = probe.base.rules

    def revised(wave, pressure=0):
        return revise_rules(original(wave, pressure), wave, variant)

    with patch.object(probe.base, 'rules', side_effect=revised):
        row = probe.run_chain(args) if chain else probe.run_case(args)
    return dict(variant=variant, chain=chain, **row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--variant', type=int, choices=(1, 2, 3, 4), default=4)
    parser.add_argument('--out', type=Path, default=None)
    args = parser.parse_args()
    args.out = args.out or probe.base.ROOT/f'reports/MOD_01_PRESSURE_V{args.variant}.json'
    kinds = ('boss',) if args.variant >= 3 else probe.TYPES
    tasks = [(args.variant, False, ('r9', b, t, s, 500)) for b in probe.BUILDS for t in kinds for s in (1901, 1729)]
    tasks += [(args.variant, True, ('r9', b, s, 491, 510)) for b in probe.BUILDS for s in (1901, 1729)]
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for f in as_completed([pool.submit(run, task) for task in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: (r['chain'], r['build'], r.get('type', ''), r['seed']))
    args.out.write_text(json.dumps({'note': 'Experimental fixed late pressure variant, r9 W500/491–510.',
                                    'results': rows}, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
