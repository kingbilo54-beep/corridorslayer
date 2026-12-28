import json
import unittest
from types import SimpleNamespace
from unittest import mock

import idle_economy as idle
import pve_system as pve
import rpg_config as cfg


class IdleEconomyTests(unittest.TestCase):
    START = 1_000_000.0

    def test_grace_is_not_retroactive(self):
        s = idle.initial_state()
        self.assertEqual(idle.advance(s, self.START, self.START + 7199, 100), (0, 0))
        self.assertEqual(idle.advance(s, self.START + 7199, self.START + 7200, 100), (0, 0))
        credits, _ = idle.advance(s, self.START + 7200, self.START + 7260, 100)
        self.assertEqual(credits, int(100 * .22 * .45 * .55 * .55 * 60 * idle.CREDIT_SCALE))

    def test_live_offline_and_restarts_share_budget(self):
        whole = idle.initial_state()
        expected = idle.advance(whole, self.START, self.START + 24 * 3600, 1000, 1.2, .45)
        state = idle.initial_state()
        total = [0, 0]
        for offset in range(0, 24 * 3600, 137):
            state = json.loads(json.dumps(state))
            result = idle.advance(state, self.START + offset,
                                  self.START + min(24 * 3600, offset + 137), 1000, 1.2, .45)
            total = [a + b for a, b in zip(total, result)]
        self.assertEqual(tuple(total), expected)
        self.assertEqual(state["paid_seconds"], idle.PAID_LIMIT)
        self.assertEqual(state["cores_used"], 5)
        self.assertEqual(idle.advance(state, self.START, self.START + 24 * 3600, 1000), (0, 0))

    def test_credit_cap_scaled_and_skills_cannot_exceed_it(self):
        state = idle.initial_state()
        credits, cores = idle.advance(state, self.START, self.START + 20 * 3600, 1000, 3, 10, .5)
        self.assertEqual(credits, int(cfg.idle_report_cap_credits(1000, .5, 3) * idle.CREDIT_SCALE))
        self.assertEqual(cores, 5)
        self.assertEqual(idle.advance(state, self.START + 20 * 3600,
                                      self.START + 23 * 3600, 1000, 3, 10, .5), (0, 0))

    def test_new_normal_pool_cannot_raise_legacy_credit_ceiling(self):
        state = idle.initial_state()
        _, _ = idle.advance(state, self.START, self.START + 24 * 3600,
                            1122, 1.11, .45, 0, cap_nominal=678)
        self.assertEqual(state["credits_used"],
                         int(cfg.idle_report_cap_credits(678, 0, 1.11) * idle.CREDIT_SCALE))

    def test_window_rollover_splits_and_preserves_grace(self):
        state = idle.initial_state()
        first = idle.advance(state, self.START, self.START + idle.WINDOW, 1000)
        second = idle.advance(state, self.START + idle.WINDOW,
                              self.START + 2 * idle.WINDOW, 1000)
        self.assertGreater(first[0], 0)
        self.assertGreater(second[0], 0)
        self.assertEqual((first[1], second[1]), (5, 5))
        self.assertEqual(state["window_start"], self.START + idle.WINDOW)
        self.assertEqual(state["grace_seconds"], idle.GRACE)

    def test_migration_reserves_pending_without_changing_it(self):
        pending = {"credits": 1234, "cores": 9, "capped_s": 3600}
        state = idle.migrate_state(self.START, 100, 2, 30, pending)
        self.assertEqual(state["paid_seconds"], 3700)
        self.assertEqual(state["credits_used"], 1264)
        self.assertEqual(state["cores_used"], 5)
        self.assertEqual(pending, {"credits": 1234, "cores": 9, "capped_s": 3600})
        self.assertEqual(idle.restore_state(json.loads(json.dumps(state)), idle.initial_state()), state)

    def test_sector_pool_and_ng_boundary(self):
        self.assertEqual(pve.idle_nominal_reward(1, 16, 16), 0)
        # If a real sector has no unlocked roster entry, gameplay itself falls
        # back to the normal starter enemy. Offline follows that exact rule.
        self.assertGreater(pve.idle_nominal_reward(5, 3, 3), 0)
        self.assertGreater(pve.idle_nominal_reward(5, 16, 15), 0)
        self.assertNotEqual(pve.idle_nominal_reward(5, 16, 15),
                            pve.stage_nominal_reward(5, 16, 15))
        state = idle.initial_state()
        self.assertEqual(idle.advance(state, self.START, self.START + idle.WINDOW, 0), (0, 0))
        self.assertEqual(state["paid_seconds"], 0)

    def test_clock_rollback_cannot_repay(self):
        state = idle.initial_state()
        idle.advance(state, self.START, self.START + 4 * 3600, 1000)
        self.assertEqual(idle.advance(state, self.START, self.START + 3 * 3600, 1000), (0, 0))

    def test_game_live_and_offline_share_saved_state(self):
        import main
        game = object.__new__(main.Game)
        game.modules = SimpleNamespace(idle_economy=idle.initial_state(), prev_saved_at=self.START,
                                       highest_campaign=16, highest_stage=1, ship_level=16, ng_plus=1)
        game.rpg = SimpleNamespace(stat_bonuses=lambda: {"dmg_pct": 0})
        game.summon = SimpleNamespace(equipped_heroes=lambda: [])
        game.skills = SimpleNamespace(modifiers=lambda: {"idle_pct": .45})
        game.idle_combat = SimpleNamespace(credits=0, data_cores_earned=0, idle_loot_earned=0)
        game._idle_live_at = self.START
        with mock.patch.object(main.pve_sys, "idle_nominal_reward", return_value=1000) as pool, \
             mock.patch.object(main.pve_sys, "stage_nominal_reward", return_value=1000), \
             mock.patch.object(main.time, "time", return_value=self.START + 3 * 3600):
            game._advance_live_idle()
            game.modules.prev_saved_at = self.START + 3 * 3600
            self.assertIsNone(game._compute_idle_report())
            pool.assert_called_once_with(1, 16, campaign_id=15)
        with mock.patch.object(main.time, "time", return_value=self.START + 24 * 3600), \
             mock.patch.object(main.pve_sys, "idle_nominal_reward", return_value=1000), \
             mock.patch.object(main.pve_sys, "stage_nominal_reward", return_value=1000):
            report = game._compute_idle_report()
        self.assertEqual(game.idle_combat.data_cores_earned + report["cores"], 5)
        self.assertEqual(game.modules.idle_economy["paid_seconds"], idle.PAID_LIMIT)


if __name__ == "__main__":
    unittest.main()
