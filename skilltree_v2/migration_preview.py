"""Read-only inspection of an explicitly selected legacy profile copy.

No game, save-slot, or legacy skill loader is instantiated here.
"""
import hashlib
import json
from pathlib import Path

from . import SkillService, RuleViolation, load_catalog
from .catalog import integer
from .migration import (VerifiedPrice, current_legacy_reference, legacy_progress,
                        preview_legacy_migration)

MODULES = "corridor_slayer_modules.json"
SKILLS = "corridor_slayer_skills.json"
V2 = "skilltree_v2.json"


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Doppelter JSON-Schlüssel {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"Ungültige JSON-Zahl {value}")


def _read(path):
    raw = path.read_bytes()
    value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_object,
                       parse_constant=_invalid_constant)
    if not isinstance(value, dict):
        raise ValueError("JSON-Objekt erwartet")
    return value, hashlib.sha256(raw).hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _breakdown(service, result, stored_level=None, spent=0):
    a = service.catalog.awards
    levels = sorted(n for n in a.levels if n <= result.level)
    sectors = sorted(s for c, s in result.sector_clears if c == 0)
    bosses = sorted(result.boss_wins)
    verified_ng = sum(service._cycle_complete(result, n) for n in range(3))
    earned = service.earned(result)
    return {"level": result.level, "stored_level": stored_level, "level_awards": levels,
            "first_sectors": sectors, "bosses": [list(x) for x in bosses],
            "verified_ng_grades": list(range(1, verified_ng + 1)),
            "level_sp": len(levels), "sector_sp": len(sectors) * a.sector_sp,
            "boss_sp": len(bosses) * a.boss_sp, "ng_sp": verified_ng * a.ng_sp,
            "earned_sp": earned, "spent_sp": spent, "free_sp": earned - spent, "cap": a.max_sp}


def _progress(service, modules, evidence, issues, warnings):
    from rpg_progression import PlayerProgress
    rpg = modules.get("rpg")
    progress = rpg.get("progress") if isinstance(rpg, dict) else None
    stored_level = progress.get("level") if isinstance(progress, dict) else None
    if (not integer(stored_level, 1) or stored_level > 60
            or any(key in progress and not integer(progress[key]) for key in ("xp", "progression_version"))):
        issues.append("Spielerlevel oder XP-Daten fehlen oder sind ungültig.")
        return None, None
    restored = PlayerProgress()
    try:
        restored.restore(progress)
    except (ValueError, TypeError, OverflowError) as exc:
        issues.append(f"Spielerfortschritt kann nicht sicher restauriert werden: {exc}")
        return None, None
    level = restored.level
    campaigns = modules.get("completed_campaigns")
    stages = modules.get("completed_stages")
    ng = modules.get("ng_plus", 0)
    if "ng_plus" not in modules:
        warnings.append("NG+-Zähler fehlt. Es wird kein zusätzlicher Zyklus allein daraus angenommen.")
    if not integer(ng):
        issues.append("Ungültiger NG+-Zähler.")
        return None, None
    cycles = []
    record = evidence.get("completed_cycles")
    if record is not None:
        if (not isinstance(record, dict) or not _text(record.get("reference"))
                or not isinstance(record.get("grades"), list)
                or any(not integer(n, 1) or n > 3 for n in record["grades"])):
            issues.append("Ungültiger Beleg für abgeschlossene NG+-Zyklen.")
        else:
            grades = sorted(set(record["grades"]))
            if grades != list(range(1, len(grades) + 1)) or len(grades) > ng:
                issues.append("Zyklusbelege passen nicht zum NG+-Zähler oder sind lückenhaft.")
            else:
                cycles = [(cycle, sector) for cycle in range(len(grades))
                          for sector in service.catalog.awards.sectors]
    try:
        result = legacy_progress(service, level, campaigns, stages, cycles)
        # A recorded full sector implies its mandatory boss milestones.
        implied = {boss for boss in service.catalog.awards.bosses
                   if (0, boss[0]) in result.sector_clears}
        inferred = sorted(implied - result.boss_wins)
        if inferred:
            from dataclasses import replace
            result = replace(result, boss_wins=result.boss_wins | implied)
            service.validate_progress(result)
    except (RuleViolation, TypeError, ValueError) as exc:
        issues.append(f"Fortschritt nicht vollständig validierbar: {exc}")
        return None, ng
    verified_ng = sum(service._cycle_complete(result, n) for n in range(3))
    if verified_ng > ng:
        issues.append("Sektorabschlüsse und NG+-Zähler widersprechen sich.")
    if min(ng, 3) > verified_ng:
        issues.append("NG+-Zähler belegt keine getrennten vollständigen Zyklen. Zyklusnachweise fehlen.")
    breakdown = _breakdown(service, result, stored_level)
    breakdown["inferred_bosses"] = [list(x) for x in inferred]
    return (result, breakdown), ng


