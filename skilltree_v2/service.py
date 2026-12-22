"""Pure in-memory progression, purchases and respecs for Skilltree v2."""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Mapping

from .catalog import Catalog, Skill, integer


class RuleViolation(ValueError):
    """A purchase, evidence record or reset violates the catalog rules."""


@dataclass(frozen=True)
class ProgressEvidence:
    level: int = 1
    # (cycle, sector), where cycle 0 is the first campaign.
    sector_clears: frozenset[tuple[int, int]] = frozenset()
    boss_wins: frozenset[tuple[int, int]] = frozenset()


@dataclass(frozen=True)
class ResetReceipt:
    request_id: str
    spent_sp: int
    fee_cores: int


@dataclass(frozen=True)
class Profile:
    profile_id: str
    progress: ProgressEvidence = ProgressEvidence()
    ranks: tuple[tuple[str, int], ...] = ()
    reset_receipts: tuple[ResetReceipt, ...] = ()


@dataclass(frozen=True)
class PurchaseQuote:
    allowed: bool
    reason: str
    rank: int
    cost: int
    free_after: int


@dataclass(frozen=True)
class ResetResult:
    profile: Profile
    balance_after: int
    fee: int
    replayed: bool


def _pairs(value):
    return (isinstance(value, tuple) and len(value) == 2
            and all(type(x) is int for x in value))


