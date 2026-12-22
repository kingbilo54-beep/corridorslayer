"""Summarize the reproducible Survival arena CSVs without changing game data."""
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def load(mode):
    with (REPORTS / f"survival_v2_{mode}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(headers, rows):
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    matrix, stress, fps, skills, presets = (load(m) for m in ("matrix", "stress", "fps", "skills", "presets"))
    print("# Überleben · Messdaten\n")
    print("Automatisch aus den CSV-Dateien erzeugt. DPS sind tatsächlich verbuchte Schäden geteilt durch die gesamte Gefechtsdauer. Alle Zeiten in Sekunden. `timeout` bezeichnet ein Zeitlimit.\n")
    for name, rows in (("Matrix", matrix), ("Belastung", stress), ("FPS", fps), ("Einzelskills", skills), ("Vorlagen", presets)):
        counts = Counter(r["result"] for r in rows)
        print(f"- {name} · {len(rows)} Gefechte, {counts['win']} Siege, {counts['loss']} Niederlagen, {counts['timeout']} Zeitlimits")
    print("\n## Einzelboss mit Transformation\n")
    rows = (r for r in matrix if r["scenario"] == "phase")
    table(("Profil", "Build", "Ergebnis", "Zeit", "HP Ende", "Hauptwaffe DPS", "Drohnen DPS", "Bastion DPS", "Überleben DPS", "Heilung/s", "Rettungen"),
          ((r["profile"], r["build"], r["result"], r["seconds"], r["hp_end"], r["main_dps"], r["drone_dps"], r["bastion_dps"], r["survival_dps"], r["healing_per_s"], r["rescues"]) for r in rows))
    print("## Belastung mit kontrolliertem Zusatzschaden\n")
    table(("Profil", "Szenario", "Start-HP", "Ergebnis", "Zeit", "HP Ende", "Roh", "HP-Verlust", "Heilung", "Überschuss", "Entzug verworfen", "Impuls", "Rettungen"),
          ((r["profile"], r["scenario"], r["hp_fraction"], r["result"], r["seconds"], r["hp_end"], r["raw"], r["hp_lost"], r["actual"], r["excess"], r["leech_discarded"], r["pulse"], r["rescues"]) for r in stress))
    print("## Bildratenvergleich\n")
    table(("FPS", "Szenario", "Start-HP", "Ergebnis", "Zeit", "HP Ende", "Roh", "HP-Verlust", "Heilung", "Überleben DPS"),
          ((r["fps"], r["scenario"], r["hp_fraction"], r["result"], r["seconds"], r["hp_end"], r["raw"], r["hp_lost"], r["actual"], r["survival_dps"]) for r in fps))
    print("## Einzelne Skills mit legalen Voraussetzungen\n")
    table(("Build", "Szenario", "Ergebnis", "Zeit", "HP Ende", "Heilung", "Entzug", "Brücke", "Impuls", "Rettungen", "Kaskaden"),
          ((r["build"], r["scenario"], r["result"], r["seconds"], r["hp_end"], r["actual"], r["leech"], r["bridge"], r["pulse"], r["rescues"], r["cascades"]) for r in skills))


if __name__ == "__main__":
    import argparse
    from contextlib import redirect_stdout
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as out, redirect_stdout(out):
            main()
    else:
        main()
