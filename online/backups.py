"""Versioned offline snapshots. Only the local client can restore to disk."""
import base64
import hashlib
import json
import os
from pathlib import Path
import tempfile

from save_slots import MODULES, SKILLS, SaveSlots

MAX_BYTES = 8 * 1024 * 1024
FORMAT = "corridor-local-v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(slot, files):
    content = {name: base64.b64encode(data).decode("ascii") for name, data in files.items()}
    document = {"format": FORMAT, "slot": slot, "files": content}
    body = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    return digest(body).encode() + b"\n" + body


def decode(payload, slot):
    if len(payload) > MAX_BYTES:
        raise ValueError("Sicherung zu groß")
    checksum, _, body = payload.partition(b"\n")
    if checksum != digest(body).encode():
        raise ValueError("Prüfsumme ungültig")
    try:
        doc = json.loads(body)
        if (doc.keys() != {"format", "slot", "files"} or doc["format"] != FORMAT
                or type(doc["slot"]) is not int or doc["slot"] != slot or slot not in (1, 2, 3)):
            raise ValueError("Falsches Format oder falscher Slot")
        entries = doc["files"]
        if not isinstance(entries, dict) or MODULES not in entries or entries.keys() - {MODULES, SKILLS}:
            raise ValueError("Unzulässige Slotdateien")
        files = {name: base64.b64decode(value, validate=True) for name, value in entries.items()}
        for data in files.values():
            if not isinstance(json.loads(data.decode("utf-8-sig")), dict):
                raise ValueError("Ungültige Spielstanddatei")
        if encode(slot, files) != payload:
            raise ValueError("Nicht kanonische Sicherung")
        return files
    except (AttributeError, TypeError, RecursionError, OverflowError) as exc:
        raise ValueError("Ungültige Sicherung") from exc


def local_slots(data_dir):
    root = Path(data_dir).resolve()
    beta_names = {"corridor slayer beta", "corridor-slayer-beta"}
    if os.getenv("CS_BETA") == "1" or any(part.casefold() in beta_names for part in root.parts):
        raise ValueError("Beta-Profil ausgeschlossen")
    slots = SaveSlots(root, root)
    if slots.root.is_symlink() or slots.root.is_junction():
        raise ValueError("Verlinkter Speicherordner")
    return slots


def snapshot(data_dir, slot):
    slots = local_slots(data_dir)
    with slots.acquire(slot):
        directory = slots.directory(slot)
        if directory.is_symlink() or directory.is_junction():
            raise ValueError("Verlinkter Slot")
        files = {}
        for path in directory.iterdir():
            if (path.name not in (MODULES, SKILLS) or path.is_symlink()
                    or not path.is_file() or path.stat().st_size > MAX_BYTES):
                raise ValueError("Unerwartete Slotdatei")
            files[path.name] = path.read_bytes()
        payload = encode(slot, files)
        decode(payload, slot)
        return payload


def restore(data_dir, slot, payload, *, confirmed=False):
    files = decode(payload, slot)
    slots = local_slots(data_dir)
    with slots.acquire(slot):
        target = slots.directory(slot)
        if target.is_symlink() or target.is_junction():
            raise ValueError("Verlinkter Slot")
        if target.exists() and not confirmed:
            raise ValueError("Überschreiben muss bestätigt werden")
        slots.root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=slots.root, prefix=".restore-") as tmp:
            stage = Path(tmp) / "slot"
            stage.mkdir()
            for name, data in files.items():
                with (stage / name).open("xb") as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
            archive = slots._archive(slot)
            try:
                os.replace(stage, target)
            except OSError:
                if archive is not None:
                    os.replace(archive, target)
                raise
            return archive
