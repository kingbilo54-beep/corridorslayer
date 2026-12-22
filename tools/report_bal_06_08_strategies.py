"""Summarize measured BAL-06–08 investment runs and actual shipyard prices."""
import csv
from collections import Counter
import json
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import module_system as ms
import upgrade_unlocks as gates

NAMES = {"offense":"Offensiv", "drones":"Drohnen", "defense":"Defensiv",
         "balanced":"Ausgewogen", "hull":"Rumpf"}
MODULES = ("kanonen", "antrieb", "schild", "huelle", "reaktor", "hangar", "radar", "reparatur")


def prices():
    m = ms.FortressModules(persistence_enabled=False)
    rows = []
    for level in range(1, ms.SHIP_MAX_LEVEL):
        g = gates.HULL_GATES[level+1]
        rows.append(("Rumpf",level+1,m.legacy_ship_upgrade_cost(level),m.ship_upgrade_cost(level),
                     g.player,g.stages,g.sectors,g.cores,"; ".join(f"{k}:{v}" for k,v in g.modules)))
    for key in MODULES:
        for level in range(1,m.get(key).max_level):
            g = gates.MODULE_GATES[min(level+1,15)]
            rows.append((key,level+1,ms.legacy_module_upgrade_cost(key,level),ms.module_upgrade_cost(key,level),
                         g.player,g.stages,g.sectors,0,""))
    with (ROOT/"artifacts/BAL0608_implemented_prices.csv").open("w",encoding="utf-8-sig",newline="") as f:
        out=csv.writer(f,delimiter=";")
        out.writerow(("System","Zielstufe","Alt","Neu","Spielerlevel","Missionen","Sektoren","Cores","Module"))
        out.writerows(rows)


def num(x):
    return f"{x:,.1f}".replace(",","X").replace(".",",").replace("X",".")


def rng(values):
    a,b=min(values),max(values)
    return str(a) if a==b else f"{a}–{b}"


