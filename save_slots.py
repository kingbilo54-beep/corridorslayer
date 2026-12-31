"""Independent save slots, legacy migration and confirmed slot management."""
from __future__ import annotations

import math
import os
import hashlib
import threading
import tempfile
import time
import uuid
from pathlib import Path

from save_store import _atomic_write_bytes, legacy_file, read_json, user_data_dir, write_json

MODULES = "corridor_slayer_modules.json"
SKILLS = "corridor_slayer_skills.json"
SLOT_COUNT = 3


def initialize_slot(module_path, skill_path, profile_id=None):
    """Populate an empty staging directory using the regular new-game defaults."""
    from module_system import FortressModules
    from skill_tree import SkillTree
    from skilltree_v2 import live_profile

    if module_path.exists() or skill_path.exists():
        raise FileExistsError("Startprofil benötigt einen leeren Speicherplatz")
    modules = FortressModules(save_path=module_path)
    skills = SkillTree(save_path=skill_path)
    modules.skilltree_state = live_profile.new_state(profile_id or str(uuid.uuid4()))
    modules.skilltree_state_present = True
    if not modules.save() or not skills.save():
        raise OSError(modules.save_error or skills.save_error or "Speichern fehlgeschlagen")


class SlotBusyError(OSError):
    pass


_held_slots = set()
_held_slots_guard = threading.Lock()


