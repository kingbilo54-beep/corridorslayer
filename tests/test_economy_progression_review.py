import json
import unittest

from tools.economy_progression_review import MODELS, EXTRA_B, EXTRA_C, ReviewSimulation
from tools.economy_progression_model import ChampionLedger, LongModel, load_samples
from tools.build_economy_inventory import build
from tools.economy_champion_mc import trial


class EconomyReviewTests(unittest.TestCase):
    def test_inventory_and_no_module_core_cost(self):
        data = build()
        self.assertEqual(len(data["hulls"]), 11)
        self.assertEqual(sum(r["gate"]["cores"] for r in data["hulls"]), 14)
        self.assertEqual(len(data["modules"]), 124)
        self.assertTrue(all(r["cores"] == 0 for r in data["modules"]))
        self.assertEqual(len(data["technologies"]), 11)

    def test_proposals_are_ordered_and_do_not_change_live_prices(self):
        import economy_pricing
        self.assertEqual(economy_pricing.HULL_UPGRADE_PRICES[8], 26000)
        for mode in ("B","C"):
            p = MODELS[mode]["prices"]
            self.assertEqual(sorted(p.values()),list(p.values()))
            self.assertTrue(all(v > 0 for v in MODELS[mode]["extra"].values()))
        self.assertGreater(sum(EXTRA_B.values()),sum(EXTRA_C.values()))

    def test_c2_only_changes_two_candidate_prices(self):
        c, c2 = MODELS["C"], MODELS["C2"]
        self.assertEqual({k for k in c["prices"] if c["prices"][k] != c2["prices"][k]}, {8, 10})
        self.assertEqual(c2["extra"], c["extra"])
        self.assertEqual(c2["drop"], c["drop"])

    def test_champion_trial_is_reproducible_without_forced_budget(self):
        points = [(1, 0, 0, 0), (2, 70, 100, 15), (3, 140, 200, 45)]
        self.assertEqual(trial(points, 1901, 100), trial(points, 1901, 100))
        self.assertEqual(trial([(1, 0, 0, 0)], 1901, 100), {})

    def test_pity_and_seed_are_reproducible(self):
        a,b = ChampionLedger(1901),ChampionLedger(1901)
        a.pull(70)
        b.pull(70)
        self.assertEqual(a.shards,b.shards)
        self.assertEqual(a.draws,70)
        self.assertGreaterEqual(sum(a.shards[3:]),30)

    def test_locked_interior_cannot_be_bought_by_simulator(self):
        sim = ReviewSimulation("current","balanced",1901,{},1)
        sim.m.credits = 1_000_000
        sim.m.data_cores = 1000
        sim.interior_shop()
        self.assertFalse(any(sim.m.fortress_rooms.values()))

    def test_one_day_balance_and_repeatability(self):
        samples = load_samples()
        def run():
            return LongModel("C","balanced",1901,1,60,"daily","balanced",samples).run_long()[0]
        a,b = run(),run()
        self.assertEqual(a,b)
        for currency in ("credits","cores"):
            earned = sum(v for k,v in a["earned"].items() if k.endswith(":"+currency))
            spent = sum(v for k,v in a["spent"].items() if k.endswith(":"+currency))
            self.assertEqual(earned-spent,a[currency])


if __name__ == "__main__":
    unittest.main()
