"""Constructed profile copies only. No game save loaders are invoked."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from skilltree_v2 import SkillService, load_catalog
from skilltree_v2.migration import current_legacy_reference
from skilltree_v2.migration_preview import MODULES, SKILLS, V2, format_report, preview_profile


class MigrationPreviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.profile = self.root / "copy"
        self.profile.mkdir()
        self.evidence = self.root / "evidence.json"

    @staticmethod
    def write(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True), encoding="utf-8")

    def setup_copy(self, ranks=None, level=1, stages=None, campaigns=None, wallet=0, ng=0,
                   tariff=False, extra=None):
        modules = {"data_cores": wallet, "rpg": {"progress": {"level": level}},
                   "completed_stages": stages or [], "completed_campaigns": campaigns or [],
                   "ng_plus": ng}
        self.write(self.profile / MODULES, modules)
        self.write(self.profile / SKILLS, {"levels": ranks or {}})
        evidence = {"profile_id": "test-slot", "modules_profile_id": "test-slot",
                    "skills_profile_id": "test-slot", "wallet_profile_id": "test-slot",
                    "modules_sha256": hashlib.sha256((self.profile / MODULES).read_bytes()).hexdigest(),
                    "skills_sha256": hashlib.sha256((self.profile / SKILLS).read_bytes()).hexdigest(),
                    "tariffs": [{"id": "reference-v1", "reference": "Constructed verified tariff"}]
                    if tariff else []}
        if extra:
            evidence.update(extra)
        self.write(self.evidence, evidence)
        return evidence

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def test_new_profile_and_reference_example_are_repeatable_and_read_only(self):
        self.setup_copy()
        before = self.snapshot()
        a = preview_profile(self.profile, self.evidence)
        self.assertEqual((a["status"], a["refund_range"], a["wallet_after"]), ("migrierbar", [0, 0], 0))
        self.assertEqual(a["progress"]["earned_sp"], 1)
        self.assertEqual(a, preview_profile(self.profile, self.evidence))
        self.assertEqual(before, self.snapshot())
        self.setup_copy({"waffen_dmg": 2, "waffen_salve": 1}, level=3, stages=[[1, 5]],
                        wallet=16, tariff=True)
        before = self.snapshot()
        a = preview_profile(self.profile, self.evidence)
        self.assertEqual((a["status"], a["refund_range"], a["wallet_before"], a["wallet_after"]),
                         ("migrierbar", [162, 162], 16, 178))
        self.assertEqual(a["progress"]["earned_sp"], 6)
        self.assertIn("16 → 178", format_report(a))
        self.assertEqual(a, preview_profile(self.profile, self.evidence))
        self.assertEqual(before, self.snapshot())

    def test_all_103_held_ranks(self):
        costs = current_legacy_reference()
        ranks = {sid: len(values) for sid, values in costs.items()}
        self.assertEqual(sum(ranks.values()), 103)
        self.setup_copy(ranks, tariff=True)
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual((result["status"], result["refund_range"], result["wallet_after"]),
                         ("migrierbar", [10984, 10984], 10984))
        self.assertEqual(len(result["legacy_ranks"]), 103)
        self.assertEqual(result["progress"]["earned_sp"], 1)

    def test_unknown_invalid_and_unproven_prices(self):
        for ranks in ({"unknown_legacy": 1}, {"waffen_dmg": 6}, {"waffen_dmg": -1},
                      {"waffen_dmg": True}, {"waffen_dmg": 1.5}):
            with self.subTest(ranks=ranks):
                self.setup_copy(ranks, tariff=True)
                result = preview_profile(self.profile, self.evidence)
                self.assertEqual(result["status"], "klärungsbedürftig")
                self.assertIsNone(result["wallet_after"])
                self.assertIsNone(result["refund_range"])
                self.assertTrue(result["issues"])
        self.setup_copy({"waffen_dmg": 1})
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["status"], "klärungsbedürftig")
        self.assertIsNone(result["refund_range"])

    def test_ambiguous_historical_price_has_range_without_credit(self):
        self.setup_copy({"waffen_dmg": 2, "waffen_salve": 1}, wallet=16, tariff=True,
                        extra={"rank_prices": {"waffen_dmg": {
                            "1": {"prices": [25, 30], "reference": "Two historical tariffs"}}}})
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["refund_range"], [162, 167])
        self.assertEqual(result["status"], "klärungsbedürftig")
        self.assertIsNone(result["wallet_after"])
        self.assertIn("25–30", " ".join(result["issues"]))

    def test_invalid_or_misspelled_price_evidence_blocks_migration(self):
        for prices in ({"waffen_dmg": {"1": None}}, {"waffen_dmg": {"01": {}}}, {"unknown": {}}):
            with self.subTest(prices=prices):
                self.setup_copy({"waffen_dmg": 1}, tariff=True, extra={"rank_prices": prices})
                result = preview_profile(self.profile, self.evidence)
                self.assertEqual(result["status"], "klärungsbedürftig")
                self.assertIsNone(result["wallet_after"])
                self.assertIsNone(result["refund_range"])

    def test_missing_foreign_or_changed_wallet_and_missing_file(self):
        evidence = self.setup_copy({"waffen_dmg": 1}, wallet=16, tariff=True,
                                   extra={"wallet_profile_id": "other-slot"})
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["status"], "klärungsbedürftig")
        self.assertIsNone(result["wallet_after"])
        evidence["wallet_profile_id"] = "test-slot"
        evidence["modules_sha256"] = "wrong"
        self.write(self.evidence, evidence)
        self.assertEqual(preview_profile(self.profile, self.evidence)["status"], "klärungsbedürftig")
        (self.profile / MODULES).unlink()
        result = preview_profile(self.profile, self.evidence)
        self.assertIsNone(result["wallet_before"])
        self.assertEqual(result["status"], "klärungsbedürftig")
        self.setup_copy()
        (self.profile / SKILLS).unlink()
        self.assertEqual(preview_profile(self.profile, self.evidence)["status"], "klärungsbedürftig")

    def test_missing_wallet_and_duplicate_keys_are_not_new_profiles(self):
        self.setup_copy()
        (self.profile / MODULES).write_text('{"data_cores": 0, "data_cores": 5}', encoding="utf-8")
        result = preview_profile(self.profile, self.evidence)
        self.assertIn("Doppelter JSON-Schlüssel", " ".join(result["issues"]))
        self.assertIsNone(result["wallet_after"])
        self.write(self.profile / MODULES, {"rpg": {"progress": {"level": 1}}})
        self.assertIsNone(preview_profile(self.profile, self.evidence)["wallet_before"])

    def test_committed_receipt_blocks_repeat_refund_with_legacy_file(self):
        evidence = self.setup_copy({"waffen_dmg": 2}, wallet=178, tariff=True)
        service = SkillService(load_catalog())
        receipt = service.serialize(service.new_profile("test-slot"))
        receipt["migration_receipt"] = {"profile_id": "test-slot", "migration_id": "skilltree-v2:test-slot",
                                        "status": "committed"}
        self.write(self.profile / V2, receipt)
        self.assertEqual(preview_profile(self.profile, self.evidence)["status"], "klärungsbedürftig")
        evidence["v2_sha256"] = hashlib.sha256((self.profile / V2).read_bytes()).hexdigest()
        self.write(self.evidence, evidence)
        before = self.snapshot()
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["status"], "bereits migriert")
        self.assertIsNone(result["wallet_after"])
        self.assertEqual(before, self.snapshot())

    def test_ng_counter_requires_cycle_evidence_and_cap_is_90(self):
        all_bosses = [[1, 5], [2, 5], [3, 10], [5, 10], [8, 10], [12, 10]]
        evidence = self.setup_copy(level=60, stages=all_bosses, campaigns=list(range(1, 16)), ng=3)
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["status"], "klärungsbedürftig")
        evidence["completed_cycles"] = {"grades": [1, 2, 3], "reference": "Verified distinct cycles"}
        self.write(self.evidence, evidence)
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual((result["status"], result["progress"]["earned_sp"]), ("migrierbar", 90))
        self.assertEqual(result["progress"]["ng_sp"], 12)

    def test_progress_uses_the_same_legacy_restore_as_the_game(self):
        evidence = self.setup_copy(level=1)
        modules = json.loads((self.profile / MODULES).read_text(encoding="utf-8"))
        import rpg_config
        modules["rpg"]["progress"].update(xp=rpg_config.xp_for_level(1), progression_version=2)
        self.write(self.profile / MODULES, modules)
        evidence["modules_sha256"] = hashlib.sha256((self.profile / MODULES).read_bytes()).hexdigest()
        self.write(self.evidence, evidence)
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual((result["status"], result["progress"]["stored_level"],
                          result["progress"]["level"], result["progress"]["earned_sp"]),
                         ("migrierbar", 1, 2, 2))

    def test_completed_sector_proves_mandatory_boss_but_map_pointer_does_not(self):
        self.setup_copy(level=3, campaigns=[1])
        result = preview_profile(self.profile, self.evidence)
        self.assertEqual(result["progress"]["earned_sp"], 8)
        self.assertEqual(result["progress"]["inferred_bosses"], [[1, 5]])
        self.setup_copy(level=3)
        modules = json.loads((self.profile / MODULES).read_text(encoding="utf-8"))
        modules.update(highest_campaign=10, highest_stage=15)
        self.write(self.profile / MODULES, modules)
        evidence = json.loads(self.evidence.read_text(encoding="utf-8"))
        evidence["modules_sha256"] = hashlib.sha256((self.profile / MODULES).read_bytes()).hexdigest()
        self.write(self.evidence, evidence)
        self.assertEqual(preview_profile(self.profile, self.evidence)["progress"]["earned_sp"], 3)

    def test_cli_writes_nothing(self):
        self.setup_copy({"waffen_dmg": 2, "waffen_salve": 1}, level=3, stages=[[1, 5]],
                        wallet=16, tariff=True)
        before = self.snapshot()
        tool = Path(__file__).resolve().parents[1] / "tools" / "preview_skilltree_migration.py"
        p = subprocess.run([sys.executable, "-B", str(tool), "--profile-dir", str(self.profile),
                            "--evidence", str(self.evidence), "--json"], capture_output=True, text=True,
                           encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["wallet_after"], 178)
        self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main()
