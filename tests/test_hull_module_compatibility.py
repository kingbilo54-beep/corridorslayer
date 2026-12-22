"""SHP-01 compatibility, purchase validation and legacy profiles."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from module_system import FortressModules
import upgrade_unlocks as gates


def profile(hull=1):
    m = FortressModules(persistence_enabled=False)
    m.cosmetic_hull = hull
    m.credits, m.data_cores = 10**15, 100
    m.rpg_ref = SimpleNamespace(progress=SimpleNamespace(level=99))
    m.completed_stages = [(s, n) for s in range(1, 16) for n in range(1, 16)]
    return m


class HullCompatibilityTests(unittest.TestCase):
    def test_matrix_shape_monotonic_and_absolute_limits(self):
        m = profile()
        self.assertEqual(len(gates.HULL_MODULE_LIMITS), 12)
        self.assertTrue(all(len(row) == 8 for row in gates.HULL_MODULE_LIMITS))
        for key in gates.MODULE_KEYS:
            caps = [gates.module_limit(h, key) for h in range(1, 13)]
            self.assertEqual(caps, sorted(caps))
            self.assertEqual(caps[-1], m.get(key).max_level)
            for level in range(1, caps[-1] + 1):
                hull = gates.minimum_hull(key, level)
                self.assertGreaterEqual(gates.module_limit(hull, key), level)
                if hull > 1:
                    self.assertLess(gates.module_limit(hull - 1, key), level)
            self.assertIsNone(gates.minimum_hull(key, caps[-1] + 1))
        self.assertEqual(gates.module_limit(1, "kanonen"), 1)
        self.assertEqual(gates.minimum_hull("kanonen", 10), 9)

    def test_every_hull_and_module_boundary_is_enforced_at_purchase(self):
        for hull in range(1, 13):
            for key in gates.MODULE_KEYS:
                with self.subTest(hull=hull, key=key):
                    m = profile(hull)
                    cap = gates.module_limit(hull, key)
                    module = m.get(key)
                    if cap > 1:
                        module.level = cap - 1
                        self.assertTrue(m.upgrade_quote("module", key).ready)
                        m.upgrade(key)
                    self.assertEqual(module.level, cap)
                    quote = m.upgrade_quote("module", key)
                    before = (m.credits, m.data_cores, module.level)
                    if cap == module.max_level:
                        self.assertIsNone(quote)
                    else:
                        self.assertFalse(quote.ready)
                        self.assertTrue(any(not r.met and r.label.startswith("Rumpf")
                                            for r in quote.requirements))
                        with self.assertRaises(ValueError):
                            m.upgrade(key)
                    self.assertEqual((m.credits, m.data_cores, module.level), before)

    def test_each_hull_requires_cannon_and_one_of_seven_choices(self):
        for target, gate in gates.HULL_GATES.items():
            for choice, level in gate.alternatives:
                with self.subTest(target=target, choice=choice):
                    m = profile(target - 1)
                    for key, required in gate.modules:
                        m.get(key).level = required
                    self.assertFalse(m.upgrade_quote("ship").ready)
                    with self.assertRaises(ValueError):
                        m.upgrade_ship()
                    m.get(choice).level = level
                    self.assertTrue(m.upgrade_quote("ship").ready)
                    if gate.modules:
                        key, required = gate.modules[0]
                        m.get(key).level = required - 1
                        self.assertFalse(m.upgrade_quote("ship").ready)
                        m.get(key).level = required
                    m.upgrade_ship()
                    self.assertEqual(m.ship_hull_level, target)

    def test_every_choice_fits_the_previous_hull(self):
        for target, gate in gates.HULL_GATES.items():
            for key, level in (*gate.modules, *gate.alternatives):
                with self.subTest(target=target, key=key):
                    self.assertLessEqual(level, gates.module_limit(target - 1, key))
                    for step in range(2, level + 1):
                        global_gate = gates.MODULE_GATES[min(step, 15)]
                        if (target, key, step) == (12, "huelle", 15) or (
                                target, key, step) == (12, "huelle", 16):
                            self.assertEqual((global_gate.player, global_gate.stages), (32, 160))
                        else:
                            self.assertLessEqual(global_gate.player, gate.player)
                            self.assertLessEqual(global_gate.stages, gate.stages)
                            self.assertLessEqual(global_gate.sectors, gate.sectors)

    def test_all_hulls_reachable_through_real_purchase_paths(self):
        m = profile()
        for target, gate in gates.HULL_GATES.items():
            required = list(gate.modules) + [("antrieb", dict(gate.alternatives)["antrieb"])]
            for key, level in required:
                while m.get(key).level < level:
                    q = m.upgrade_quote("module", key)
                    self.assertTrue(q and q.ready, (target, key, q))
                    m.upgrade(key)
            self.assertTrue(m.upgrade_quote("ship").ready, target)
            m.upgrade_ship()
        self.assertEqual(m.ship_hull_level, 12)

    def test_late_armor_choice_has_its_existing_global_gate(self):
        m = profile(11)
        m.rpg_ref.progress.level = 30
        m.completed_stages = [(s, n) for s in range(1, 11) for n in range(1, 16)]
        m.get("huelle").level = 15
        self.assertFalse(m.upgrade_quote("module", "huelle").ready)
        m.rpg_ref.progress.level = 32
        m.completed_stages.extend([(11, n) for n in range(1, 11)])
        self.assertTrue(m.upgrade_quote("module", "huelle").ready)

    def test_over_limit_legacy_save_preserved_and_next_purchase_waits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.json"
            raw = {"cosmetic_hull": 3, "credits": 10**12, "data_cores": 7,
                   "levels": {"kanonen": 8, "huelle": 12},
                   "rpg": {"progress": {"level": 99}},
                   "completed_stages": [[s, n] for s in range(1, 16) for n in range(1, 16)]}
            path.write_bytes(json.dumps(raw).encode())
            m = FortressModules(save_path=path)
            self.assertEqual((m.get("kanonen").level, m.get("huelle").level), (8, 12))
            before = path.read_bytes()
            self.assertFalse(m.upgrade_quote("module", "kanonen").ready)
            with self.assertRaises(ValueError):
                m.upgrade("kanonen")
            self.assertEqual(path.read_bytes(), before)
            m.cosmetic_hull = 8
            self.assertTrue(m.upgrade_quote("module", "kanonen").ready)
            m.upgrade("kanonen")
            self.assertEqual(FortressModules(save_path=path).get("kanonen").level, 9)
            self.assertEqual(m.get("huelle").level, 12)

    def test_alternative_details_are_explicit_and_grouped(self):
        q = profile(1).upgrade_quote("ship")
        group = next(r for r in q.requirements if isinstance(r, gates.AnyModuleRequirement))
        self.assertFalse(group.met)
        self.assertEqual(len(group.options), 7)
        rows = gates.detail_rows(q.requirements)
        self.assertIn((group,), rows)
        self.assertTrue(all((r,) in rows or any(r in row for row in rows) for r in group.options))


if __name__ == "__main__":
    unittest.main()