class SlotLock:
    """An OS-held lock outside the replaceable slot directory."""
    def __init__(self, path):
        self.key = os.path.normcase(str(path.resolve()))
        self.stream = None
        self.handle = None
        self.closed = True
        with _held_slots_guard:
            if self.key in _held_slots:
                raise SlotBusyError("Speicherplatz wird bereits in einem anderen Spiel verwendet.")
            _held_slots.add(self.key)
        try:
            if os.name == "nt":
                # Named mutexes leave no open files in save directories.
                import ctypes
                from ctypes import wintypes
                kernel = ctypes.WinDLL("kernel32", use_last_error=True)
                kernel.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
                kernel.CreateMutexW.restype = wintypes.HANDLE
                kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
                kernel.WaitForSingleObject.restype = wintypes.DWORD
                kernel.ReleaseMutex.argtypes = (wintypes.HANDLE,)
                kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
                name = "Local\\CorridorSlayerSlot-" + hashlib.sha256(self.key.encode()).hexdigest()
                handle = kernel.CreateMutexW(None, False, name)
                if not handle:
                    raise OSError("Speicherplatz-Sperre konnte nicht erstellt werden.")
                result = kernel.WaitForSingleObject(handle, 0)
                if result not in (0, 0x80):
                    kernel.CloseHandle(handle)
                    raise SlotBusyError("Speicherplatz wird bereits in einem anderen Spiel verwendet.")
                self.handle, self.kernel = handle, kernel
            else:
                self._open_file(path)
            self.closed = False
        except Exception:
            with _held_slots_guard:
                _held_slots.discard(self.key)
            raise

    def _open_file(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.stream = path.open("a+b")
        try:
            self.stream.seek(0, os.SEEK_END)
            if not self.stream.tell():
                self.stream.write(b"0")
                self.stream.flush()
            self.stream.seek(0)
            import fcntl
            fcntl.flock(self.stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.stream.close()
            raise SlotBusyError("Speicherplatz wird bereits in einem anderen Spiel verwendet.") from exc

    def close(self):
        if self.closed:
            return
        try:
            if self.handle is not None:
                self.kernel.ReleaseMutex(self.handle)
                self.kernel.CloseHandle(self.handle)
            else:
                import fcntl
                fcntl.flock(self.stream.fileno(), fcntl.LOCK_UN)
                self.stream.close()
        finally:
            self.closed = True
            with _held_slots_guard:
                _held_slots.discard(self.key)

    def __del__(self):
        if not getattr(self, "closed", True):
            self.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class SaveSlots:
    def __init__(self, data_dir=None, legacy_dir=None):
        self.data_dir = Path(data_dir) if data_dir is not None else user_data_dir()
        self.legacy_dir = (Path(legacy_dir) if legacy_dir is not None else
                           self.data_dir if os.environ.get("CS_DATA_DIR") else legacy_file(MODULES).parent)
        self.root = self.data_dir / "saves"

    def directory(self, slot):
        if type(slot) is not int or not 1 <= slot <= SLOT_COUNT:
            raise ValueError("Ungültiger Speicherplatz")
        return self.root / f"slot_{slot}"

    def paths(self, slot):
        directory = self.directory(slot)
        return directory / MODULES, directory / SKILLS

    def acquire(self, slot):
        self.directory(slot)
        return SlotLock(self.root / ".locks" / f"slot_{slot}.lock")

    def migrate_legacy(self):
        """Back up the original bytes before importing. Never reimport after deletion."""
        if (self.root / "migration.json").exists():
            return False
        with self.acquire(1):
            return self._migrate_legacy_locked()

    def _migrate_legacy_locked(self):
        marker = self.root / "migration.json"
        if marker.exists():
            return False
        if self.directory(1).exists():
            write_json(marker, {"complete": True})
            return False
        sources = {}
        for name in (MODULES, SKILLS):
            for candidate in (self.data_dir / name, self.legacy_dir / name):
                if candidate.is_file():
                    sources[name] = candidate.read_bytes()
                    break
        if sources:
            backup = self.root / "legacy_backup"
            for name, raw in sources.items():
                target = backup / name
                if target.exists() and target.read_bytes() != raw:
                    raise OSError("Vorhandene Altsicherung unterscheidet sich vom Original")
                if not target.exists():
                    _atomic_write_bytes(target, raw)
            self.root.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".migration-", dir=self.root) as tmp:
                staged = Path(tmp) / "slot"
                for name, raw in sources.items():
                    _atomic_write_bytes(staged / name, raw)
                if MODULES not in sources:
                    write_json(staged / MODULES, {})
                os.replace(staged, self.directory(1))
        write_json(marker, {"complete": True})
        return bool(sources)

    def exists(self, slot):
        return self.paths(slot)[0].is_file()

    def occupied(self, slot):
        return self.directory(slot).exists()

    def metadata(self, slot):
        modules, _ = self.paths(slot)
        if not modules.is_file():
            return {"error": "Modulstand fehlt"} if self.occupied(slot) else None
        try:
            data = read_json(modules)
            if not isinstance(data, dict):
                raise ValueError("Ungültiger Spielstand")
            progress = (data.get("rpg") or {}).get("progress") or {}
            seconds = data.get("play_time_s")
            if seconds is not None:
                seconds = float(seconds)
                if not math.isfinite(seconds):
                    seconds = None
            saved_at = float(data.get("saved_at", 0))
            if not math.isfinite(saved_at):
                saved_at = 0
            return {"level": max(1, int(progress.get("level", 1))),
                    "campaign": max(1, int(data.get("highest_campaign", 1))),
                    "stage": max(1, int(data.get("highest_stage", 1))),
                    "play_time_s": seconds, "play_time_known": bool(data.get("play_time_known", seconds is not None)),
                    "saved_at": saved_at, "error": None}
        except (OSError, ValueError, TypeError, AttributeError, OverflowError) as exc:
            return {"error": str(exc)}

    def remember(self, slot):
        self.directory(slot)
        write_json(self.root / "active.json", {"slot": slot})

    def last_active(self):
        try:
            slot = (read_json(self.root / "active.json", default={}) or {}).get("slot")
            if type(slot) is int and 1 <= slot <= SLOT_COUNT and self.exists(slot):
                return slot
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        candidates = []
        for slot in range(1, SLOT_COUNT + 1):
            meta = self.metadata(slot)
            if meta and not meta.get("error"):
                candidates.append((meta["saved_at"], slot))
        return max(candidates)[1] if candidates else None

    def _archive(self, slot):
        source = self.directory(slot)
        if not source.exists():
            return None
        archive = self.root / "archive" / f"slot_{slot}_{time.time_ns()}_{uuid.uuid4().hex}"
        archive.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, archive)
        return archive

    def create(self, slot, initialize, *, confirmed=False):
        """Initialize off to the side. Archive an occupied slot only after confirmation."""
        with self.acquire(slot):
            return self._create_locked(slot, initialize, confirmed=confirmed)

    def _create_locked(self, slot, initialize, *, confirmed=False):
        destination = self.directory(slot)
        if destination.exists() and not confirmed:
            raise ValueError("Überschreiben muss bestätigt werden")
        self.root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".new-", dir=self.root) as tmp:
            staged = Path(tmp) / "slot"
            staged.mkdir()
            initialize(staged / MODULES, staged / SKILLS)
            if not (staged / MODULES).is_file() or not (staged / SKILLS).is_file():
                raise OSError("Neuer Spielstand wurde nicht vollständig erstellt")
            archive = self._archive(slot) if destination.exists() else None
            try:
                os.replace(staged, destination)
            except OSError:
                if archive is not None:
                    os.replace(archive, destination)
                raise

    def delete(self, slot, *, confirmed=False):
        if not confirmed:
            raise ValueError("Löschen muss bestätigt werden")
        with self.acquire(slot):
            return self._archive(slot)
