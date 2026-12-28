import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import rpg_config
from module_system import FortressModules, SHIP_MAX_LEVEL
from rpg_progression import PlayerProgress
from upgrade_unlocks import HULL_GATES, MODULE_GATES, campaign_progress


class UpgradeUnlockTests(unittest.TestCase):
    def setUp(self):
        self.modules = FortressModules(persistence_enabled=False)
        self.progress = PlayerProgress()
        self.modules.rpg_ref = SimpleNamespace(progress=self.progress)

    def test_new_game_starts_empty_and_cannot_buy_with_credits_alone(self):
        m = self.modules
        self.assertEqual((m.credits, m.data_cores, m.ship_hull_level), (0, 0, 1))
        self.assertTrue(all(item.level == 1 for item in m.modules.values()))
        m.credits = 1000000
        for buy in (lambda: m.upgrade("kanonen"), m.upgrade_ship):
            with self.assertRaises(ValueError):
                buy()
        self.assertEqual((m.credits, m.ship_hull_level, m.get("kanonen").level),
                         (1000000, 1, 1))

    def test_discount_and_all_requirements_used_for_purchase(self):
        m = self.modules
        m.cost_discount = 0.2
        m.completed_stages = [(1, 1)]
        price = m.module_upgrade_price("antrieb")
        m.credits = price - 1
        self.assertFalse(m.upgrade_quote("module", "antrieb").ready)
        with self.assertRaises(ValueError):
            m.upgrade("antrieb")
        m.credits += 1
        quote = m.upgrade_quote("module", "antrieb")
        self.assertTrue(quote.ready)
        self.assertEqual(quote.credits, price)
        m.upgrade("antrieb")
        self.assertEqual((m.credits, m.get("antrieb").level), (0, 2))
        self.assertFalse(m.upgrade_quote("module", "antrieb").ready)

    def test_unique_campaign_progress_and_legacy_fallback(self):
        m = self.modules
        m.completed_stages = [(1, 1), (1, 1), (1, 15), (99, 1), (2, 1)]
        m.completed_campaigns = [1, 1, 99]
        self.assertEqual(campaign_progress(m), (16, 1))
        m.completed_stages = []
        m.completed_campaigns = [1]
        m.highest_campaign, m.highest_stage = 2, 4
        self.assertEqual(campaign_progress(m), (18, 1))

    def test_late_hull_consumes_cores_and_rolls_back_on_save_failure(self):
        m = self.modules
        m.cosmetic_hull = 5
        self.progress.level = 12
        m.completed_stages = [(sector, stage) for sector in range(1, 4)
                              for stage in range(1, 16)]
        for key in ("kanonen", "huelle"):
            m.get(key).level = 6
        m.get("reaktor").level = 5
        m.credits = 10000000
        m.data_cores = 0
        with self.assertRaises(ValueError):
            m.upgrade_ship()
        m.data_cores = m.upgrade_quote("ship").cores
        before = (m.credits, m.data_cores, m.ship_hull_level)
        with mock.patch.object(m, "save", return_value=False):
            with self.assertRaises(OSError):
                m.upgrade_ship()
        self.assertEqual((m.credits, m.data_cores, m.ship_hull_level), before)
        price = m.upgrade_ship()
        self.assertEqual((m.credits, m.data_cores, m.ship_hull_level),
                         (before[0] - price, 0, 6))

    def test_module_save_failure_does_not_spend_or_upgrade(self):
        m = self.modules
        m.completed_stages = [(1, 1)]
        m.credits = 1000
        with mock.patch.object(m, "save", return_value=False):
            with self.assertRaises(OSError):
                m.upgrade("antrieb")
        self.assertEqual((m.credits, m.get("antrieb").level), (1000, 1))

    def test_existing_save_and_restart_preserve_earned_levels_and_balance(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.json"
            original = {"credits": 500, "data_cores": 7, "cosmetic_hull": 3,
                        "levels": {"kanonen": 4, "schild": 2},
                        "highest_campaign": 1, "highest_stage": 4,
                        "rpg": {"progress": {"level": 4, "xp": 20,
                                             "progression_version": 2}}}
            path.write_text(json.dumps(original), encoding="utf-8")
            m = FortressModules(save_path=path)
            self.assertEqual((m.credits, m.data_cores, m.ship_hull_level,
                              m.get("kanonen").level), (500, 7, 3, 4))
            self.assertEqual(m.upgrade_quote("module", "kanonen").requirements[0].current, 4)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), original)
            m.save()
            restored = FortressModules(save_path=path)
            self.assertEqual((restored.credits, restored.data_cores,
                              restored.ship_hull_level, restored.get("kanonen").level),
                             (500, 7, 3, 4))
            self.assertEqual(restored.rpg_raw, original["rpg"])

    def test_all_gates_reachable_in_first_campaign_without_repeats(self):
        m = self.modules
        # Isolate gating from price affordability. Check XP from actual first clears.
        m.credits, m.data_cores = 10**12, 10**6
        self.assertEqual(set(HULL_GATES), set(range(2, SHIP_MAX_LEVEL + 1)))
        self.assertEqual(set(MODULE_GATES), set(range(2, 16)))
        for sector in range(1, rpg_config.CAMPAIGN_COUNT + 1):
            for stage in range(1, 16):
                m.complete_stage(sector, stage, 0)
                ups, _ = self.progress.add_xp(rpg_config.campaign_xp(stage))
                m.data_cores += ups * rpg_config.LEVEL_REWARD_CORES
                for key in m.modules:
                    while (q := m.upgrade_quote("module", key)) and q.ready:
                        m.upgrade(key)
                while (q := m.upgrade_quote("ship")) and q.ready:
                    m.upgrade_ship()
        self.assertEqual(m.ship_hull_level, SHIP_MAX_LEVEL)
        self.assertTrue(all(item.level == item.max_level for item in m.modules.values()))
        self.assertIsNone(m.upgrade_quote("ship"))

    def test_early_upgrades_do_not_require_a_boss_clear(self):
        m = self.modules
        m.credits = 100000
        for stage in range(1, 5):
            m.complete_stage(1, stage, 0)
            self.progress.add_xp(rpg_config.campaign_xp(stage))
            if stage == 1:
                m.upgrade("antrieb")
        self.assertTrue(m.upgrade_quote("ship").ready)
        m.upgrade_ship()
        m.upgrade("kanonen")
        self.assertEqual((m.ship_hull_level, m.get("kanonen").level), (2, 2))

    def test_hull_four_can_be_unlocked_before_second_boss(self):
        m = self.modules
        m.cosmetic_hull = 3
        self.progress.level = 6
        m.completed_stages = [(1, stage) for stage in range(1, 10)]
        for key, level in HULL_GATES[4].modules:
            m.get(key).level = level
        key, level = HULL_GATES[4].alternatives[0]
        m.get(key).level = level
        m.credits = m.ship_upgrade_cost()
        self.assertTrue(m.upgrade_quote("ship").ready)


if __name__ == "__main__":
    unittest.main()
