"""Checks for the isolated proposal and its cost accounting."""
import unittest

from economy_pricing import HULL_UPGRADE_PRICES
from tools.audit_progression_targets import PROPOSED_HULL, PROPOSED_INCOME, PROPOSED_MODULE_FACTOR
from tools.summarize_progression_targets import minimum_cost
from upgrade_unlocks import HULL_GATES, MODULE_KEYS, minimum_hull


class ProgressionProposalTests(unittest.TestCase):
    def test_only_approved_price_scope_is_proposed(self):
        self.assertEqual(PROPOSED_HULL[11], HULL_UPGRADE_PRICES[11])
        self.assertEqual(PROPOSED_HULL[12], HULL_UPGRADE_PRICES[12])
        self.assertEqual(PROPOSED_INCOME, dict(active_scale=1., quest_scale=1.,
                                               repeat_scale=1., idle_scale=.20))
        self.assertEqual(sorted(PROPOSED_HULL), list(range(2, 13)))
        self.assertTrue(all(PROPOSED_HULL[h] < PROPOSED_HULL[h + 1] for h in range(2, 12)))

    def test_minimum_cost_includes_hulls_and_legal_choices(self):
        cost, levels = minimum_cost(2, HULL_UPGRADE_PRICES)
        self.assertEqual(cost, 526)
        self.assertEqual(set(levels), set(MODULE_KEYS))
        for target in range(2, 13):
            cost, levels = minimum_cost(target, PROPOSED_HULL)
            self.assertGreaterEqual(cost, sum(PROPOSED_HULL[h] for h in range(2, target + 1)))
            for h in range(2, target + 1):
                gate = HULL_GATES[h]
                self.assertTrue(all(levels[k] >= n for k, n in gate.modules))
                self.assertTrue(any(levels[k] >= n and minimum_hull(k, n) <= h - 1
                                    for k, n in gate.alternatives))

    def test_proposed_module_prices_are_included_in_minimum(self):
        discounted, _ = minimum_cost(2, PROPOSED_HULL, PROPOSED_MODULE_FACTOR)
        full, _ = minimum_cost(2, PROPOSED_HULL, 1.)
        self.assertLess(discounted, full)
        self.assertGreater(discounted, PROPOSED_HULL[2])


if __name__ == "__main__":
    unittest.main()
