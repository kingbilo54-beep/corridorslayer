"""Summarize the disposable Commander arena runs without touching saves."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from statistics import mean


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def avg(rows, field):
    return mean(float(row[field]) for row in rows) if rows else 0.


def outcomes(rows):
    counts = Counter(row["result"] for row in rows)
    return f'{counts["win"]}/{counts["loss"]}/{counts["timeout"]}'


def table(rows, fields):
    result = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    return result, lambda cells: result.append("| " + " | ".join(map(str, cells)) + " |")


def summary(directory):
    matrix, skills, fps, champions = (read(directory / ("commander_v2_" + name + ".csv"))
        for name in ("matrix_verified", "skills_verified", "fps_verified", "champions_verified"))
    assert tuple(map(len, (matrix, skills, fps, champions))) == (720, 20, 27, 30)
    lines = ["# Kommandant · Messwerte", "",
        "Auswertung der beigefügten CSV-Dateien. W/N/Z = Sieg/Niederlage/Zeitlimit. "
        "Mittelwerte je Lauf, keine nach Kampfzeit gewichteten Gesamtwerte. DPS sind "
        "angewandter Schaden pro Laufsekunde. Die Eingaben zählen erfolgreiche "
        "Skriptaktionen einschließlich anderer Bäume und Champions.", "",
        "## Matrix", "",
        "Je Zeile 15 Läufe aus drei Werftprofilen und fünf Begegnungen. A = Arsenal, "
        "D = Drohnenkommando, B = Bastion, U = Überleben, K = Kommandant. "
        "Alle genannten Bäume sind vollständig ausgebaut.", ""]
    t, add = table(matrix, ("Build", "Strategie", "W/N/Z", "Haupt DPS", "Drohnen DPS",
                            "Champion DPS", "Skill DPS", "Sek.", "HP %", "Eingaben/min"))
    for build in dict.fromkeys(r["build"] for r in matrix):
        for strategy in ("passive", "assisted", "active"):
            group = [r for r in matrix if r["build"] == build and r["strategy"] == strategy]
            add([build, strategy, outcomes(group),
                *(f"{avg(group, k):.2f}" for k in ("main_dps", "drone_dps", "champion_dps", "skill_dps", "seconds")),
                f'{mean(100*float(r["hp"])/float(r["hp_max"]) for r in group):.1f}',
                f'{avg(group, "inputs_per_min"):.2f}'])
    lines.extend(t)
    lines += ["", "## Einzelprüfungen", "",
        "Je Paar ein Lauf mit und ohne Rang 1 bei legalen Voraussetzungen. "
        "Die Builds können sich in ihren Voraussetzungen unterscheiden. "
        "Keine isolierte statistische Schätzung der Skillwirkung.", ""]
    t, add = table(skills, ("Skill", "Sek. vorher", "Sek. nachher", "Skill-DPS nachher", "W/N/Z vorher", "W/N/Z nachher"))
    for i in range(1, 11):
        before = next(r for r in skills if r["build"] == f"K{i}-before")
        after = next(r for r in skills if r["build"] == f"K{i}-after")
        add([f"K{i}", before["seconds"], after["seconds"], after["skill_dps"],
             outcomes([before]), outcomes([after])])
    lines.extend(t)
    lines += ["", "## Bildraten und Langzeit", "",
        "Der Langzeittest erhöht ausschließlich in der Simulation die Boss-HP. "
        "Sein Zeitlimit von 180 s wird nicht als Niederlage gewertet.", ""]
    t, add = table(fps, ("FPS", "Szenario", "Strategie", "Ergebnis", "Sek.", "Skill-DPS", "Unterbrechungen", "Ausweichen", "Eingaben/min"))
    for r in fps:
        add([r[k] for k in ("fps", "scenario", "strategy", "result", "seconds", "skill_dps",
                            "interruptions", "dodges", "inputs_per_min")])
    lines.extend(t)
    lines += ["", "## Champion-Vergleich", "",
        "Identisches mittleres Werftprofil im Phasenszenario. Ohne Champion werden "
        "keine Fähigkeiten oder kostenlosen Boni erzeugt.", ""]
    t, add = table(champions, ("Champion", "Build", "Strategie", "Ergebnis", "Sek.", "Haupt DPS", "Drohnen DPS", "Champion DPS", "Skill DPS", "Aktivierungen"))
    for r in champions:
        add([r[k] for k in ("champions", "build", "strategy", "result", "seconds", "main_dps",
                            "drone_dps", "champion_dps", "skill_dps", "champion_activations")])
    lines.extend(t)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=Path("reports"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    content = summary(args.directory)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(content)
