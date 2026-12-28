import unittest
from random import Random

from tools.champion_v2_revision import (
    CAPS, CAST, FOCUS, FULL, RARITIES, SHARD, TARGETS, XP,
    binomial, combat_reference, daily_mission_xp, draw_day, level_at,
    old_stars_trial, trial, xp_range, victory_xp,
)


class ChampionRevisionTests(unittest.TestCase):
    def test_pool_sums_and_rarity(self):
        self.assertAlmostEqual(FULL["R"]+2*FULL["E"]+3*FULL["L"], .085)
        self.assertAlmostEqual(SHARD["R"]+2*SHARD["E"]+3*SHARD["L"], .30)
        self.assertAlmostEqual(FULL["L"]*3, .01)
        self.assertAlmostEqual(FULL["E"]*2, .05)
        self.assertGreater(FOCUS["R"][0], FOCUS["E"][0])
        self.assertGreater(FOCUS["E"][0], FOCUS["L"][0])

    def test_xp_curve_and_anchors(self):
        self.assertEqual(len(XP), 80)
        self.assertEqual(XP[0], 0)
        self.assertTrue(all(b > a for a, b in zip(XP, XP[1:])))
        for _, level in TARGETS:
            self.assertEqual(level_at(XP[level-1]), level)
        self.assertEqual(level_at(10**9), 80)

    def test_mission_progress_and_repeats(self):
        for start, n in ((0, 20), (220, 20), (225, 30), (1000, 4)):
            self.assertEqual(xp_range(start, n), sum(victory_xp(i) for i in range(start, start+n)))
        self.assertEqual(daily_mission_xp(0), xp_range(0, 20))
        self.assertLess(victory_xp(225), victory_xp(224))

    def test_pity_and_zero_draws(self):
        self.assertEqual(draw_day(Random(1), "L", 0, 0), (0, 0))
        rng = Random(31)
        results = [draw_day(rng, "L", 69, 1)[0] for _ in range(1000)]
        self.assertEqual(set(results), {0, 30})
        self.assertTrue(all(draw_day(Random(1), "R", 69, 1)[0] == 0 for _ in range(3)))

    def test_reproducibility_and_parallel_progress(self):
        for rarity in RARITIES:
            a = trial(Random(1901), rarity, 100)
            self.assertEqual(a, trial(Random(1901), rarity, 100))
            self.assertLessEqual(a["first"], a["stars_only"])
            self.assertEqual(a["complete"], max(a["stars_only"], a["level80"]))
        self.assertEqual(binomial(Random(1), 10, 0), 0)

    def test_cast_bounds(self):
        c = combat_reference()
        self.assertAlmostEqual(CAST["kuroi"], 25/3)
        self.assertGreater(c["kuroi_new_isolated_bps"], c["nova_boss_module_bps"])
        self.assertGreater(c["solar_main_factor"], 1.13)
        self.assertEqual(CAPS, (40, 50, 60, 70, 75, 80))

    def test_legacy_comparison(self):
        self.assertEqual(old_stars_trial(Random(3), "L", 20),
                         old_stars_trial(Random(3), "L", 20))


if __name__ == "__main__":
    unittest.main()
