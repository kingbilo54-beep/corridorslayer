"""Check experimental build comparisons without importing probe state into the suite."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BuildDiversityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        code = """
import json
from tools.probe_mod01_build_diversity import BUILDS, TYPES, allocation, wave_kind, run_case
from tools.probe_mod01_pressure_variant import revise_rules
from tools.probe_mod01_v2 import rules
from skilltree_v2 import load_catalog
catalog = load_catalog()
costs = []
for build in BUILDS:
    ranks = allocation(build)
    costs.append(sum(sum(catalog.skills[k].costs[:v]) for group in ranks.values() for k,v in group.items()))
task = ('r9', 'AD', 'swarm', 1901, 100)
early, late = rules(150), rules(500)
variants = [revise_rules(late, 500, v) for v in (1, 2, 3)]
pressure_ok = (all(revise_rules(early, 150, v) == early for v in (1, 2, 3))
               and all(0 < r['hp'] < late['hp'] and 0 < r['damage'] < late['damage']
                       and r['boss'] == late['boss'] for r in variants)
               and variants[1]['hp'] < variants[0]['hp']
               and variants[2]['boss_damage'] < variants[1]['boss_damage']
               and variants[2]['damage'] == variants[1]['damage'] and late == rules(500))
print(json.dumps(dict(costs=costs, kinds=sorted(set(wave_kind(w) for w in range(491, 511))),
                      repeat=run_case(task) == run_case(task), builds=len(BUILDS), pressure_ok=pressure_ok)))
"""
        env = dict(os.environ, PYTHONUTF8='1', PYGAME_HIDE_SUPPORT_PROMPT='1')
        result = subprocess.run([sys.executable, '-B', '-c', code], cwd=ROOT, env=env,
                                capture_output=True, text=True, check=True)
        cls.data = json.loads(result.stdout.strip().splitlines()[-1])

    def test_equal_legal_budgets(self):
        self.assertEqual(self.data['builds'], 22)
        self.assertEqual(self.data['costs'], [0] + [24]*21)

    def test_late_rotation_preserves_all_types(self):
        self.assertEqual(self.data['kinds'], sorted(['swarm', 'siege', 'elite', 'disruption', 'boss', 'mixed']))

    def test_seeded_combat_is_repeatable(self):
        self.assertTrue(self.data['repeat'])

    def test_fixed_pressure_variants_preserve_rules(self):
        self.assertTrue(self.data['pressure_ok'])


if __name__ == '__main__':
    unittest.main()
