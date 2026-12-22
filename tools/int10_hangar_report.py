"""Summarize disposable INT-10 PvE runs without accessing game saves."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/INT10_HANGAR"


def number(value):
    return f"{value:.1f}".replace(".", ",")


def main():
    rows = []
    for name in ("pve_vergleiche.csv", "pve_synergien.csv"):
        with (OUT / name).open(encoding="utf-8", newline="") as f:
            rows.extend(csv.DictReader(f))
    groups = defaultdict(list)
    for row in rows:
        groups[(row["scenario"], row["fleet"], row["build"])].append(row)
    lines = [
        "# INT-10 · PvE-Vergleich",
        "",
        f"{len(rows)} automatisierte Kämpfe. Mittelwerte über die angegebenen Seeds. "
        "60 s Zeitlimit, 30 Hz. Schäden sind auf tatsächlich vorhandene HP begrenzt. "
        "Verzögerung ist die gesetzte Timer-Verlängerung, kein garantierter vermiedener Treffer.",
        "",
        "J Jäger · B Bomber · L Belagerung · S Schutz · D Stör · T Technik. "
        "D0/D36 bezeichnen Drohnenkommando ohne/mit 36 SP. "
        "Weitere Kürzel bezeichnen einen separaten 36-SP-Baum.",
        "",
        "| Szene | Flotte | Build | Siege | Zeit s | Hülle % | Schaden | DPS | Modulschaden / Zerstörungen | Schutz | Stör / s | Technik Ladungen / Einsätze / Heilung |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for (scene, fleet, build), group in groups.items():
        avg = lambda key: mean(float(r[key]) for r in group)
        wins = sum(r["result"] == "win" for r in group)
        module = f'{number(avg("module_damage"))} / {number(avg("modules_destroyed"))}'
        jam = f'{number(avg("jams"))} / {number(avg("delay_s"))}'
        tech = " / ".join(number(avg(k)) for k in ("charges_gained", "tech_uses", "tech_heal"))
        lines.append(f'| {scene} | {fleet} | {build} | {wins}/{len(group)} | '
                     f'{number(avg("seconds"))} | {number(avg("hp_pct"))} | '
                     f'{number(avg("damage"))} | {number(avg("dps"))} | {module} | '
                     f'{number(avg("prevented"))} | {jam} | {tech} |')
    lines += ["", "## Zusätzliche Nexus-Ereignisse", "",
              "| Szene | Flotte | Build | D10 | K8 | K10 | Bastion absorbiert | Überleben geheilt | L10 Versorgung |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for (scene, fleet, build), group in groups.items():
        if "_" not in build:
            continue
        vals = [number(mean(float(r[k]) for r in group)) for k in
                ("d10_strikes", "k8_chains", "k10_triggers", "bastion_absorbed", "survival_heal", "supply")]
        lines.append(f'| {scene} | {fleet} | {build} | ' + " | ".join(vals) + " |")
    for name, title in (("modul_fokus.csv", "Gezielte Modulprüfung"),
                        ("lange_kaempfe.csv", "Lange Finalkämpfe")):
        path = OUT / name
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as f:
            extra = list(csv.DictReader(f))
        grouped = defaultdict(list)
        for row in extra:
            grouped[(row["fleet"], row["build"])].append(row)
        lines += ["", "## " + title, "",
                  "| Flotte | Build | Siege / Niederlagen / Limit | Zeit s | Hülle % | Schaden | "
                  "Module zerstört | Erstes / alle Module s | Schutz | Stör / s | Technik-Heilung |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for (fleet, build), group in grouped.items():
            avg = lambda key: mean(float(r[key]) for r in group)
            results = " / ".join(str(sum(r["result"] == v for r in group))
                                 for v in ("win", "loss", "timeout"))
            times = " / ".join(number(mean(values)) if values else "—"
                               for values in ([float(r[k]) for r in group if r.get(k)]
                                              for k in ("first_module_s", "all_modules_s")))
            lines.append(f'| {fleet} | {build} | {results} | {number(avg("seconds"))} | '
                         f'{number(avg("hp_pct"))} | {number(avg("damage"))} | '
                         f'{number(avg("modules_destroyed"))} | {times} | '
                         f'{number(avg("prevented"))} | {number(avg("delay_s"))} | '
                         f'{number(avg("tech_heal"))} |')
    (OUT / "vergleich_auswertung.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(groups)} Vergleichsgruppen aus {len(rows)} Läufen")


if __name__ == "__main__":
    main()
