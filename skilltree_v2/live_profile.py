"""Production profile snapshots and conservative legacy migration planning."""
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import math
import time
import uuid
from collections import deque

from . import SkillService, RuleViolation, load_catalog
from .catalog import integer
from .migration import current_legacy_reference, legacy_progress
from .migration_preview import _progress


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode("utf-8")).hexdigest()


def service():
    return SkillService(load_catalog())


def new_state(profile_id):
    svc = service()
    return {"schema_version": 2, "profile": svc.serialize(svc.new_profile(profile_id)),
            "origin": "new", "migration_receipt": None, "active_core_awards": [], "stage_records": []}


def load_state(state):
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int or state["schema_version"] != 2:
        raise RuleViolation("Ungültiges Skilltree-Profil")
    if state.get("origin") not in ("new", "legacy"):
        raise RuleViolation("Unbekannte Profilherkunft")
    core_budget(state)
    profile = service().deserialize(state.get("profile"))
    stage_records(state, profile)
    if state["origin"] == "legacy":
        receipt = state.get("migration_receipt")
        if not isinstance(receipt, dict) or receipt.get("id") != "skilltree-v2:" + profile.profile_id:
            raise RuleViolation("Migrationsquittung fehlt oder passt nicht zum Profil")
    return profile


def core_budget(state):
    from .logistics import CoreBudget

    class PersistentCoreBudget(CoreBudget):
        def advance(self, dt):
            self.clock = max(self.clock, time.time())
            while self.awards and self.awards[0] <= self.clock - 86400:
                self.awards.popleft()

    stamps = state.get("active_core_awards", [])
    if (not isinstance(stamps, list) or len(stamps) > 3 or
            any(type(t) not in (int, float) or not math.isfinite(t) or t < 0 for t in stamps)
            or stamps != sorted(stamps)):
        raise RuleViolation("Ungültiges Core-Budget")
    budget = PersistentCoreBudget(clock=time.time(), awards=deque(stamps))
    budget.advance(0)
    return budget


def with_profile(state, profile):
    return {**state, "profile": service().serialize(profile)}


def stage_records(state, profile):
    """Keep stage clears per cycle, since legacy completed_stages has no cycle."""
    raw = state.get("stage_records")
    if raw is None:
        return {(cycle, sector, stage) for cycle, sector in profile.progress.sector_clears
                for stage in range(1, 16)}
    if (not isinstance(raw, list) or any(not isinstance(row, list) or len(row) != 3
            or any(type(n) is not int for n in row) or row[0] not in range(3)
            or row[1] not in range(1, 16) or row[2] not in range(1, 16) for row in raw)):
        raise RuleViolation("Ungültige Missionsnachweise")
    records = {tuple(row) for row in raw}
    if len(records) != len(raw):
        raise RuleViolation("Doppelte Missionsnachweise")
    for cycle, sector in profile.progress.sector_clears:
        if any((cycle, sector, stage) not in records for stage in range(1, 16)):
            raise RuleViolation("Sektorabschluss ohne vollständige Missionsnachweise")
    return records


def record_win(state, profile, level, sector, stage):
    svc = service()
    profile = svc.record_level(profile, level)
    if stage in (5, 10, 15):
        profile = svc.record_boss(profile, sector, stage)
    records = stage_records(state, profile)
    for cycle in range(3):
        if not svc._cycle_complete(profile.progress, cycle):
            records.add((cycle, sector, stage))
            if all((cycle, sector, n) in records for n in range(1, 16)):
                profile = svc.record_sector(profile, sector, cycle)
            break
    return profile, {**state, "stage_records": [list(r) for r in sorted(records)]}


@dataclass(frozen=True)
class MigrationPlan:
    ready: bool
    reason: str
    refund: int = 0
    before: int = 0
    after: int = 0
    profile: object = None
    fingerprint: str = ""


@dataclass(frozen=True)
class ReferenceConsent:
    """Explicit, single-snapshot authorization. It is not a historical receipt."""
    slot: int
    modules_digest: str
    skills_digest: str
    profile_id: str
    confirmed_at: str
    before: int
    refund: int
    free_sp: int
    tariff: str = "reference-v1"


