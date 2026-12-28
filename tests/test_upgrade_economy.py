"""Regression tests for the active Werft upgrade cost progression."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import module_system as modules
import economy_pricing


class UpgradeCostCurveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cs_upgrade_costs_")
        root = Path(self.temp.name)
        self.save_path_patch = mock.patch.object(
            modules, "SAVE_PATH", root / "modules.json")
        self.legacy_patch = mock.patch.object(
            modules, "legacy_file", lambda _name: root / "missing-legacy.json")
        self.save_path_patch.start()
        self.legacy_patch.start()
        self.addCleanup(self.save_path_patch.stop)
        self.addCleanup(self.legacy_patch.stop)
        self.addCleanup(self.temp.cleanup)

    def test_cost_formula_uses_central_growth_and_preserves_base_weights(self):
        self.assertEqual(modules.module_upgrade_cost("kanonen", 1), 189)
        self.assertEqual(modules.module_upgrade_cost("kanonen", 2), 511)
        self.assertEqual(modules.module_upgrade_cost("kanonen", 3), 765)
        self.assertEqual(modules.module_upgrade_cost("kanonen", 4), 1480)
        self.assertEqual(modules.module_upgrade_cost("huelle", 1), 416)
        self.assertEqual(modules.module_upgrade_cost("reaktor", 1), 340)

    def test_all_module_levels_have_a_positive_price_and_total(self):
        fortress = modules.FortressModules(persistence_enabled=False)
        for key in ("kanonen", "schild", "huelle", "reaktor", "antrieb",
                    "hangar", "radar", "reparatur"):
            with self.subTest(key=key):
                costs = [modules.module_upgrade_cost(key, level)
                         for level in range(1, fortress.get(key).max_level)]
                self.assertTrue(all(cost > 0 for cost in costs))
                self.assertEqual(
                    sum(costs), modules.module_total_upgrade_cost(key))
                self.assertGreater(costs[-1], costs[0])

    def test_hull_and_reactor_share_the_module_curve(self):
        for level in range(1, 15):
            with self.subTest(level=level):
                factor = modules.upgrade_cost_factor(level)
                expected_hull = round(220 * modules.UPGRADE_COST_SCALE
                                      * factor * modules.BAL_COST_MULT)
                expected_reactor = round(180 * modules.UPGRADE_COST_SCALE
                                         * factor * modules.BAL_COST_MULT)
                factor = economy_pricing.MODULE_PRICE_MULTIPLIERS.get(level + 1, 1)
                self.assertEqual(modules.module_upgrade_cost("huelle", level),
                                 round(expected_hull * factor))
                self.assertEqual(modules.module_upgrade_cost("reaktor", level),
                                 round(expected_reactor * factor))

    def test_contract_discount_matches_displayed_and_charged_module_price(self):
        fortress = modules.FortressModules()
        fortress.cost_discount = 0.20
        fortress.credits = 100_000
        fortress.cosmetic_hull = 2
        fortress.completed_stages = [(1, 1)]
        expected = round(modules.module_upgrade_cost("kanonen", 1) * 0.8)
        self.assertEqual(fortress.module_upgrade_price("kanonen"), expected)
        with mock.patch.object(fortress, "save", return_value=True):
            fortress.upgrade("kanonen")
        self.assertEqual(fortress.credits, 100_000 - expected)
        self.assertEqual(fortress.get("kanonen").level, 2)

    def test_ship_hull_cost_uses_new_curve_and_existing_discount(self):
        fortress = modules.FortressModules()
        self.assertEqual(fortress.ship_upgrade_cost(level=1), 300)
        fortress.cost_discount = 0.20
        self.assertEqual(fortress.ship_upgrade_cost(level=1), 240)

    def test_hull_list_prices_and_gates_remain_independent(self):
        fortress = modules.FortressModules(persistence_enabled=False)
        expected = [300, 2000, 4500, 10000, 21000, 50000, 105000, 140000, 175000, 350000, 900000]
        self.assertEqual([fortress.ship_upgrade_cost(i) for i in range(1, 12)], expected)
        self.assertIsNone(fortress.ship_upgrade_cost(12))
        for key in fortress.modules:
            for level in range(6, fortress.get(key).max_level):
                self.assertEqual(modules.module_upgrade_cost(key, level),
                                 modules.legacy_module_upgrade_cost(key, level))


if __name__ == "__main__":
    unittest.main()
