import copy
import unittest
import uuid

from skilltree_v2 import live_profile as live


class ReferenceConsentTests(unittest.TestCase):
    def setUp(self):
        self.modules = {
            "data_cores": 25, "ng_plus": 2, "skill_respec_pending": False,
            "completed_campaigns": list(range(1, 16)),
            "completed_stages": [[s, n] for s in range(1, 16) for n in range(1, 16)],
            "rpg": {"progress": {"level": 46, "xp": 0, "progression_version": 2}},
        }
        self.skills = {"levels": {"waffen_dmg": 5, "waffen_salve": 2, "waffen_rate": 5,
                                  "spez_adrenalin": 3, "vert_nano": 1}}
        self.consent = live.ReferenceConsent(1, live.digest(self.modules), live.digest(self.skills),
            str(uuid.uuid4()), "2026-12-19T00:00:00Z", 25, 1545, 78)

    def plan(self, modules=None, skills=None, slot=1):
        return live.plan_migration(modules if modules is not None else self.modules,
            skills if skills is not None else self.skills, slot=slot, reference_consent=self.consent)

    def test_explicit_consent_and_receipt(self):
        self.assertFalse(live.plan_migration(self.modules, self.skills).ready)
        plan = self.plan()
        self.assertTrue(plan.ready, plan.reason)
        self.assertEqual((plan.before, plan.refund, plan.after), (25, 1545, 1570))
        state, profile = live.prepare_migration(self.modules, self.skills, plan,
            slot=1, reference_consent=self.consent)
        self.assertEqual(live.service().free_points(profile), 78)
        self.assertEqual(state["migration_receipt"]["consent"]["tariff"], "reference-v1")
        self.assertEqual(live.load_state(state), profile)
        migrated = {**self.modules, "data_cores": 1570, "skilltree_state": state}
        self.assertFalse(self.plan(modules=migrated).ready)

    def test_changed_slot_or_input_is_rejected(self):
        self.assertFalse(self.plan(slot=2).ready)
        changed = copy.deepcopy(self.modules)
        changed["data_cores"] += 1
        self.assertFalse(self.plan(modules=changed).ready)
        plan = self.plan()
        with self.assertRaises(ValueError):
            live.prepare_migration(changed, self.skills, plan, slot=1, reference_consent=self.consent)


if __name__ == "__main__":
    unittest.main()
