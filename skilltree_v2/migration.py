"""Read-only migration planning. No file writes or wallet changes."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from .catalog import integer
from .service import Profile, ProgressEvidence, RuleViolation, SkillService


@dataclass(frozen=True)
class VerifiedPrice:
    cores: int
    # A receipt, purchase-version tariff, or other verified historical evidence.
    reference: str


@dataclass(frozen=True)
class MigrationPreview:
    migration_id: str
    snapshot_digest: str
    blockers: tuple[str, ...]
    refundable_cores: int | None
    wallet_after: int | None
    new_profile: Profile | None
    warnings: tuple[str, ...]

    @property
    def ready(self):
        return not self.blockers


def current_legacy_reference():
    """Candidate prices from this checkout, never proof of past payments."""
    path = Path(__file__).with_name("legacy_price_reference.json")
    return json.loads(path.read_text(encoding="utf-8-sig"))["costs"]


def legacy_progress(service, level, completed_campaigns, completed_stages,
                    verified_cycle_sectors=()):
    """Build conservative evidence from confirmed legacy records.

    A legacy NG counter alone does not prove distinct completed cycles.
    Additional cycle records must come from an independently verified history.
    """
    if not isinstance(completed_campaigns, (list, tuple, set, frozenset)):
        raise RuleViolation("Invalid completed campaigns")
    if not isinstance(completed_stages, (list, tuple, set, frozenset)):
        raise RuleViolation("Invalid completed stages")
    sectors = set()
    for sector in completed_campaigns:
        if not integer(sector, 1) or sector not in service.catalog.awards.sectors:
            raise RuleViolation("Invalid completed campaign")
        sectors.add((0, sector))
    bosses = set()
    for pair in completed_stages:
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or not all(type(x) is int for x in pair)
                or pair[0] not in service.catalog.awards.sectors or not 1 <= pair[1] <= 15):
            raise RuleViolation("Invalid completed stage")
        key = tuple(pair)
        if key in service.catalog.awards.bosses:
            bosses.add(key)
    for pair in verified_cycle_sectors:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or not all(type(x) is int for x in pair):
            raise RuleViolation("Invalid verified cycle record")
        sectors.add(tuple(pair))
    result = ProgressEvidence(level, frozenset(sectors), frozenset(bosses))
    service.validate_progress(result)
    return result


def preview_legacy_migration(service: SkillService, profile_id: str, legacy_levels,
                             core_balance, progress: ProgressEvidence,
                             verified_prices: Mapping[tuple[str, int], VerifiedPrice],
                             *, existing_receipt_id=None, legacy_ng_counter=None):
    """Produce a plan only. Historical prices must be explicitly evidenced per rank."""
    if not isinstance(profile_id, str) or not profile_id.strip():
        raise RuleViolation("Invalid profile identity")
    service.validate_progress(progress)
    migration_id = "skilltree-v2:" + profile_id
    blockers, warnings = [], []
    if existing_receipt_id is not None:
        blockers.append("already_migrated" if existing_receipt_id == migration_id else "conflicting_receipt")
    if not integer(core_balance):
        blockers.append("invalid_core_balance")
    if legacy_ng_counter is not None:
        if not integer(legacy_ng_counter):
            blockers.append("invalid_legacy_ng")
        elif legacy_ng_counter > sum(service._cycle_complete(progress, i) for i in range(3)):
            warnings.append("Legacy NG counter exceeds verified distinct cycles; no extra SP inferred.")
    prices = current_legacy_reference()
    refund = 0
    used_prices = []
    if not isinstance(legacy_levels, dict):
        blockers.append("invalid_legacy_levels")
    else:
        for sid, rank in legacy_levels.items():
            if sid not in prices:
                blockers.append("unknown_legacy_skill:" + str(sid))
                continue
            if not integer(rank) or rank > len(prices[sid]):
                blockers.append("invalid_legacy_rank:" + str(sid))
                continue
            for index in range(1, rank + 1):
                evidence = verified_prices.get((sid, index)) if isinstance(verified_prices, Mapping) else None
                if (not isinstance(evidence, VerifiedPrice) or not integer(evidence.cores, 1)
                        or not isinstance(evidence.reference, str) or not evidence.reference.strip()):
                    blockers.append("unverified_price:" + sid + ":R" + str(index))
                else:
                    refund += evidence.cores
                    used_prices.append((sid, index, evidence.cores, evidence.reference))
    try:
        payload = json.dumps({"profile_id": profile_id, "legacy_levels": legacy_levels,
                              "cores": core_balance, "level": progress.level,
                              "sectors": sorted(progress.sector_clears),
                              "bosses": sorted(progress.boss_wins), "schema_version": 2,
                              "verified_prices": sorted(used_prices), "legacy_ng_counter": legacy_ng_counter},
                             sort_keys=True, ensure_ascii=True, allow_nan=False)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    except (TypeError, ValueError):
        blockers.append("invalid_snapshot")
        digest = ""
    if blockers:
        return MigrationPreview(migration_id, digest, tuple(blockers), None, None, None, tuple(warnings))
    profile = Profile(profile_id, progress)
    service.validate(profile)
    return MigrationPreview(migration_id, digest, (), refund, core_balance + refund, profile, tuple(warnings))


def active_stat_source(schema_version):
    """Select exactly one source; no merging and no automatic schema switch."""
    if schema_version == 1 and type(schema_version) is int:
        return "legacy"
    if schema_version == 2 and type(schema_version) is int:
        return "v2"
    raise RuleViolation("Unknown active skill schema")

