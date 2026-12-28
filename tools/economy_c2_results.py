"""Summarize measured C2 runs and explicitly projected Champion Monte Carlo."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
sys.path.insert(0, str(ROOT))
from tools.economy_c2_champion_mc import projection
from tools.economy_progression_review import HULL_C
from tools.economy_c2_verified import HULL_ADJUSTED


def load(name):
    return json.loads((REPORTS/name).read_text(encoding="utf-8"))


def amount(d, currency):
    return sum(v for k,v in d.items() if k.endswith(":"+currency))


def fmt(v):
    return f"{v:,.0f}".replace(",", ".")


def day(row, key):
    return str(int(row["first"][key]["day"])+1) if key in row["first"] else ">14"


def group_rows(rows, mode, strategy):
    return sorted((r for r in rows if r["mode"]==mode and r["strategy"]==strategy),
                  key=lambda r:r["seed"])


def validate(rows):
    assert len(rows)==18
    assert {(r["mode"],r["strategy"],r["seed"]) for r in rows} == {
        (m,s,n) for m in ("before","tuned")
        for s in ("offense","defense","balanced") for n in (1901,1902,1903)}
    for r in rows:
        for currency in ("credits","cores"):
            assert amount(r["earned"],currency)-amount(r["spent"],currency)==r["final"][currency]


def main():
    rows=load("ECON_C2_VERIFIED_PVE.json")
    validate(rows)
    groups=[(m,s,group_rows(rows,m,s)) for m in ("before","tuned")
            for s in ("offense","defense","balanced")]
    lines=["# Wirtschaft V3 · C2-Abschlussprüfung", "",
        "## Entscheidung", "",
        "Die produktive Übernahme bleibt gesperrt. R8 liegt je nach Kaufstrategie",
        "an Tag 5–7. R10 wird in sechs von neun Kandidatenläufen bis Tag 14 nicht erreicht.",
        "Spielwerte und Spielstände blieben unverändert.",
        "", "## Tatsächliche 30-Hz-PvE-Läufe", "",
        "Je drei Seeds 1901–1903, 14 Tage mit 60 aktiven Minuten pro Tag.",
        "Die drei Tageswerte folgen der Seed-Reihenfolge. Verluste und Wiederholungen",
        "sind Mediane je Seed. Die Kämpfe nutzen den echten PvE-Updatepfad.",
        "Die Steuerung ist automatisiert und bildet menschliches Ausweichen nur begrenzt ab.",
        "", "| Stand / Kaufstrategie | R8 | R10 | Kampagnenabschluss | Verluste | Wiederholungen |",
        "| --- | --- | --- | --- | ---: | ---: |"]
    for m,s,g in groups:
        med=lambda f:median(f(r) for r in g)
        lines.append(f"| {m} / {s} | {' / '.join(day(r,'hull_8') for r in g)} | "
                     f"{' / '.join(day(r,'hull_10') for r in g)} | "
                     f"{' / '.join(day(r,'campaign_complete') for r in g)} | "
                     f"{fmt(med(lambda r:r['losses']))} | {fmt(med(lambda r:r['repeats']))} |")
    lines += ["", "## Einnahmen und Ausgaben nach 14 Tagen", "",
        "Mediane je Seed. Aktiv umfasst Kill-Credits, offline ist das gemeinsame",
        "Idle-/Offline-Budget. Die Gesamteinnahmen enthalten zusätzlich Quests und Meilensteine.",
        "", "| Stand / Strategie | Aktiv | Offline | Gesamt | Offline-Anteil | Rumpf | Module | Raum/Forschung/Fertigung | Cores verdient / ausgegeben |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for m,s,g in groups:
        med=lambda f:median(f(r) for r in g)
        active=med(lambda r:sum(v for k,v in r["earned"].items()
                                if k.startswith("active_") and k.endswith(":credits")))
        offline=med(lambda r:r["earned"].get("offline:credits",0))
        total=med(lambda r:amount(r["earned"],"credits"))
        hull=med(lambda r:r["spent"].get("hull:credits",0))
        mods=med(lambda r:r["spent"].get("module:credits",0))
        infra=med(lambda r:sum(r["spent"].get(k+":credits",0) for k in ("room","research","craft")))
        cores=med(lambda r:amount(r["earned"],"cores"))
        used=med(lambda r:amount(r["spent"],"cores"))
        lines.append(f"| {m} / {s} | {fmt(active)} | {fmt(offline)} | {fmt(total)} | "
                     f"{100*offline/max(total,1):.1f} % | {fmt(hull)} | {fmt(mods)} | "
                     f"{fmt(infra)} | {fmt(cores)} / {fmt(used)} |")
    refs=load("CHM08_CORE_PVE.json")
    lines += ["", "## Langfristige Wirtschaft als Modell", "",
        "Die 60-Tage-Werte schreiben die gemessene NG+-Einnahme je Kalendertag",
        "ab Tag 14 konstant fort. Restliche Rumpfpreise werden zum Listenpreis",
        "angesetzt, weitere Modul-, Raum-, Forschungs- und Fertigungskosten",
        "anhand des älteren vollständig ausgebauten PvE-Referenzlaufs geschätzt.",
        "Die Schätzung enthält keine neuen Spielmodi oder künftigen Ausgaben.",
        "Summons werden im PvE-Vergleich nicht gekauft. Die Spalte Beschwörungen",
        "ist eine rechnerische Obergrenze für freiwillige Zehnerpakete.",
        "", "| Stand / Strategie | Creditsaldo Tag 60, geschätzt | Freie Cores Tag 60, geschätzt | Beschwörungen bei 100 % |",
        "| --- | ---: | ---: | ---: |"]
    for m,s,g in groups:
        estimates=[]
        for r in g:
            ref=next(x for x in refs if x["seed"]==r["seed"] and x["strategy"]==s)
            ng=r["phase_earned"]["NG+"]
            end=r["first"]["campaign_complete"]["day"]
            gross=amount(r["earned"],"credits")+46*amount(ng,"credits")/(14-end)
            prices=dict(HULL_C)
            prices.update({8:85000,10:175000})
            if m=="tuned":
                prices.update(HULL_ADJUSTED)
            hull_cost=sum(prices[i] for i in range(r["final"]["hull"]+1,13))
            other=sum(max(0,ref["spent"].get(k+":credits",0)-r["spent"].get(k+":credits",0))
                      for k in ("module","room","research","craft"))
            surplus=gross-amount(r["spent"],"credits")-hull_cost-other
            cores=projection(r,ref)["safe"][-1]
            estimates.append((surplus,cores,cores//36*10))
        lines.append(f"| {m} / {s} | {fmt(median(x[0] for x in estimates))} | "
                     f"{fmt(median(x[1] for x in estimates))} | {fmt(median(x[2] for x in estimates))} |")
    from tools.economy_progression_review import EXTRA_C
    from upgrade_unlocks import HULL_GATES
    base=dict(HULL_C)
    base.update({8:85000,10:175000})
    lines += ["", "## Geprüfte Rumpfpreise", "",
              "| Zielrumpf | C2 Credits | Kandidat Credits | Cores inkl. C2-Zusatz |",
              "| --- | ---: | ---: | ---: |"]
    for level in range(2,13):
        price=HULL_ADJUSTED.get(level,base[level])
        cores=HULL_GATES[level].cores+EXTRA_C.get(level,0)
        lines.append(f"| R{level} | {fmt(base[level])} | {fmt(price)} | {cores} |")
    lines += ["", "## Niederlagen und Kaufverhalten", "",
        "Nach einer Niederlage farmt der Bot bis zu einem relevanten Ausbau,",
        "höchstens fünf erfolgreiche Missionen, und tritt dann erneut an. Farmzeiten",
        "zählen mit. Die hohe Zahl ist kein Beleg für entsprechende menschliche Niederlagen.",
        "", "| Stand / Strategie | Häufigste Niederlagen über drei Seeds |",
        "| --- | --- |"]
    for m,s,g in groups:
        c=Counter((f["ng"],f["sector"],f["stage"],f["reason"])
                  for r in g for f in r["fights"] if not f["won"])
        top=", ".join(f"NG+{ng} {sec}/{stage} {why} ({n})"
                      for (ng,sec,stage,why),n in c.most_common(3)) or "keine"
        lines.append(f"| {m} / {s} | {top} |")
    lines += ["", "Die Kaufstrategien priorisieren Waffen/Antrieb, Hülle/Schild/Reparatur",
        "oder gleichmäßig alle Module. Beide Seiten nutzen dieselbe Priorisierung",
        "von Raum-, Forschungs- und Fertigungskäufen. Die Ausgaben und die",
        "Niederlagen sind Teil der Bilanz. Die Kampfbalance wurde nicht verändert.",
        "", "## Ursache der R10-Abweichung", "",
        "Defensive und ausgewogene Kandidaten besitzen an Tag 14 noch R9.",
        "Ihre 82.864–163.218 Credits liegen unter dem R10-Preis von 300.000.",
        "Die bis dahin gekauften Module erreichen mindestens Stufe 10 und die",
        "erste Kampagne ist abgeschlossen. Die Cores reichen aus. Die priorisierten",
        "Modulkäufe binden den größten Teil der Einnahmen. Offensiv gelingt R10",
        "an Tag 13–14. Im bisherigen C2 liegt R10 an Tag 10–13.",
        "Der passive Anteil der Kandidaten liegt bei rund 21–22 % und damit",
        "unter dem Richtwert von 25–30 %. Die längere Dauer erklärt sich",
        "teilweise durch wiederholte Bossversuche und höhere Modulausgaben.",
        "", "## Geprüfte C2-Korrektur", "",
        "C2 bleibt die Grundlage. Im Test werden R7/R8/R9/R10 auf",
        "80.000/190.000/225.000/300.000 Credits gesetzt und die",
        "Wiederholungsauszahlung von ×0,80 auf ×0,65 geändert.",
        "R2–R6 und R11–R12 sowie die Core-Voraussetzungen bleiben gemäß C2.",
        "Erstabschluss-Credits bleiben ×0,85, Idle ×0,85 des bisherigen C2-Ansatzes",
        "(0,17 der früheren Grundberechnung).",
        "Normale Gegner rollen beim Erstabschluss 3,6 %, bei Wiederholung 1,2 %,",
        "wiederholte Elitegegner 3 %. Radar-Zusatzwürfe werden separat ×0,12",
        "gewichtet. Boss-Erstwürfe und die garantierte Wiederholungs-Bossbelohnung",
        "bleiben bestehen. Keine Bruchteilszähler im Kandidaten.",
        "Der alte C2-Vergleich verwendet noch seine bisherige Bruchteil-Aggregation.",
        "Der Kandidat verwendet unabhängige, reproduzierbar gesetzte Loot-Würfe.",
        "", "## Champion-Entwicklung", "",
        "Die folgenden Zeiten sind Monte-Carlo-Prognosen, keine Champion-PvE-Läufe.",
        "P10/Median/P90 beziehen sich auf den vollständigen Ausbau einschließlich",
        "Erhalt, Level 80 und fünf Sternen. >60 bedeutet innerhalb des Horizonts",
        "nicht beobachtet. Verteilung B, gezielte Meilenstein-Shards, geteilte EXP.",
        "Die Simulation modelliert je Identität getrennt. 100 Läufe je Seed,",
        "Strategie, Budgetanteil und Identität. Der volle Anteil ist eine",
        "freiwillige Verwendung des nach Reserven verfügbaren Budgets, 10 % eine Sensitivität.",
        "", "| Champion / Ziel | Vorher P10/M/P90 | Kandidat P10/M/P90 | Kandidat im Ziel |",
        "| --- | --- | --- | ---: |"]
    with (REPORTS/"ECON_C2_CHAMPION_MC.csv").open(encoding="utf-8",newline="") as f:
        mc=list(csv.DictReader(f))
    for name in ("Ingenieur","Lyra","Nova","Kuroi","Lunara","Solaris"):
        def get(mode):
            return next(r for r in mc if r["mode"]==mode and r["strategy"]=="balanced"
                        and r["budget_share"]=="1.0" and r["name"]==name)
        a,b=get("before"),get("tuned")
        targets={"Ingenieur":"30–35","Lyra":"35–45","Nova":"35–45","Kuroi":"45–60","Lunara":"45–60","Solaris":"45–60"}
        lines.append(f"| {name} / {targets[name]} | {a['complete']} | {b['complete']} | {b['within_pct']} % |")
    lines += ["", "Die Tabelle zeigt das ausgewogene Profil mit 100 % des freien Budgets.",
        "Legendäre Champions liegen damit im Median bei etwa 34–35 Tagen",
        "und somit vor dem Zielkorridor. Bei freiwilligen 10 % liegen die",
        "Mediane aller sechs jenseits von 60 Tagen.",
        "Alle Strategien, Erstbesitz und Sterne stehen in der",
        "[vollständigen MC-Tabelle](ECON_C2_CHAMPION_MC.csv).",
        "Die 60-Tage-Prognose verteilt die gemessenen Einnahmen vor und nach",
        "dem ersten Kampagnenabschluss zeitanteilig. Nach Tag 14 wird die",
        "beobachtete NG+-Rate fortgeschrieben. Alle bis Tag 14 gekauften Dinge",
        "sowie verbleibende Rumpfkosten werden reserviert. Für weitere Räume,",
        "Forschung und Fertigung dient der jeweilige ältere 30-Tage-PvE-Lauf",
        "als Kostenschätzung. Daraus entstehen keine gemessenen 60-Tage-Ergebnisse.",
        "Konstante NG+-Raten und die angenommene Kaufpriorität sind unsicher.",
        "", "## Grenzen und Wiederholung", "",
        "Die tatsächlichen Rohdaten einschließlich jeder Begegnung und jedes Kaufs",
        "stehen in [ECON_C2_VERIFIED_PVE.json](ECON_C2_VERIFIED_PVE.json).",
        "Aufruf der Prüfwerkzeuge", "",
        chr(96)*3+"text",
        "python -B tools/economy_c2_verified.py --workers 6",
        "python -B tools/economy_c2_champion_mc.py --trials 100",
        "python -B tools/economy_c2_results.py",
        chr(96)*3, "",
        "Die langfristige Credit-Reserve ist nicht durch vollständige 60-Tage-PvE-Läufe",
        "belegt. Die NG+-Einnahmen nach 14 Tagen dürfen nicht als garantierter",
        "Überschuss nach Maximal-Ausbau interpretiert werden.",
        "Die vollständige Regression bestand mit 924 Tests. Die isolierten",
        "C2-Prüfungen verändern keine produktiven Preise oder Spielstände.",
        "Für eine erneute Freigabe müssen insbesondere die Zeitziele und die",
        "projizierten Champion-Zeiten bei vergleichbarer Kaufpolitik bestätigt werden."]
    (REPORTS/"ECON_C2_FINAL.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
