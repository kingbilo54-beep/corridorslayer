import unittest
from random import Random

from tools.champion_v2_model import (
    ABILITIES, CAPS, HEROES, ability_raw, batch_cost, damage_scale, heal_fraction,
    mission_xp, percentile, shard_event, simulate, team_projection, xp_step, xp_total,
)


class ChampionProposalTests(unittest.TestCase):
    def test_caps_and_xp(self):
        self.assertEqual(CAPS, (40, 50, 60, 70, 75, 80))
        self.assertEqual(xp_step(1), 60)
        self.assertEqual(xp_total(80), 61604)
        self.assertTrue(all(xp_step(i+1) > xp_step(i) for i in range(1, 79)))
        for bad in (0, 81):
            with self.assertRaises(ValueError):
                xp_total(bad)

    def test_star_limits(self):
        self.assertEqual(damage_scale(1, 0), 1)
        self.assertAlmostEqual(damage_scale(80, 5), 1.474*1.4)
        self.assertLessEqual(heal_fraction(80, 5), .16)
        for level, stars in ((41, 0), (81, 5), (1, -1), (1, 6)):
            with self.assertRaises(ValueError):
                damage_scale(level, stars)

    def test_guarantee_modes(self):
        self.assertTrue(shard_event(Random(1), 70, 0, "fixed")[3])
        self.assertFalse(shard_event(Random(1), 69, 0, "fixed")[3])
        self.assertTrue(shard_event(Random(1), 80, 69, "reset")[3])
        self.assertFalse(shard_event(Random(1), 70, 0, "reset")[3])
        self.assertFalse(shard_event(Random(1), 70, 69, "none")[3])

    def test_costs_and_percentiles(self):
        self.assertEqual([batch_cost(n) for n in (0, 1, 8, 9, 10, 11, 20)],
                         [0, 4, 32, 36, 36, 40, 72])
        self.assertEqual(percentile([4, 1, 3, 2], .5), 2)
        with self.assertRaises(ValueError):
            batch_cost(-1)

    def test_reproducibility_and_shard_thresholds(self):
        a = simulate("fixed", 4)
        self.assertEqual(a, simulate("fixed", 4))
        for hero in HEROES:
            self.assertLessEqual(a[hero]["first"]["mean"], a[hero]["five_stars"]["mean"])
        self.assertGreaterEqual(a["all_six"]["five_stars"]["mean"],
                                max(a[h]["five_stars"]["mean"] for h in HEROES))

    def test_ability_unlocks_and_caps(self):
        self.assertEqual(set(ABILITIES), set(HEROES))
        with self.assertRaises(ValueError):
            ability_raw("lunara", 2, 40, 0, 100, 2)
        self.assertEqual(ability_raw("nova", 0, 1, 0, 100, 1, module=True), 330)
        self.assertAlmostEqual(ability_raw("solaris", 0, 1, 0, 100, 9), 924)
        self.assertEqual(ability_raw("solaris", 0, 1, 0, 100, 0), 0)

    def test_team_legality_and_roles(self):
        team = ("ingenieur", "lyra", "nova", "kuroi")
        a = team_projection("lunara", team)
        b = team_projection("solaris", team)
        self.assertGreater(a["max_hull"], b["max_hull"])
        self.assertGreater(b["dps"], a["dps"])
        self.assertGreater(a["heal_upper"], 0)
        with self.assertRaises(ValueError):
            team_projection("nova", team)
        with self.assertRaises(ValueError):
            team_projection("lunara", ("lunara", *team[:3]))

    def test_mission_xp(self):
        self.assertEqual(mission_xp(1, 1), 80)
        self.assertEqual(mission_xp(8, 15), 330)
        self.assertEqual(mission_xp(8, 15, True), 165)
        with self.assertRaises(ValueError):
            mission_xp(16, 1)


if __name__ == "__main__":
    unittest.main()
