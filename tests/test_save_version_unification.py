"""Version unification and crash-safe migration, using disposable profiles only."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from module_system import FortressModules
from save_migration import migrate_slot, preview_slot
from save_slots import MODULES, SKILLS
from save_store import SAVE_SCHEMA_VERSION, read_json, write_json


class SaveVersionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.slot = self.root / "slot_1"
        self.slot.mkdir()
        self.backups = self.root / "backups"
        self.modules = self.slot / MODULES
        self.skills = self.slot / SKILLS
        write_json(self.modules, {
            "data_cores": 16, "credits": 1234, "ng_plus": 0,
            "completed_stages": [[1, 5]], "completed_campaigns": [],
            "rpg": {"progress": {"level": 3, "xp": 0, "progression_version": 2}},
            "levels": {"kanonen": 2, "future_module": 7},
            "unknown_inventory": {"item": 3}, "pending_idle_report": {"credits": 9},
        })
        write_json(self.skills, {"levels": {}})

    def test_preview_is_read_only_and_missing_file_blocks(self):
        before = (self.modules.read_bytes(), self.skills.read_bytes())
        plan = preview_slot(self.slot)
        self.assertTrue(plan.ready, plan.reason)
        self.assertEqual(preview_slot(self.slot), plan)
        self.assertEqual((self.modules.read_bytes(), self.skills.read_bytes()), before)
        self.assertFalse(self.backups.exists())
        self.skills.unlink()
        self.assertFalse(preview_slot(self.slot).ready)

    def test_atomic_backup_preserves_payload_and_repeated_call_cannot_pay(self):
        original = self.modules.read_bytes()
        original_skills = self.skills.read_bytes()
        plan = preview_slot(self.slot)
        with patch("save_migration.write_json", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                migrate_slot(self.slot, self.backups, plan.snapshot, slot=1)
        self.assertEqual(self.modules.read_bytes(), original)
        self.assertTrue(list(self.backups.rglob("manifest.json")))
        migrate_slot(self.slot, self.backups, plan.snapshot, slot=1)
        data = read_json(self.modules)
        self.assertEqual(data["save_schema_version"], SAVE_SCHEMA_VERSION)
        self.assertEqual(data["data_cores"], 16)
        self.assertEqual(data["unknown_inventory"], {"item": 3})
        self.assertEqual(data["pending_idle_report"], {"credits": 9})
        self.assertEqual(self.skills.read_bytes(), original_skills)
        manifests = list(self.backups.rglob("manifest.json"))
        self.assertTrue(manifests)
        backup = manifests[0].parent / "slot"
        self.assertEqual((backup / MODULES).read_bytes(), original)
        self.assertEqual((backup / SKILLS).read_bytes(), original_skills)
        restored = self.root / "restored"
        restored.mkdir()
        (restored / MODULES).write_bytes((backup / MODULES).read_bytes())
        (restored / SKILLS).write_bytes((backup / SKILLS).read_bytes())
        self.assertTrue(preview_slot(restored).ready)
        after = self.modules.read_bytes()
        with self.assertRaises(ValueError):
            migrate_slot(self.slot, self.backups, plan.snapshot, slot=1)
        self.assertEqual(self.modules.read_bytes(), after)
        loaded = FortressModules(save_path=self.modules)
        self.assertIsNone(loaded.load_error)
        self.assertTrue(loaded.save())
        self.assertEqual(read_json(self.modules)["levels"]["future_module"], 7)
        self.assertEqual(read_json(self.modules)["unknown_inventory"], {"item": 3})

    def test_any_snapshot_change_blocks_commit(self):
        plan = preview_slot(self.slot)
        data = read_json(self.modules)
        data["credits"] += 1
        write_json(self.modules, data)
        before = self.modules.read_bytes()
        with self.assertRaises(ValueError):
            migrate_slot(self.slot, self.backups, plan.snapshot, slot=1)
        self.assertEqual(self.modules.read_bytes(), before)
        self.assertFalse(self.backups.exists())

    def test_unverified_ranks_and_invalid_module_levels_block(self):
        write_json(self.skills, {"levels": {"waffen_dmg": 2}})
        self.assertFalse(preview_slot(self.slot).ready)
        write_json(self.skills, {"levels": {"unknown": 1}})
        self.assertFalse(preview_slot(self.slot).ready)
        write_json(self.skills, {"levels": {}})
        data = read_json(self.modules)
        data["levels"]["kanonen"] = 9999
        write_json(self.modules, data)
        self.assertFalse(preview_slot(self.slot).ready)
        self.assertIsNotNone(FortressModules(save_path=self.modules).load_error)

    def test_conflicting_legacy_identity_blocks_even_without_ranks(self):
        write_json(self.skills, {"levels": {}, "profile_id": "foreign"})
        self.assertFalse(preview_slot(self.slot).ready)
        self.assertFalse(self.backups.exists())

    def test_existing_v2_does_not_silently_change_schema_on_save(self):
        from skilltree_v2 import live_profile
        data = read_json(self.modules)
        data["skilltree_state"] = live_profile.new_state("test-profile")
        write_json(self.modules, data)
        loaded = FortressModules(save_path=self.modules)
        self.assertIsNone(loaded.load_error)
        self.assertTrue(loaded.save())
        self.assertNotIn("save_schema_version", read_json(self.modules))
        self.assertEqual(read_json(self.modules)["skilltree_state"], data["skilltree_state"])

    def test_future_schema_and_missing_v2_rejected(self):
        data = read_json(self.modules)
        for version in (SAVE_SCHEMA_VERSION, SAVE_SCHEMA_VERSION + 1):
            data["save_schema_version"] = version
            write_json(self.modules, data)
            self.assertIsNotNone(FortressModules(save_path=self.modules).load_error)


if __name__ == "__main__":
    unittest.main()