def _prices(levels, evidence, issues):
    catalog = current_legacy_reference()
    tariffs = evidence.get("tariffs", [])
    rank_prices = evidence.get("rank_prices", {})
    complete = True
    if not isinstance(tariffs, list) or not isinstance(rank_prices, dict):
        issues.append("Ungültige Preisbelege.")
        tariffs, rank_prices = [], {}
        complete = False
    references = []
    for tariff in tariffs:
        if (not isinstance(tariff, dict) or tariff.get("id") != "reference-v1"
                or not _text(tariff.get("reference"))):
            issues.append("Tarif ohne gültigen historischen Beleg oder unbekannte Tarif-ID.")
            complete = False
        else:
            references.append(tariff["reference"])
    checked_prices = {}
    for sid, ranks in rank_prices.items():
        if sid not in catalog or not isinstance(ranks, dict):
            issues.append(f"Unbekannte oder ungültige Rangbelege für {sid}.")
            complete = False
            continue
        for index, entry in ranks.items():
            if (not isinstance(index, str) or len(index) > 3 or not index.isdecimal()
                    or str(int(index)) != index or not 1 <= int(index) <= len(catalog[sid])
                    or not isinstance(entry, dict) or not _text(entry.get("reference"))
                    or not isinstance(entry.get("prices"), list) or not entry["prices"]
                    or any(not integer(p, 1) for p in entry["prices"])):
                issues.append(f"Ungültiger Preisbeleg für {sid} R{index}.")
                complete = False
            else:
                checked_prices[(sid, int(index))] = entry
    rows, verified = [], {}
    low = high = 0
    if not isinstance(levels, dict):
        issues.append("Legacy-Ränge fehlen oder sind kein Objekt.")
        return rows, verified, None
    for sid, rank in sorted(levels.items()):
        if sid not in catalog:
            rows.append({"skill": sid, "held_rank": rank, "problem": "Unbekannte Legacy-ID"})
            issues.append(f"Unbekannte Legacy-ID {sid}.")
            complete = False
            continue
        if not integer(rank) or rank > len(catalog[sid]):
            rows.append({"skill": sid, "held_rank": rank, "problem": "Ungültiger Rang"})
            issues.append(f"Ungültiger Rang für {sid}.")
            complete = False
            continue
        for index in range(1, rank + 1):
            candidates = [(catalog[sid][index - 1], ref) for ref in references]
            entry = checked_prices.get((sid, index))
            if entry is not None:
                candidates.extend((p, entry["reference"]) for p in entry["prices"])
            values = sorted({p for p, _ in candidates})
            rows.append({"skill": sid, "rank": index, "prices": values,
                         "references": sorted({ref for _, ref in candidates})})
            if not values:
                issues.append(f"Historischer Preis für {sid} R{index} nicht belegt.")
                complete = False
            else:
                low += values[0]
                high += values[-1]
                if len(values) != 1:
                    issues.append(f"Uneindeutiger Preis für {sid} R{index}: {values[0]}–{values[-1]} Cores.")
                else:
                    verified[(sid, index)] = VerifiedPrice(values[0], "; ".join(sorted({r for _, r in candidates})))
    return rows, verified, ([low, high] if complete else None)


