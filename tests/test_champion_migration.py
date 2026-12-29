import json
from pathlib import Path
import tempfile
import unittest

from champion_migration import backup_slot, needs_backup
from summon_system import SummonSystem


class ChampionMigrationTests(unittest.TestCase):
    def test_backup_is_complete_and_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            slot = root / "slot_1"
            slot.mkdir()
            (slot / "modules.json").write_bytes(b"original")
            (slot / "skills.json").write_bytes(b"skills")
            a = backup_slot(slot, root / "backups")
            self.assertEqual(a, backup_slot(slot, root / "backups"))
            self.assertEqual((a / "slot/modules.json").read_bytes(), b"original")
            self.assertEqual((a / "slot/skills.json").read_bytes(), b"skills")
            (a / "slot/skills.json").write_bytes(b"corrupt")
            with self.assertRaises(OSError):
                backup_slot(slot, root / "backups")

    def test_unknown_records_roundtrip_without_payment(self):
        raw = {"owned": {"ingenieur": 2, "unknown_hero": 3},
               "equipped": ["unknown_hero", "ingenieur", None],
               "champion_levels": {"unknown_hero": 7},
               "champion_xp": {"unknown_hero": 12}, "pity_epic": 4}
        system = SummonSystem()
        import copy
        original = copy.deepcopy(raw)
        with self.assertRaises(ValueError):
            system.restore(raw)
        self.assertEqual(raw, original)
        self.assertFalse(system.v2.stars)
        raw["owned"].pop("unknown_hero")
        raw["equipped"] = ["ingenieur", None]
        raw["champion_levels"] = {"ingenieur": 7}
        raw["champion_xp"] = {"ingenieur": 12}
        system.restore(raw)
        saved = system.serialize()
        self.assertEqual(saved["legacy_snapshot"]["owned"]["ingenieur"], 2)
        self.assertEqual(saved["owned"]["ingenieur"], 1)
        again = SummonSystem()
        again.restore(saved)
        self.assertEqual(again.serialize(), saved)
        self.assertTrue(needs_backup({"rpg": {"summon": raw}}))
        self.assertFalse(needs_backup({"rpg": {"summon": saved}}))
