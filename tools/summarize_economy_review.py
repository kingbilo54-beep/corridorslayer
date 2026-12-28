"""Summarize completed economy simulations; reject incomplete or invalid data."""
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT/"reports"


def quantile(values, q):
    a = sorted(61 if x is None else x for x in values)
    if not a:
        return "—"
    v = a[round((len(a)-1)*q)]
    return ">60" if v == 61 else str(v)


def triplet(values):
    return "/".join(quantile(values,q) for q in (.1,.5,.9))


def amount(s, section, suffix):
    return sum(v for k,v in s[section].items() if k.endswith(":"+suffix))


def read():
    rows = [json.loads(line) for line in (REPORTS/"ECON_LONG_MODEL.jsonl").read_text(
        encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != 4*3*3*3*4*3:
        raise ValueError(f"Unvollständiges Raster: {len(rows)} statt 1296")
    keys=set()
    for r in rows:
        key=tuple(r[k] for k in ("mode","strategy","seed","minutes","offline","investment"))
        if key in keys:
            raise ValueError(f"Doppeltes Szenario {key}")
        keys.add(key)
        if [s["day"] for s in r["snapshots"]] != [1,3,7,14,21,30,45,60]:
            raise ValueError(f"Fehlender Prüfpunkt {key}")
        for s in r["snapshots"]:
            for currency in ("credits","cores"):
                if amount(s,"earned",currency)-amount(s,"spent",currency) != s[currency]:
                    raise ValueError(f"Bilanzfehler {key} Tag {s['day']} {currency}")
    return rows


def main():
    rows=read()
    groups=defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in ("mode","minutes","strategy","offline","investment"))].append(r)
    with (REPORTS/"ECON_SCENARIO_SUMMARY.csv").open("w",encoding="utf-8",newline="") as f:
        fields=["mode","minutes","strategy","offline","investment","R8_P10_med_P90",
                "R10_P10_med_P90","campaign_P10_med_P90","team_P10_med_P90",
                "R_P10_med_P90","E_P10_med_P90","L_P10_med_P90","cores_day60_median",
                "credits_day60_median","summons_day60_median","losses_day60_median"]
        w=csv.writer(f);w.writerow(fields)
        for key,rs in sorted(groups.items()):
            ss=[r["snapshots"][-1] for r in rs]
            def hull(n):
                return triplet([s["first_hulls"].get("hull_"+str(n),{}).get("day") for s in ss])
            def champ(k):
                return triplet([s["champion_milestones"].get(k) for s in ss])
            w.writerow([*key,hull(8),hull(10),triplet([s["campaign_day"] for s in ss]),
                champ("team:complete"),champ("Ingenieur:complete"),champ("Lyra:complete"),
                champ("Lunara:complete"),*[median(s[k] for s in ss)
                for k in ("cores","credits","summons","losses")]])
    lines=["# Wirtschaft V3 – Modelltabellen","",
        "Alle Werte sind Langzeitmodellwerte. Zeitangaben als P10/Median/P90 in Tagen. "
        "Bei >60 ist der Abschluss innerhalb des Horizonts nicht nachgewiesen. "
        "Die einzelnen Läufe stehen in ECON_LONG_MODEL.jsonl, die 432 Dreiergruppen in "
        "ECON_SCENARIO_SUMMARY.csv.","",
        "## 60 Minuten, ausgewogener Ausbau, tägliche Abwesenheit","",
        "| Modell | Investition | R8 | R10 | Kampagne | Credits Tag 60 | Cores Tag 60 | Züge Tag 60 |",
        "| --- | --- | --- | --- | --- | ---: | ---: | ---: |"]
    for mode in ("current","A","B","C"):
        for inv in ("ship","summon","balanced"):
            ss=[r["snapshots"][-1] for r in groups[mode,60,"balanced","daily",inv]]
            h=lambda n:triplet([s["first_hulls"].get("hull_"+str(n),{}).get("day") for s in ss])
            lines.append(f"| {mode} | {inv} | {h(8)} | {h(10)} | "
                f"{triplet([s['campaign_day'] for s in ss])} | {median(s['credits'] for s in ss):.0f} | "
                f"{median(s['cores'] for s in ss):.0f} | {median(s['summons'] for s in ss):.0f} |")
    lines += ["","## Championentwicklung bei ausgewogener Investition","",
        "Jeweils vollständige Entwicklung, einschließlich Besitz, fünf Sternen und Level 80. "
        "Referenzteam Lunara, Kuroi, Nova, Lyra, Ingenieur. Einzelwerte nutzen dieselbe "
        "Shard-Verteilung; Solaris ist eine nicht eingesetzte Vergleichsidentität.","",
        "| Modell | Ingenieur | Lyra | Nova | Kuroi | Lunara | Solaris | Team |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for mode in ("current","A","B","C"):
        ss=[r["snapshots"][-1] for r in groups[mode,60,"balanced","daily","balanced"]]
        vals=[triplet([s["champion_milestones"].get(k+":complete") for s in ss])
              for k in ("Ingenieur","Lyra","Nova","Kuroi","Lunara","Solaris")]
        vals.append(triplet([s["champion_milestones"].get("team:complete") for s in ss]))
        lines.append("| "+mode+" | "+" | ".join(vals)+" |")
    lines += ["","## Entwicklung nach Prüftag","",
        "Ausgewogene Investition, 60 Minuten, tägliche Abwesenheit. Median über drei Seeds.","",
        "| Modell | Tag | Rumpf | Sektor/Stufe | Credits | Cores | Züge | Forschung | Käufe |",
        "| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |"]
    for mode in ("current","A","B","C"):
        rs=groups[mode,60,"balanced","daily","balanced"]
        for i,day in enumerate((1,3,7,14,21,30,45,60)):
            ss=[r["snapshots"][i] for r in rs]
            med=lambda k: int(median(s[k] for s in ss))
            frontier=int(median((s["sector"]-1)*15+s["stage"]-1 for s in ss))
            lines.append(f"| {mode} | {day} | {med('hull')} | {frontier//15+1}/{frontier%15+1} | "
                f"{med('credits')} | {med('cores')} | {med('summons')} | {med('research')} | {med('upgrades')} |")
    lines += ["","## Aktive und passive Credits","",
        "60 Minuten, ausgewogene Investition, tägliche Abwesenheit, kumuliert bis Tag 60. "
        "Median je Quelle über drei Seeds. Quests und Meilensteine separat.","",
        "| Modell | Kampf | Offline | Aufgaben/Meilensteine | Offlineanteil gesamt |",
        "| --- | ---: | ---: | ---: | ---: |"]
    for mode in ("current","A","B","C"):
        ss=[r["snapshots"][-1] for r in groups[mode,60,"balanced","daily","balanced"]]
        active=lambda s:sum(v for k,v in s["earned"].items() if k.startswith("active_") and k.endswith(":credits"))
        off=lambda s:s["earned"].get("offline:credits",0)
        other=lambda s:amount(s,"earned","credits")-active(s)-off(s)
        share=median(off(s)/max(1,amount(s,"earned","credits"))*100 for s in ss)
        lines.append(f"| {mode} | {median(active(s) for s in ss):.0f} | "
            f"{median(off(s) for s in ss):.0f} | {median(other(s) for s in ss):.0f} | {share:.1f} % |")
    (REPORTS/"ECON_V3_TABLES.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"{len(rows)} Szenarien und {len(groups)} Gruppen geprüft.")


if __name__ == "__main__":
    main()
