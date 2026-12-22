"""Checks for the isolated early-tree measurement tool."""
import os
import random
import tempfile
import unittest
from unittest.mock import patch

from tools import compare_early_skilltrees as comparison


class Stage10ComparisonTests(unittest.TestCase):
    def test_all_builds_are_legal_at_the_measured_progress(self):
        for budget in (6, 18):
            comparison.check_equipment(budget)
            for stage in comparison.STAGES:
                for tree in comparison.TREES:
                    with self.subTest(budget=budget, stage=stage, tree=tree):
                        self.assertTrue(comparison.build_ranks(budget, tree, stage))

    def test_control_has_no_ranks(self):
        for budget in (6, 18):
            self.assertEqual(comparison.build_ranks(budget, "none", 6), {})

    def test_seeded_runs_and_spawn_identity(self):
        state = random.getstate()
        self.addCleanup(random.setstate, state)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"CS_DATA_DIR": tmp}):
            spawns = {}
            first = comparison.run_one(6, "A", 6, 1901, 30, 4., spawns)
            second = comparison.run_one(6, "A", 6, 1901, 30, 4., spawns)
            control = comparison.run_one(6, "none", 6, 1901, 30, 4., spawns)
            self.assertEqual(first, second)
            self.assertGreater(first["spawned"], 0)
            self.assertGreater(control["spawned"], 0)
            self.assertTrue(spawns)

    def test_logistics_uses_combat_events_as_central_measure(self):
        from collections import Counter
        values = [Counter() for _ in range(5)] + [Counter(charges_gained=3, spend_activations=1)]
        self.assertEqual(comparison.central_effect("L", 6, *values, 0), ("L2 Ladungen", 3))
        self.assertEqual(comparison.central_effect("L", 18, *values, 0), ("L5 Ausgaben", 1))


if __name__ == "__main__":
    unittest.main()