def _plan_reference_migration(modules, skills, consent, slot):
    def blocked(reason):
        return MigrationPlan(False, reason)

    if (not isinstance(consent, ReferenceConsent) or type(slot) is not int
            or slot not in (1, 2, 3) or consent.slot != slot
            or consent.tariff != "reference-v1" or not consent.confirmed_at):
        return blocked("Keine gültige ausdrückliche Referenztarif-Zustimmung für diesen Slot.")
    if not isinstance(modules, dict) or not isinstance(skills, dict):
        return blocked("Modul- oder Skilldatei fehlt oder ist ungültig.")
    if digest(modules) != consent.modules_digest or digest(skills) != consent.skills_digest:
        return blocked("Der bestätigte Spielstand wurde verändert.")
    try:
        uuid.UUID(consent.profile_id)
    except (ValueError, TypeError, AttributeError):
        return blocked("Ungültige neue Profil-ID.")
    if ("skilltree_state" in modules or modules.get("skill_respec_pending")
            or any(key in obj for obj in (modules, skills)
                   for key in ("migration_receipt", "skilltree_v2_migration"))):
        return blocked("Migration oder Skill-Neuverteilung bereits vorhanden oder offen.")
    if (modules.get("legacy_profile_id") is not None or skills.get("profile_id") is not None
            or modules.get("legacy_skill_ledger") is not None):
        return blocked("Vorhandene Profil- oder Kaufbelege müssen regulär geprüft werden.")
    wallet, levels = modules.get("data_cores"), skills.get("levels")
    if not integer(wallet) or wallet != consent.before or not isinstance(levels, dict):
        return blocked("Wallet oder alte Skillränge passen nicht zur Zustimmung.")
    prices = current_legacy_reference()
    refund = 0
    for sid, rank in levels.items():
        if sid not in prices or not integer(rank) or rank > len(prices[sid]):
            return blocked(f"Unbekannter Skill oder ungültiger Rang: {sid}.")
        refund += sum(prices[sid][:rank])
    if refund != consent.refund:
        return blocked("Referenz-Erstattung weicht von der Zustimmung ab.")
    svc, issues, warnings = service(), [], []
    result, _ = _progress(svc, modules, {}, issues, warnings)
    # A legacy NG counter does not establish additional distinct cycles.
    # Keep only the independently recorded cycles and their SP.
    ng_warning = "NG+-Zähler belegt keine getrennten vollständigen Zyklen. Zyklusnachweise fehlen."
    if result is None or any(issue != ng_warning for issue in issues):
        return blocked(" ".join(issues) or "Fortschritt ist nicht sicher bestimmbar.")
    profile = replace(svc.new_profile(consent.profile_id), progress=result[0])
    svc.validate(profile)
    if svc.free_points(profile) != consent.free_sp:
        return blocked("Die gesicherten SP weichen von der Zustimmung ab.")
    fingerprint = digest({"modules": modules, "skills": skills, "consent": asdict(consent)})
    return MigrationPlan(True, "Einmaliger Referenztarif bestätigt.", refund, wallet,
                         wallet + refund, profile, fingerprint)