def preview_profile(profile_dir, evidence_path=None):
    """Return a deterministic report. Only explicitly named files are read."""
    folder = Path(profile_dir)
    report = {"status": "klärungsbedürftig", "profile_id": None, "sha256": {},
              "issues": [], "warnings": [], "legacy_ranks": [], "refund_range": None,
              "wallet_before": None, "wallet_after": None, "progress": None}
    issues, warnings = report["issues"], report["warnings"]
    files = {}
    for name in (MODULES, SKILLS):
        try:
            files[name], report["sha256"][name] = _read(folder / name)
        except (OSError, ValueError, UnicodeError) as exc:
            issues.append(f"{name} fehlt oder ist unlesbar: {exc}")
    v2 = None
    if (folder / V2).exists():
        try:
            v2, report["sha256"][V2] = _read(folder / V2)
        except (OSError, ValueError, UnicodeError) as exc:
            issues.append(f"{V2} ist unlesbar: {exc}")
    evidence = {}
    if evidence_path is not None:
        try:
            evidence, _ = _read(Path(evidence_path))
        except (OSError, ValueError, UnicodeError) as exc:
            issues.append(f"Belegdatei ist unlesbar: {exc}")
    pid = evidence.get("profile_id")
    if not _text(pid) or len(pid) > 200:
        issues.append("Eindeutige Profil-ID fehlt. Die Legacy-Dateien enthalten selbst keine Profil-ID.")
    else:
        report["profile_id"] = pid
    for role, name in (("modules", MODULES), ("skills", SKILLS)):
        if (not _text(pid) or evidence.get(role + "_profile_id") != pid
                or not report["sha256"].get(name)
                or evidence.get(role + "_sha256") != report["sha256"][name]):
            issues.append(f"{role}: Profilzuordnung oder Snapshot-Prüfsumme fehlt oder stimmt nicht.")
    if not _text(pid) or evidence.get("wallet_profile_id") != pid:
        issues.append("Wallet ist dem Profil nicht eindeutig zugeordnet.")
    modules = files.get(MODULES, {})
    skills = files.get(SKILLS, {})
    wallet = modules.get("data_cores")
    if not integer(wallet):
        issues.append("Wallet data_cores fehlt oder ist ungültig.")
    else:
        report["wallet_before"] = wallet
    service = SkillService(load_catalog())
    if v2 is not None:
        receipt = v2.get("migration_receipt")
        try:
            v2_profile = service.deserialize(v2)
            valid_v2 = True
        except (RuleViolation, TypeError, ValueError):
            valid_v2 = False
        if (not issues and evidence.get("v2_sha256") == report["sha256"].get(V2)
                and valid_v2
                and type(v2.get("schema_version")) is int and v2["schema_version"] == 2
                and v2.get("profile_id") == pid and isinstance(receipt, dict)
                and receipt.get("profile_id") == pid and receipt.get("migration_id") == "skilltree-v2:" + pid
                and receipt.get("status") == "committed"):
            report["status"] = "bereits migriert"
            warnings.append("Bestätigte Quittung vorhanden. Keine erneute Erstattung vorgesehen.")
            _, spent = service.validate(v2_profile)
            report["progress"] = _breakdown(service, v2_profile.progress, spent=spent)
            old_issues = []
            report["legacy_ranks"], _, _ = _prices(skills.get("levels"), evidence, old_issues)
            warnings.extend("Archivhinweis: " + x for x in old_issues)
            return report
        issues.append("v2-Datei vorhanden, aber keine eindeutig zugeordnete bestätigte Migrationsquittung.")
    if any(key in modules or key in skills for key in ("migration_receipt", "skilltree_v2_migration")):
        issues.append("Migrationsmarker in Legacy-Datei vorhanden. Herkunft und Quittung prüfen.")
    progress, ng = _progress(service, modules, evidence, issues, warnings)
    if progress is not None:
        report["progress"] = progress[1]
    levels = skills.get("levels")
    rows, prices, bounds = _prices(levels, evidence, issues)
    report["legacy_ranks"], report["refund_range"] = rows, bounds
    if not issues and progress is not None:
        result = preview_legacy_migration(service, pid, levels, wallet, progress[0], prices,
                                          legacy_ng_counter=ng)
        if result.ready:
            report["status"] = "migrierbar"
            report["wallet_after"] = result.wallet_after
            warnings.extend(result.warnings)
        else:
            issues.extend(result.blockers)
    return report


def format_report(report):
    lines = [f"Status: {report['status']}", f"Profil: {report['profile_id'] or 'ungeklärt'}"]
    for name, digest in sorted(report["sha256"].items()):
        lines.append(f"SHA-256 {name}: {digest}")
    for row in report["legacy_ranks"]:
        if "problem" in row:
            lines.append(f"{row['skill']}: {row['held_rank']!r} ({row['problem']})")
        else:
            prices = "/".join(map(str, row["prices"])) or "unbelegt"
            lines.append(f"{row['skill']} R{row['rank']}: {prices} Cores"
                         + (f" · {', '.join(row['references'])}" if row["references"] else ""))
    bounds = report["refund_range"]
    lines.append("Erstattung: " + ("ungeklärt" if bounds is None else
                  str(bounds[0]) if bounds[0] == bounds[1] else f"{bounds[0]}–{bounds[1]}") + " Cores")
    lines.append(f"Wallet: {report['wallet_before']} → " +
                 (str(report["wallet_after"]) if report["wallet_after"] is not None else "ungeklärt"))
    p = report["progress"]
    if p:
        lines.append(f"SP: {p['earned_sp']}/{p['cap']} verdient, {p['free_sp']} frei · Level {p['level_sp']}"
                     f" + Sektoren {p['sector_sp']} + Bosse {p['boss_sp']} + NG+ {p['ng_sp']}")
        lines.append(f"Belege: Level {p['level']}, Sektoren {p['first_sectors']}, "
                     f"Bosse {p['bosses']}, NG+ {p['verified_ng_grades']}")
        if p.get("inferred_bosses"):
            lines.append(f"Aus vollständigen Sektoren abgeleitete Bosse: {p['inferred_bosses']}")
    lines.extend("Klärung: " + x for x in report["issues"])
    lines.extend("Hinweis: " + x for x in report["warnings"])
    return "\n".join(lines)
