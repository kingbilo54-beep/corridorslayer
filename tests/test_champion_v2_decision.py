import unittest
from random import Random
from unittest.mock import patch

from tools import champion_v2_decision as d


class ChampionDecisionTests(unittest.TestCase):
    def test_probabilities_and_identity_pools(self):
        self.assertAlmostEqual(sum(d.FULL.values()) + sum(p for p, _ in d.PACK.values())
                               + .35 + .215, 1)
        self.assertEqual([d.RARITY.count(r) for r in ("R", "E", "L")], [1, 2, 3])
        self.assertEqual(len(set(d.TEAM)), 5)
        self.assertTrue(any(d.NAMES[i] in ("lunara", "solaris") for i in d.TEAM))

    def test_fixed_seventieth_draw(self):
        shards, items = d.draw(Random(1), 1, 69)
        self.assertEqual(sum(shards), 30)
        self.assertEqual(sum(shards[:3]), 0)
        self.assertEqual(items, 0)
        self.assertEqual(d.draw(Random(1), 1, 69), (shards, items))

    def test_threshold_interpolation(self):
        p = {"safe": [0]*60, "xp": [500]*60}
        xp, anchors = d.thresholds([p])
        self.assertEqual((xp[1], xp[80]), (0, 3000))
        self.assertEqual(len(xp), 81)
        self.assertTrue(all(a <= b for a, b in zip(xp, xp[1:])))
        for _, level, value in anchors:
            self.assertEqual(xp[level], value)

    def test_shared_budget_team_and_milestones(self):
        p = {"safe": [0]*d.HORIZON, "xp": [500]*d.HORIZON,
             "unique": [180]+[0]*(d.HORIZON-1)}
        first, complete, team, _, _ = d.trial(Random(1), p, 1)
        # All milestones can be selected for one identity in each individual
        # counterfactual, but cannot be copied to the actual team.
        self.assertEqual(first, [1]*6)
        self.assertEqual(complete, [None]*6)
        self.assertIsNone(team)


if __name__ == "__main__":
    unittest.main()