def main():
    read = lambda name: json.loads((ROOT/"artifacts"/name).read_text(encoding="utf-8"))
    original=read("BAL0608_strategies.json")
    refined=read("BAL0608_refined.json")
    data=[r for r in original if r["mode"]=="current"] + refined
    hull8=read("BAL0608_refined_hull8_30hz.json")[0]
    hull8_group=read("BAL0608_refined_hull8.json")
    longterm=read("BAL0608_refined_longterm.json")
    prices()
    lines=["# BAL-06 bis BAL-08 · Umsetzung der Wirtschaftsprogression", "",
           "Die produktiven Listenpreise stehen in `economy_pricing.py`. Freischaltungen, Einnahmen und Idle blieben unverändert. Alle Preise und Voraussetzungen je Kauf stehen in [der Preistabelle](../artifacts/BAL0608_implemented_prices.csv).", "",
           "## Umsetzung", "",
           "Rumpfpreise 2–12 in Credits: 300, 1.200, 2.500, 5.200, 9.500, 15.500, 26.000, 42.000, 65.000, 350.000, 900.000. Die bisherigen Modulkosten werden bei den Zielstufen 2–6 mit 1,5 / 1,8 / 1,8 / 1,2 / 1,1 multipliziert. Die erste Kanonenstufe 1→2 bleibt beim bisherigen Preis. Ab Zielstufe 7 bleibt die Modulkurve unverändert. Rabatte greifen weiter in der Werft. Es wurden keine zusätzlichen Zugangsbedingungen eingeführt.", "",
           "## Vergleichsmethode", "",
           "Neue Profile, 60 aktive Minuten pro Tag, Seeds 1901–1903. Identische PvE-Steuerung, 12 Sekunden Bedienzeit je Kampf, Schildimpuls und verfügbarer Übermodus automatisch. Nach Niederlagen wird eine vorherige normale Mission wiederholt. Skills und Belohnungen werden nach denselben Regeln abgeholt. Die Vergleichsrechnung läuft mit 10 Hz; dadurch können Treffer und Kampfdauern von 30-Hz- oder manuellen Kämpfen abweichen. Keine produktiven Saves, keine zusätzlich gezogenen Champions, Räume oder Verbrauchsgegenstände.", "",
           "Die Kaufstrategien bevorzugen jeweils ihre Module bis zwei Stufen über dem Rumpf; der Rumpfpfad priorisiert die bestehenden Voraussetzungen. Die Ausgewogen-Variante nimmt zuerst die niedrigsten Modulstufen. Alle Käufe gehen durch die normalen Werftbedingungen. Rumpf ist kein allgemeiner Missionszugang. Die bestehenden spezifischen Modulvoraussetzungen für einen Rumpfkauf bleiben erhalten.", "",
           "## Kampagnenabschluss", "",
           "Werte über die drei Seeds. Zeit ist Median aktiver Minuten, Tage sind Kalendertage. Verluste und Wiederholungen sind Spannweiten.", "",
           "| Preisstand | Strategie | Abschlüsse | Rumpf | Aktive min | Tage | Niederlagen | Wiederholungen | R3 / R7 nach min | Höchstens Kanonenkäufe gleichzeitig* |",
           "|---|---|---:|---|---:|---:|---|---|---|---:|"]
    for mode in ("current","refined"):
        for strategy in NAMES:
            group=sorted((r for r in data if r["mode"]==mode and r["strategy"]==strategy),key=lambda r:r["seed"])
            finished=[r["first"]["campaign_complete"] for r in group if "campaign_complete" in r["first"]]
            if not finished:
                lines.append(f"| {mode} | {NAMES[strategy]} | 0/{len(group)} | – | – | – | – | – | – |")
                continue
            mins=statistics.median(c["minutes"] for c in finished)
            days=statistics.median(int(c["day"])+1 for c in finished)
            h=rng([c["hull"] for c in finished]); losses=rng([c["losses"] for c in finished]); reps=rng([c["repeats"] for c in finished])
            r3=statistics.median(r["first"]["hull_3"]["minutes"] for r in group if "hull_3" in r["first"])
            r7=statistics.median(r["first"]["hull_7"]["minutes"] for r in group if "hull_7" in r["first"])
            bursts=[]
            for r in group:
                times=Counter(e["minutes"] for e in r["events"] if e["kind"]=="module" and e["key"]=="kanonen" and e["minutes"]<30)
                bursts.append(max(times.values(),default=0))
            lines.append(f"| {'Alt' if mode=='current' else 'Neu'} | {NAMES[strategy]} | {len(finished)}/{len(group)} | {h} | {num(mins)} | {days} | {losses} | {reps} | {num(r3)} / {num(r7)} | {max(bursts)} |")
    lines += ["", "* In den ersten 30 Minuten, gleiche auf 0,01 Minuten gerundete Kaufzeit. Ansparen kann mehrere Käufe weiterhin ermöglichen."]
    lines += ["", "## Ausrüstung und Ressourcen je Seed", "",
              "Modulreihenfolge K/A/S/H/R/D/Radar/Rep. Einnahmen und Ausgaben sind Credits bis zum Ende des Laufs, einschließlich letzter Einkaufsphase. Cores werden separat ausgewiesen. Vollständige Ereignisse und Quellen stehen für den [Altstand](../artifacts/BAL0608_strategies.json) und den [neuen Stand](../artifacts/BAL0608_refined.json).", "",
              "| Preisstand | Strategie | Seed | Rumpf | K/A/S/H/R/D/Radar/Rep | Einnahmen | Ausgaben | Rest Credits / Cores | Offline-Anteil |",
              "|---|---|---:|---:|---|---:|---:|---|---:|"]
    for r in sorted(data,key=lambda x:(x["mode"],list(NAMES).index(x["strategy"]),x["seed"])):
        c=r["first"].get("campaign_complete")
        if not c: continue
        mods="/".join(str(c["modules"][k]) for k in MODULES)
        earned=sum(v for k,v in r["earned"].items() if k.endswith(":credits"))
        spent=sum(v for k,v in r["spent"].items() if k.endswith(":credits"))
        share=100*r["earned"].get("offline:credits",0)/max(1,earned)
        lines.append(f"| {'Alt' if r['mode']=='current' else 'Neu'} | {NAMES[r['strategy']]} | {r['seed']} | {c['hull']} | {mods} | {earned} | {spent} | {r['final']['credits']} / {r['final']['cores']} | {num(share)} % |")
    lines += ["", "## Rumpf 8 und Langzeitpreise", "",
              "Der ausgewogene Rumpf-8-Build wurde zusätzlich mit 30 Hz geprüft. "
              f"Seed 1901 gewann mit Rumpf {hull8['first']['campaign_complete']['hull']} nach "
              f"{num(hull8['first']['campaign_complete']['minutes'])} aktiven Minuten, "
              f"mit {hull8['first']['campaign_complete']['losses']} Niederlagen und "
              f"{hull8['first']['campaign_complete']['repeats']} Wiederholungen. "
              "Der Rumpf war gedeckelt, Module durften regulär weiter ausgebaut werden. "
              "Die 10-Hz-Vergleiche mit Rumpf 8 stehen in [den Messdaten](../artifacts/BAL0608_refined_hull8.json). "
              f"Erfolgreiche Läufe {sum('campaign_complete' in r['first'] for r in hull8_group)}/{len(hull8_group)}. "
              "Der 30-Hz-Lauf steht [hier](../artifacts/BAL0608_refined_hull8_30hz.json).", "",
              "| Seed | Rumpf 11 Tag / aktive min | Rumpf 12 Tag / aktive min | NG+ am Ende |", "|---|---|---|---:|"]
    for r in sorted(longterm,key=lambda x:x["seed"]):
        a,b=r["first"].get("hull_11"),r["first"].get("hull_12")
        fmt=lambda e: f"{int(e['day'])+1} / {num(e['minutes'])}" if e else "nicht erreicht"
        lines.append(f"| {r['seed']} | {fmt(a)} | {fmt(b)} | {r['final']['ng']} |")
    lines += ["", "Langzeitlauf mit priorisiertem Rumpfausbau und regulären NG+-Wiederholungen. [Rohdaten](../artifacts/BAL0608_refined_longterm.json).", "",
              "## Einordnung und Grenzen", "",
              "Rumpf 3 bleibt deutlich früher als nach drei bis vier Tagen erreichbar. Das Ziel wäre bei 60 Minuten täglich mit sehr hohen Frühpreisen zu erzwingen und würde die Ausbauwahl einschränken. Kumulierte Erstabschluss-, Quest- und Meilensteinbelohnungen ermöglichen weiterhin einzelne direkt aufeinanderfolgende Käufe. Der erste Kanonenkauf bleibt günstig; die folgenden frühen Stufen kosten mehr. Ein Vergleich ohne diese Ausnahme ist in [der Zwischenvariante](../artifacts/BAL0608_strategies.json) enthalten.", "",
              "Die Teststeuerung nutzt Schildimpuls und Übermodus automatisch, zielt direkt und wiederholt nach Niederlagen eine vorherige normale Mission. Das erzeugt teils viele Wiederholungen. Höhere Preise erhöhen in mehreren Pfaden die Zahl der Niederlagen. Die Zahlen sind modellabhängig und keine Garantie für manuelles Spiel. Es wurden keine produktiven Spielstände geändert.", "",
              "## Tests", ""]
    log=(ROOT/"artifacts/BAL0608_implementation_tests.log").read_text(encoding="utf-8")
    counts=[int(n) for n in re.findall(r"Ran (\d+) tests",log)]
    lines += [f"Vollständige Suite in vier isolierten Gruppen mit insgesamt {sum(counts)} bestandenen Tests. "
              "[Testprotokoll](../artifacts/BAL0608_implementation_tests.log). Die Preis- und Rabattprüfungen decken die Werftkaufpfade ab.", "",
              "## Reproduktion", "", "```powershell", 
              "python -B tools/simulate_bal_06_08_strategies.py --out artifacts/BAL0608_strategies.json",
              "python -B tools/simulate_bal_06_08_strategies.py --modes refined --workers 3 --out artifacts/BAL0608_refined.json",
              "python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies balanced --hull-cap 8 --days 10 --workers 3 --out artifacts/BAL0608_refined_hull8.json",
              "python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies balanced --seeds 1901 --hull-cap 8 --hz 30 --workers 1 --out artifacts/BAL0608_refined_hull8_30hz.json",
              "python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies hull --seeds 1901 1902 --workers 2 --days 60 --continue-ng --out artifacts/BAL0608_refined_longterm.json",
              "python -B tools/run_bal_06_08_tests.py",
              "python -B tools/report_bal_06_08_strategies.py", "```", ""]
    (ROOT/"reports/BAL_06_08_UMSETZUNG.md").write_text("\n".join(lines),encoding="utf-8")


if __name__ == "__main__":
    main()
