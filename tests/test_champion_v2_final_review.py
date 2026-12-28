import unittest
from random import Random

from tools.champion_v2_final_review import (
    DISTRIBUTIONS, FULL, FOCUS, IDENTITIES, RARITIES, draw, full_probability, profile, summary, trial,
)


class ChampionFinalReviewTests(unittest.TestCase):
    def test_distributions_and_rarity(self):
        for name, d in DISTRIBUTIONS.items():
            self.assertAlmostEqual(sum(d["shards"]) + d["xp"] + sum(full_probability(name, r) for r in RARITIES), 1)
            self.assertEqual(full_probability(name, "E"), .05)
            self.assertEqual(full_probability(name, "L"), .01)
            self.assertTrue(all(n > 0 for n in d["size"]))
        self.assertEqual(IDENTITIES, {"R": 1, "E": 2, "L": 3})
        self.assertGreater(FOCUS["R"][0]*FOCUS["R"][1], FOCUS["L"][0]*FOCUS["L"][1])

    def test_guarantee_replaces_draw(self):
        class Certain:
            def binomialvariate(self, n, p):
                return n
        self.assertEqual(draw(Certain(), "B", "L", 69, 1), (30, 0))
        self.assertEqual(draw(Certain(), "B", "R", 69, 1), (0, 0))
        self.assertEqual(draw(Certain(), "B", "L", 139, 1), (30, 0))

    def test_audit_uses_current_shipyard_prices(self):
        from tools.champion_v2_core_audit import configure_current_prices, audit
        self.addCleanup(setattr, audit, "ORIGINAL_MODULE_PRICE", audit.ORIGINAL_MODULE_PRICE)
        self.addCleanup(setattr, audit, "ORIGINAL_HULL_PRICE", audit.ORIGINAL_HULL_PRICE)
        configure_current_prices()
        ship = audit.ms.FortressModules(persistence_enabled=False)
        self.assertEqual(audit.ORIGINAL_HULL_PRICE(ship, 7), 105000)
        self.assertEqual(audit.ORIGINAL_MODULE_PRICE("kanonen", 2),
                         audit.ms.module_upgrade_cost("kanonen", 2))
        self.assertIsNot(audit.ORIGINAL_HULL_PRICE, audit.ms.FortressModules.legacy_ship_upgrade_cost)

    def test_full_only_includes_pity(self):
        class Certain:
            def binomialvariate(self, n, p):
                return n
        self.assertEqual(draw(Certain(), "full_only", "L", 69, 1), (30, 0))
        self.assertEqual(draw(Certain(), "full_only", "E", 0, 1), (30, 0))

    def test_remaining_catalogue_reserved(self):
        row = {"days": [
            {"day": 1, "cores": 1000, "sector": 1, "stage": 2, "ng": 0},
            {"day": 2, "cores": 1000, "sector": 1, "stage": 3, "ng": 0}],
            "xp_by_day": {}, "spent": {"room:cores": 400, "research:cores": 100,
                                      "craft:cores": 40}}
        p = profile(row, 5)
        self.assertEqual(p["reserve"], 72 + 75 + 12 + 5)
        self.assertEqual(p["safe"][0], 836)

    def test_seed_and_summary(self):
        a = draw(Random(1901), "B", "L", 0, 1000)
        self.assertEqual(a, draw(Random(1901), "B", "L", 0, 1000))
        self.assertEqual(summary([None, 1, 2, 3])["censored"], 1)

    def test_profile_and_legal_milestones(self):
        row = {"days": [
            {"day": 1, "cores": 120, "sector": 2, "stage": 1, "ng": 0},
            {"day": 2, "cores": 90, "sector": 1, "stage": 3, "ng": 1},
        ], "xp_by_day": {"1": 1000, "2": 2000}}
        p = profile(row, 5)
        self.assertEqual(p["safe"][:2], [18, 18])
        self.assertEqual(sum(p["unique"]), 225)
        self.assertEqual(len(p["eligible"]), 5)
        self.assertEqual(trial(Random(4), p, "B", "milestones", "L", 1)[3], None)

    def test_repeatable_trials(self):
        p = {"safe": [3600]*20, "xp": [1000]*20,
             "unique": [10]*20, "eligible": [8]*20}
        a = trial(Random(1901), p, "B", "campaign", "L", 2000)
        self.assertEqual(a, trial(Random(1901), p, "B", "campaign", "L", 2000))
        self.assertIsNotNone(a[3])


if __name__ == "__main__":
    unittest.main()
