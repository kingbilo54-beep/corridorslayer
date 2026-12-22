"""Read-only Skilltree-v2 migration preview for an explicitly selected copy."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from skilltree_v2.migration_preview import format_report, preview_profile


def main(argv=None):
    parser = argparse.ArgumentParser(description="Schreibfreie Migrationsvorschau einer Profilkopie")
    parser.add_argument("--profile-dir", required=True, type=Path, help="Verzeichnis der Profilkopie")
    parser.add_argument("--evidence", type=Path, help="Externe, dem Snapshot zugeordnete Belegdatei")
    parser.add_argument("--json", action="store_true", help="JSON statt lesbarer Ausgabe")
    args = parser.parse_args(argv)
    report = preview_profile(args.profile_dir, args.evidence)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) if args.json else format_report(report))
    return 0 if report["status"] in ("migrierbar", "bereits migriert") else 2


if __name__ == "__main__":
    raise SystemExit(main())
