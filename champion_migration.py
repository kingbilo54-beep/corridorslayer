"""Non-converting champion save migration with complete, immutable slot backups."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import tempfile


def backup_slot(slot_directory, backup_root):
    """Snapshot every file before a legacy champion block can be rewritten."""
    source, root = Path(slot_directory), Path(backup_root)
    files = sorted(p for p in source.rglob("*") if p.is_file())
    if not files:
        raise OSError("Champion-Sicherung: leerer Speicherplatz.")
    digest = hashlib.sha256()
    manifest = {}
    for path in files:
        if path.is_symlink() or not path.resolve().is_relative_to(source.resolve()):
            raise OSError("Champion-Sicherung: unsicherer Dateipfad.")
        name = path.relative_to(source).as_posix()
        data = path.read_bytes()
        manifest[name] = hashlib.sha256(data).hexdigest()
        digest.update(name.encode("utf-8") + b"\0" + bytes.fromhex(manifest[name]))
    dest = root / source.name / digest.hexdigest()
    if dest.exists():
        saved = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
        if saved != manifest or any(hashlib.sha256((dest / "slot" / n).read_bytes()).hexdigest() != h
                                    for n, h in manifest.items()):
            raise OSError("Champion-Sicherung stimmt nicht mit dem Original überein.")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".champion-", dir=dest.parent) as tmp:
        staged = Path(tmp) / "snapshot"
        for name in manifest:
            out = staged / "slot" / name
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, out)
            if hashlib.sha256(out.read_bytes()).hexdigest() != manifest[name]:
                raise OSError("Champion-Sicherung konnte nicht verifiziert werden.")
        (staged / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        os.replace(staged, dest)
    return dest


def needs_backup(raw_modules):
    if not isinstance(raw_modules, dict):
        return False
    rpg = raw_modules.get("rpg")
    summon = rpg.get("summon") if isinstance(rpg, dict) else None
    return isinstance(summon, dict) and summon.get("champion_schema") != 3


def validate_champion_block(raw_modules):
    """Preflight before loading a profile; never rewrite or silently drop a block."""
    rpg = raw_modules.get("rpg") if isinstance(raw_modules, dict) else None
    block = rpg.get("summon") if isinstance(rpg, dict) else None
    if block is None:
        return
    from summon_system import SummonSystem
    SummonSystem().restore(block)