def plan_migration(modules, skills, *, reference_consent=None, slot=None):
    """Only an identity-bound, per-purchase payment journal establishes paid prices.

    The historical format has no such journal. A reference label or current
    price list alone never authorizes a credit.
    """
    if reference_consent is not None:
        return _plan_reference_migration(modules, skills, reference_consent, slot)

    def blocked(reason):
        return MigrationPlan(False, reason)

    if not isinstance(modules, dict) or not isinstance(skills, dict):
        return blocked("Modul- oder Skilldatei fehlt oder ist ungültig.")
    if "skilltree_state" in modules:
        return blocked("Dieses Profil besitzt bereits einen Skilltree-v2-Stand.")
    if modules.get("skill_respec_pending"):
        return blocked("Eine alte Skill-Neuverteilung ist noch offen.")
    wallet, levels = modules.get("data_cores"), skills.get("levels")
    if not integer(wallet) or not isinstance(levels, dict):
        return blocked("Wallet oder alte Skillränge fehlen oder sind ungültig.")
    prices = current_legacy_reference()
    for sid, rank in levels.items():
        if sid not in prices or not integer(rank) or rank > len(prices[sid]):
            return blocked(f"Unbekannter Skill oder ungültiger Rang: {sid}.")
    held = {(sid, rank) for sid, count in levels.items() for rank in range(1, count + 1)}
    ledger = modules.get("legacy_skill_ledger")
    pid = modules.get("legacy_profile_id")
    if held:
        if not isinstance(pid, str) or not pid.strip() or len(pid) > 160:
            return blocked("Die alte Skilldatei und Wallet besitzen keine belegte gemeinsame Profil-ID.")
        if skills.get("profile_id") != pid or not isinstance(ledger, dict):
            return blocked("Ein profilgebundenes Kaufjournal mit historischen Preisen fehlt.")
        if (ledger.get("schema_version") != 1 or ledger.get("profile_id") != pid
                or ledger.get("levels_sha256") != digest(levels)
                or not isinstance(ledger.get("purchases"), list)):
            return blocked("Kaufjournal, Profil-ID und Skillränge stimmen nicht überein.")
        seen, transactions, refund = set(), set(), 0
        for item in ledger["purchases"]:
            if not isinstance(item, dict):
                return blocked("Ungültiger Kaufbeleg.")
            sid, rank, paid, tx = (item.get(k) for k in ("skill_id", "rank", "paid_cores", "transaction_id"))
            if (not isinstance(sid, str) or type(rank) is not int or (sid, rank) not in held
                    or (sid, rank) in seen or not isinstance(tx, str) or not tx.strip()
                    or tx in transactions or item.get("tariff") != "reference-v1"
                    or type(paid) is not int or paid != prices[sid][rank-1]):
                return blocked("Kaufbelege sind unvollständig, doppelt oder tariflich ungeklärt.")
            seen.add((sid, rank))
            transactions.add(tx)
            refund += paid
        if seen != held:
            return blocked("Für mindestens einen gehaltenen Rang fehlt ein Kaufbeleg.")
    else:
        refund = 0
        if pid is not None and (not isinstance(pid, str) or not pid.strip()):
            return blocked("Ungültige alte Profil-ID.")
    svc, issues, warnings = service(), [], []
    result, _ = _progress(svc, modules, {}, issues, warnings)
    if issues or result is None:
        return blocked(" ".join(issues) or "Fortschritt ist nicht sicher bestimmbar.")
    progress, _ = result
    profile = replace(svc.new_profile(pid or "pending-legacy-id"), progress=progress)
    svc.validate(profile)
    relevant = {k: modules.get(k) for k in ("data_cores", "completed_stages", "completed_campaigns",
        "ng_plus", "legacy_profile_id", "legacy_skill_ledger", "skill_respec_pending")}
    relevant["progress"] = (modules.get("rpg") or {}).get("progress")
    return MigrationPlan(True, "Übernahme ist möglich.", refund, wallet, wallet + refund,
                         profile, digest({"modules": relevant, "skills": skills}))


def prepare_migration(modules, skills, plan, *, slot=None, reference_consent=None):
    """Revalidate the snapshot and build the single-save migration payload."""
    checked = plan_migration(modules, skills, slot=slot, reference_consent=reference_consent)
    if not plan.ready or not checked.ready or checked.fingerprint != plan.fingerprint:
        raise RuleViolation("Vorschau geändert. Bitte erneut prüfen.")
    profile = checked.profile
    if profile.profile_id == "pending-legacy-id":
        profile = replace(profile, profile_id=str(uuid.uuid4()))
    receipt = {"id": "skilltree-v2:" + profile.profile_id, "snapshot": checked.fingerprint,
               "refund": checked.refund, "wallet_before": checked.before,
               "wallet_after": checked.after, "legacy_levels": skills["levels"]}
    if reference_consent is not None:
        receipt["consent"] = {**asdict(reference_consent),
            "decision": "Einmalige Zustimmung zum Referenztarif für diesen Slot. "
                        "Historische Kaufpreise sind nicht belegt."}
    records = {(0, int(s), int(n)) for s, n in modules.get("completed_stages", [])}
    records.update(stage_records({}, profile))
    state = {"schema_version": 2, "origin": "legacy", "profile": service().serialize(profile),
             "migration_receipt": receipt, "stage_records": [list(r) for r in sorted(records)],
             "active_core_awards": []}
    load_state(state)
    return state, profile
