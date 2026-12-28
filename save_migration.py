"""Explicit, snapshot-checked migration of a locked save slot to current rules."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from champion_migration import backup_slot
from save_store import SAVE_SCHEMA_VERSION, write_json
from save_slots import MODULES, SKILLS
from skilltree_v2 import live_profile


@dataclass(frozen=True)
class SlotPreview:
    snapshot: str = ""
    plan: object = None
    error: str = ""

    @property
    def ready(self):
        return not self.error and self.plan is not None and self.plan.ready

    @property
    def reason(self):
        return self.error or (self.plan.reason if self.plan else "Vorschau fehlt.")


def _read_pair(directory):
    directory = Path(directory)
    paths = (directory / MODULES, directory / SKILLS)
    if any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("Modul- oder Legacy-Skilldatei fehlt oder ist unsicher.")
    raw = [p.read_bytes() for p in paths]
    digest = hashlib.sha256()
    for data in raw:
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    values = [json.loads(data.decode("utf-8-sig")) for data in raw]
    if not all(isinstance(v, dict) for v in values):
        raise ValueError("Ungültige Spielstanddatei.")
    return digest.hexdigest(), values[0], values[1]


def preview_slot(directory):
    """Read only. A missing file is never interpreted as an empty profile."""
    try:
        snapshot, modules, skills = _read_pair(directory)
        if "skilltree_state" in modules:
            return SlotPreview(snapshot, error="Nexus V2 ist bereits vorhanden.")
        module_id, skill_id = modules.get("legacy_profile_id"), skills.get("profile_id")
        if skill_id is not None and skill_id != module_id:
            return SlotPreview(snapshot, error="Legacy-Skilldatei gehört nicht zur Profil-ID der Wallet.")
        # Validate the same module loader used after confirmation, without saving.
        from module_system import FortressModules
        loaded = FortressModules(save_path=Path(directory) / MODULES)
        if loaded.load_error:
            return SlotPreview(snapshot, error="Modulstand ungültig: " + loaded.load_error)
        plan = live_profile.plan_migration(modules, skills)
        return SlotPreview(snapshot, plan)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return SlotPreview(error=str(exc))


def migrate_slot(directory, backup_root, expected_snapshot, *, slot):
    """Caller holds the slot lock and has explicitly confirmed this snapshot.

    The wallet, receipt and v2 state commit together in the module file. The
    original skill file remains untouched for recovery and historical access.
    """
    directory = Path(directory)
    preview = preview_slot(directory)
    if not preview.ready or preview.snapshot != expected_snapshot:
        raise ValueError("Vorschau geändert oder Migration gesperrt: " + preview.reason)
    backup_slot(directory, backup_root)
    snapshot, modules, skills = _read_pair(directory)
    if snapshot != expected_snapshot:
        raise ValueError("Spielstand wurde während der Sicherung geändert.")
    state, _ = live_profile.prepare_migration(modules, skills, preview.plan, slot=slot)
    updated = {**modules, "save_schema_version": SAVE_SCHEMA_VERSION,
               "skilltree_state": state, "data_cores": preview.plan.after}
    write_json(directory / MODULES, updated)
    return state