def _identifier(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 200


class SkillService:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    def new_profile(self, profile_id: str) -> Profile:
        profile = Profile(profile_id)
        self.validate(profile)
        return profile

    def _cycle_complete(self, progress, cycle):
        return all((cycle, sector) in progress.sector_clears
                   for sector in self.catalog.awards.sectors)

    def validate_progress(self, progress):
        if not isinstance(progress, ProgressEvidence) or not integer(progress.level, 1) or progress.level > 60:
            raise RuleViolation("Invalid player level")
        if not isinstance(progress.sector_clears, frozenset) or not isinstance(progress.boss_wins, frozenset):
            raise RuleViolation("Invalid progress evidence")
        for pair in progress.sector_clears:
            if not _pairs(pair):
                raise RuleViolation("Invalid sector record")
            cycle, sector = pair
            if cycle not in range(3) or sector not in self.catalog.awards.sectors:
                raise RuleViolation("Invalid sector record")
        for cycle in (1, 2):
            if any(c == cycle for c, _ in progress.sector_clears) and not self._cycle_complete(progress, cycle - 1):
                raise RuleViolation("A previous campaign cycle is incomplete")
        if not progress.boss_wins <= self.catalog.awards.bosses:
            raise RuleViolation("Invalid boss record")

    def earned(self, progress):
        self.validate_progress(progress)
        a = self.catalog.awards
        levels = sum(level <= progress.level for level in a.levels)
        sectors = sum((0, sector) in progress.sector_clears for sector in a.sectors) * a.sector_sp
        bosses = len(progress.boss_wins) * a.boss_sp
        ng = sum(self._cycle_complete(progress, grade - 1) for grade in a.ng_grades) * a.ng_sp
        return min(a.max_sp, levels + sectors + bosses + ng)

    def record_level(self, profile, level):
        self.validate(profile)
        if not integer(level, 1) or level > 60:
            raise RuleViolation("Invalid player level")
        return replace(profile, progress=replace(profile.progress, level=max(profile.progress.level, level)))

    def record_sector(self, profile, sector, cycle=0):
        self.validate(profile)
        if not integer(sector, 1) or sector not in self.catalog.awards.sectors or not integer(cycle):
            raise RuleViolation("Invalid sector completion")
        if cycle >= 3:
            if not self._cycle_complete(profile.progress, 2):
                raise RuleViolation("A previous campaign cycle is incomplete")
            return profile
        if cycle and not self._cycle_complete(profile.progress, cycle - 1):
            raise RuleViolation("A previous campaign cycle is incomplete")
        records = profile.progress.sector_clears | {(cycle, sector)}
        return replace(profile, progress=replace(profile.progress, sector_clears=records))

    def record_boss(self, profile, sector, stage):
        self.validate(profile)
        if not integer(sector, 1) or sector not in self.catalog.awards.sectors or type(stage) is not int or stage not in (5, 10, 15):
            raise RuleViolation("Invalid boss encounter")
        key = (sector, stage)
        if key not in self.catalog.awards.bosses:
            return profile
        return replace(profile, progress=replace(profile.progress, boss_wins=profile.progress.boss_wins | {key}))

    def _spent(self, ranks, tree=None):
        return sum(sum(self.catalog.skills[sid].costs[:rank]) for sid, rank in ranks.items()
                   if tree is None or self.catalog.skills[sid].tree == tree)

    def _gate(self, skill: Skill, ranks):
        if self._spent(ranks, skill.tree) < skill.min_tree_sp:
            return "tree_points"
        if any(ranks.get(req.skill, 0) < req.rank for req in skill.requires_all):
            return "required_rank"
        if skill.requires_any and not any(ranks.get(req.skill, 0) >= req.rank for req in skill.requires_any):
            return "alternative_rank"
        return ""

    def _validate_allocation(self, ranks):
        if not isinstance(ranks, Mapping):
            raise RuleViolation("Invalid rank allocation")
        for sid, rank in ranks.items():
            skill = self.catalog.skills.get(sid)
            if skill is None or not integer(rank) or rank > skill.max_rank:
                raise RuleViolation("Unknown skill or invalid rank: " + str(sid))
        # Replay the requested allocation in a legal order. All gates are monotone.
        built = {}
        remaining = sum(ranks.values())
        while remaining:
            changed = False
            for sid, target in ranks.items():
                current = built.get(sid, 0)
                if current < target and not self._gate(self.catalog.skills[sid], built):
                    built[sid] = current + 1
                    remaining -= 1
                    changed = True
            if not changed:
                raise RuleViolation("Allocation has unreachable prerequisites")
        return self._spent(ranks)

    def validate(self, profile):
        if not isinstance(profile, Profile) or not _identifier(profile.profile_id):
            raise RuleViolation("Invalid profile identity")
        earned = self.earned(profile.progress)
        ranks = dict(profile.ranks)
        if len(ranks) != len(profile.ranks):
            raise RuleViolation("Duplicate skill")
        spent = self._validate_allocation(ranks)
        if spent > earned:
            raise RuleViolation("Insufficient skill points")
        ids = set()
        for receipt in profile.reset_receipts:
            if (not isinstance(receipt, ResetReceipt) or not _identifier(receipt.request_id)
                    or receipt.request_id in ids or not integer(receipt.spent_sp, 1)
                    or receipt.spent_sp > self.catalog.awards.max_sp
                    or not integer(receipt.fee_cores, 1)
                    or receipt.fee_cores != self.reset_fee(receipt.spent_sp)):
                raise RuleViolation("Invalid reset receipt")
            ids.add(receipt.request_id)
        return earned, spent

    def free_points(self, profile):
        earned, spent = self.validate(profile)
        return earned - spent

    def tree_spent(self, profile, tree):
        self.validate(profile)
        if tree not in self.catalog.trees:
            raise RuleViolation("Unknown tree")
        return self._spent(dict(profile.ranks), tree)

    def quote(self, profile, skill_id):
        earned, spent = self.validate(profile)
        ranks = dict(profile.ranks)
        skill = self.catalog.skills.get(skill_id)
        free = earned - spent
        if skill is None:
            return PurchaseQuote(False, "unknown_skill", 0, 0, free)
        rank = ranks.get(skill_id, 0)
        if rank >= skill.max_rank:
            return PurchaseQuote(False, "max_rank", rank, 0, free)
        cost = skill.costs[rank]
        reason = self._gate(skill, ranks)
        if not reason and cost > free:
            reason = "insufficient_sp"
        return PurchaseQuote(not reason, reason, rank + 1, cost, free - cost if not reason else free)

    def buy(self, profile, skill_id):
        quote = self.quote(profile, skill_id)
        if not quote.allowed:
            raise RuleViolation(quote.reason)
        ranks = dict(profile.ranks)
        ranks[skill_id] = quote.rank
        return replace(profile, ranks=tuple(sorted(ranks.items())))

    def commit_draft(self, profile, target_ranks):
        """Confirm an additive draft. Editing paid ranks requires a respec."""
        earned, _ = self.validate(profile)
        if not isinstance(target_ranks, Mapping):
            raise RuleViolation("Invalid draft")
        current = dict(profile.ranks)
        if any(type(target_ranks.get(sid, 0)) is not int or target_ranks.get(sid, 0) < rank
               for sid, rank in current.items()):
            raise RuleViolation("Paid ranks require a reset")
        if self._validate_allocation(target_ranks) > earned:
            raise RuleViolation("Insufficient skill points")
        return replace(profile, ranks=tuple(sorted((sid, r) for sid, r in target_ranks.items() if r)))

    def reset_fee(self, spent_sp):
        if not integer(spent_sp):
            raise RuleViolation("Invalid invested points")
        if not spent_sp:
            return 0
        cost = self.catalog.reset
        return cost.base_cores + cost.cores_per_invested_sp * spent_sp

    def reset(self, profile, core_balance, request_id):
        """Return a new snapshot and balance. The caller must persist both atomically."""
        _, spent = self.validate(profile)
        if not integer(core_balance) or not _identifier(request_id):
            raise RuleViolation("Invalid reset request")
        for receipt in profile.reset_receipts:
            if receipt.request_id == request_id:
                return ResetResult(profile, core_balance, 0, True)
        if not spent:
            raise RuleViolation("No invested points")
        fee = self.reset_fee(spent)
        if core_balance < fee:
            raise RuleViolation("Insufficient cores")
        receipt = ResetReceipt(request_id, spent, fee)
        updated = replace(profile, ranks=(), reset_receipts=profile.reset_receipts + (receipt,))
        return ResetResult(updated, core_balance - fee, fee, False)

    def serialize(self, profile):
        self.validate(profile)
        return {"schema_version": 2, "profile_id": profile.profile_id,
                "progress": {"level": profile.progress.level,
                             "sector_clears": [list(x) for x in sorted(profile.progress.sector_clears)],
                             "boss_wins": [list(x) for x in sorted(profile.progress.boss_wins)]},
                "ranks": dict(profile.ranks),
                "reset_receipts": [{"request_id": r.request_id, "spent_sp": r.spent_sp,
                                    "fee_cores": r.fee_cores} for r in profile.reset_receipts]}

    def deserialize(self, raw):
        if (not isinstance(raw, dict) or type(raw.get("schema_version")) is not int
                or raw["schema_version"] != 2):
            raise RuleViolation("Unsupported profile schema")
        try:
            progress = raw["progress"]
            def records(key):
                values = progress[key]
                if not isinstance(values, list) or any(
                    not isinstance(x, list) or len(x) != 2 or any(type(n) is not int for n in x)
                    for x in values):
                    raise RuleViolation("Invalid progress records")
                return frozenset(tuple(x) for x in values)
            evidence = ProgressEvidence(progress["level"], records("sector_clears"), records("boss_wins"))
            ranks = raw["ranks"]
            if not isinstance(ranks, dict):
                raise RuleViolation("Invalid ranks")
            receipts = tuple(ResetReceipt(**item) for item in raw["reset_receipts"])
            profile = Profile(raw["profile_id"], evidence, tuple(sorted(ranks.items())), receipts)
            self.validate(profile)
            return profile
        except (KeyError, TypeError, AttributeError) as exc:
            raise RuleViolation("Invalid profile data") from exc

