"""The MOD-01 proposal is isolated from production rules and profile storage."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EndlessProposalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The probe owns its temporary data directory. Keep its environment out
        # of the rest of the test process.
        code = """
import json
from tools.probe_mod01_v2 import rules, risk_rules, run_case
rows = [rules(w) for w in range(1, 10001)]
task = ('mid', 'none', 1901, 25, 25, 'standard', 0, 30, 180, False)
print(json.dumps({
    'monotone': all(a['hp'] <= b['hp'] and a['damage'] <= b['damage'] for a,b in zip(rows, rows[1:])),
    'tail': [rules(1000)['boss_damage'], rules(10000)['boss_damage']],
    'pressure': [rules(100, q)['hp'] for q in range(3)],
    'bosses': [w for w in range(190, 216) if rules(w)['boss']],
    'storm': risk_rules(rules(49), 'storm')['count'],
    'base': rules(49)['count'],
    'repeat': run_case(task) == run_case(task),
}))
"""
        env = dict(os.environ, PYTHONUTF8="1", PYGAME_HIDE_SUPPORT_PROMPT="1")
        result = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env,
                                capture_output=True, text=True, check=True)
        cls.data = json.loads(result.stdout.strip().splitlines()[-1])

    def test_scaling_has_no_fixed_ceiling(self):
        self.assertTrue(self.data["monotone"])
        self.assertLess(self.data["tail"][0], self.data["tail"][1])
        self.assertEqual(self.data["pressure"], sorted(set(self.data["pressure"])))

    def test_checkpoint_cadence_and_risk(self):
        self.assertEqual(self.data["bosses"], [190, 200, 205, 210, 215])
        self.assertGreater(self.data["storm"], self.data["base"])

    def test_seeded_pve_repeats(self):
        self.assertTrue(self.data["repeat"])


if __name__ == "__main__":
    unittest.main()
