"""Regression tests for the isolated v2 foundation. No game saves are opened."""
import json
import unittest
from dataclasses import replace

from skilltree_v2 import Profile, ProgressEvidence, RuleViolation, SkillService, load_catalog
from skilltree_v2.migration import (
    VerifiedPrice, active_stat_source, current_legacy_reference, legacy_progress,
    preview_legacy_migration,
)
from skilltree_v2.service import ResetReceipt
from skilltree_v2.verification import verify_catalog


class SkilltreeFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.service = SkillService(cls.catalog)

    def new(self):
        return self.service.new_profile("test-profile")

    def full_progress(self):
        p = self.service.record_level(self.new(), 60)
        for cycle in range(3):
            for sector in range(1, 16):
                p = self.service.record_sector(p, sector, cycle)
        for sector, stage in self.catalog.awards.bosses:
            p = self.service.record_boss(p, sector, stage)
        return p

    def test_catalog_shape_and_explicit_gates(self):
        c = self.catalog
        self.assertEqual(len(c.skills), 60)
        self.assertEqual(sum(s.max_rank for s in c.skills.values()), 114)
        self.assertEqual(len(c.trees), 6)
        for tree in c.trees:
            skills = c.tree_skills(tree)
            self.assertEqual(len(skills), 10)
            self.assertEqual(sum(sum(s.costs) for s in skills), 36)
            self.assertEqual(sum(s.capstone for s in skills), 1)
        self.assertEqual([(r.skill, r.rank) for r in c.skills["U10"].requires_all],
                         [("U8", 1), ("U3", 1)])
        self.assertEqual({r.skill for r in c.skills["K10"].requires_any}, {"K7", "K9"})
        self.assertIn(("L2", 1), [(r.skill, r.rank) for r in c.skills["L9"].requires_all])

    def test_all_reachable_rank_distributions(self):
        result = verify_catalog(self.catalog)
        self.assertEqual([t.states for t in result.trees], [900, 860, 900, 900, 843, 891])
        for tree in result.trees:
            self.assertEqual(tree.max_sp, 36)
            self.assertEqual(tree.earliest_capstone_sp, 30)
            self.assertTrue(tree.all_ranks_reachable)
        self.assertTrue(all(result.profiles_by_sp))
        self.assertEqual(result.profile_count, 237114973555120334)

    def test_level_awards_and_monotonicity(self):
        p = self.new()
        self.assertEqual(self.service.free_points(p), 1)
        for level, expected in ((2, 2), (20, 20), (21, 20), (23, 20), (24, 21),
                                (59, 29), (60, 30)):
            p = self.service.record_level(p, level)
            self.assertEqual(self.service.free_points(p), expected)
        self.assertEqual(self.service.record_level(p, 1), p)
        for value in (0, 61, True, 2.0):
            with self.assertRaises(RuleViolation):
                self.service.record_level(p, value)

    def test_repeat_and_ng_awards_cannot_farm(self):
        p = self.new()
        with self.assertRaises(RuleViolation):
            self.service.record_sector(p, 1, 1)
        p = self.service.record_sector(p, 1)
        p = self.service.record_boss(p, 1, 5)
        self.assertEqual(self.service.free_points(p), 6)
        self.assertEqual(self.service.record_sector(p, 1), p)
        self.assertEqual(self.service.record_boss(p, 1, 5), p)
        self.assertEqual(self.service.record_boss(p, 1, 10), p)
        p = self.full_progress()
        self.assertEqual(self.service.free_points(p), 90)
        self.assertEqual(self.service.record_sector(p, 1, 3), p)
        self.assertEqual(self.service.record_boss(p, 12, 10), p)
        with self.assertRaises(RuleViolation):
            self.service.record_sector(p, 16)

    def test_purchases_validate_costs_and_prerequisites(self):
        p = self.new()
        self.assertFalse(self.service.quote(p, "A4").allowed)
        self.assertEqual(self.service.quote(p, "A4").reason, "tree_points")
        q = self.service.buy(p, "A1")
        self.assertEqual(p.ranks, ())
        self.assertEqual(self.service.free_points(q), 0)
        with self.assertRaises(RuleViolation):
            self.service.buy(q, "A2")
        q = self.service.record_level(q, 4)
        for sid in ("A1", "A2", "A3"):
            q = self.service.buy(q, sid)
        self.assertEqual(self.service.quote(q, "A4").reason, "insufficient_sp")
        q = self.service.record_level(q, 6)
        q = self.service.buy(q, "A4")
        self.assertEqual(self.service.tree_spent(q, "Arsenal"), 6)
        self.assertEqual(self.service.quote(q, "missing").reason, "unknown_skill")
        q = self.service.record_level(q, 10)
        q = self.service.buy(q, "A1")
        self.assertEqual(self.service.quote(q, "A1").reason, "max_rank")

    def test_draft_is_atomic_and_budget_limited(self):
        p = self.full_progress()
        first_two = {s.id: s.max_rank for s in self.catalog.skills.values()
                     if s.tree in ("Arsenal", "Drohnenkommando")}
        p = self.service.commit_draft(p, first_two)
        self.assertEqual(self.service.free_points(p), 18)
        all_ranks = {s.id: s.max_rank for s in self.catalog.skills.values()}
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, all_ranks)
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, {})
        target = dict(first_two, U1=2, U2=2, U3=2, U4=2, U5=2, U6=2)
        p = self.service.commit_draft(p, target)
        self.assertEqual(self.service.free_points(p), 0)
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, dict(target, A10=2))
        self.assertEqual(self.service.free_points(p), 0)

    def test_unreachable_and_cross_tree_points_rejected(self):
        p = self.full_progress()
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, {"A10": 1})
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, {"D1": 3, "D2": 1, "A4": 1})
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, {"A1": True})
        with self.assertRaises(RuleViolation):
            self.service.commit_draft(p, {"unknown": 0})

    def test_reset_fee_and_idempotent_receipt(self):
        p = self.service.record_level(self.new(), 6)
        for sid in ("A1", "A1", "A2", "A2", "A4"):
            p = self.service.buy(p, sid)
        self.assertEqual(self.service.validate(p), (6, 6))
        self.assertEqual([self.service.reset_fee(n) for n in (0, 6, 36, 72, 90)],
                         [0, 42, 132, 240, 294])
        with self.assertRaises(RuleViolation):
            self.service.reset(p, 41, "reset-1")
        result = self.service.reset(p, 50, "reset-1")
        self.assertEqual((result.balance_after, result.fee, result.replayed), (8, 42, False))
        self.assertEqual(self.service.free_points(result.profile), 6)
        self.assertEqual(len(p.ranks), 3)
        bought_again = self.service.buy(result.profile, "A1")
        replay = self.service.reset(bought_again, 8, "reset-1")
        self.assertTrue(replay.replayed)
        self.assertEqual(replay.profile, bought_again)
        self.assertEqual(replay.balance_after, 8)
        with self.assertRaises(RuleViolation):
            self.service.reset(result.profile, 8, "reset-2")

    def test_serialization_roundtrip_and_invalid_snapshots(self):
        p = self.service.buy(self.full_progress(), "A1")
        p = self.service.reset(p, 100, "unique-reset").profile
        raw = json.loads(json.dumps(self.service.serialize(p)))
        self.assertEqual(self.service.deserialize(raw), p)
        for bad in (dict(raw, schema_version=2.0), dict(raw, ranks={"A10": 1}),
                    dict(raw, ranks={"A1": 4}), dict(raw, reset_receipts=[
                        {"request_id": "x", "spent_sp": 1, "fee_cores": 27.0}]),
                    dict(raw, progress={"level": 60, "sector_clears": [[1, 1]], "boss_wins": []})):
            with self.assertRaises(RuleViolation):
                self.service.deserialize(bad)
        self.assertEqual(self.service.deserialize(raw), p)

    def test_migration_with_verified_prices_and_replay_guard(self):
        prices = {("waffen_dmg", 1): VerifiedPrice(25, "tariff-A"),
                  ("waffen_dmg", 2): VerifiedPrice(50, "tariff-A"),
                  ("waffen_salve", 1): VerifiedPrice(87, "tariff-B")}
        evidence = legacy_progress(self.service, 3, [], [(1, 5)])
        levels = {"waffen_dmg": 2, "waffen_salve": 1}
        preview = preview_legacy_migration(self.service, "slot-1", levels, 16, evidence, prices)
        self.assertTrue(preview.ready)
        self.assertEqual((preview.refundable_cores, preview.wallet_after), (162, 178))
        self.assertEqual(self.service.free_points(preview.new_profile), 6)
        again = preview_legacy_migration(self.service, "slot-1", levels, 178, evidence, prices,
                                         existing_receipt_id=preview.migration_id)
        self.assertFalse(again.ready)
        self.assertIsNone(again.wallet_after)
        changed = dict(prices, **{})
        changed[("waffen_dmg", 1)] = VerifiedPrice(26, "other-tariff")
        other = preview_legacy_migration(self.service, "slot-1", levels, 16, evidence, changed)
        self.assertNotEqual(preview.snapshot_digest, other.snapshot_digest)

    def test_migration_refuses_unknown_or_unverified_data(self):
        evidence = legacy_progress(self.service, 1, [], [])
        for levels, prices in (({"waffen_dmg": 1}, {}), ({"missing": 1}, {}),
                               ({"waffen_dmg": 99}, {}), ({"waffen_dmg": -1}, {}),
                               ({"waffen_dmg": 1}, {("waffen_dmg", 1): VerifiedPrice(25, "")})):
            result = preview_legacy_migration(self.service, "slot", levels, 16, evidence, prices)
            self.assertFalse(result.ready)
            self.assertIsNone(result.new_profile)
        result = preview_legacy_migration(self.service, "slot", {}, 16, evidence, {}, legacy_ng_counter=99)
        self.assertTrue(result.ready)
        self.assertTrue(result.warnings)
        self.assertEqual(self.service.free_points(result.new_profile), 1)

    def test_legacy_price_reference_and_single_source(self):
        prices = current_legacy_reference()
        self.assertEqual((len(prices), sum(map(len, prices.values())), sum(map(sum, prices.values()))),
                         (30, 103, 10984))
        self.assertEqual(active_stat_source(1), "legacy")
        self.assertEqual(active_stat_source(2), "v2")
        for invalid in (0, 3, True, 2.0):
            with self.assertRaises(RuleViolation):
                active_stat_source(invalid)

    def test_malformed_evidence_and_receipts_rejected(self):
        p = self.new()
        for progress in (ProgressEvidence(61), ProgressEvidence(1, frozenset({(1, 1)})),
                         ProgressEvidence(1, boss_wins=frozenset({(1, 10)}))):
            with self.assertRaises(RuleViolation):
                self.service.validate(replace(p, progress=progress))
        with self.assertRaises(RuleViolation):
            self.service.validate(replace(p, reset_receipts=(ResetReceipt("x", 1, 27),
                                                            ResetReceipt("x", 1, 27))))


if __name__ == "__main__":
    unittest.main()
