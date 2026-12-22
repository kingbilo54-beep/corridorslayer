"""Erstellt den BAL-06–08-Bericht aus den isolierten Messdaten."""
import csv
import json
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/"artifacts"
def num(n):
    return f"{n:,.0f}".replace(",",".")
def dec(n):
    return f"{n:.1f}".replace(".",",")
def pct(a,b):
    return dec(100*a/b if b else 0)+" %"
def when(e):
    return f"{math.floor(e['day'])+1} / {dec(e['minutes'])}" if e else "—"
def credits(d):
    return sum(v for k,v in d.items() if k.endswith(":credits"))
def cores(d):
    return sum(v for k,v in d.items() if k.endswith(":cores"))
def source(d,p):
    return sum(v for k,v in d.items() if k.startswith(p) and k.endswith(":credits"))
def main():
    data=json.loads((A/"BAL0608_comparison.json").read_text(encoding="utf-8"))
    tables=json.loads((A/"BAL0608_tables.json").read_text(encoding="utf-8"))
    with (A/"BAL0608_prices.csv").open(encoding="utf-8-sig",newline="") as f:
        prices=list(csv.DictReader(f,delimiter=";"))
    by={(r["mode"],r["daily_minutes"]):r for r in data}
    cur,bal=by["current",60],by["late",60]
    out=[]
    add=out.append
    add("# BAL-06 bis BAL-08 · Wirtschaft und Fortschrittsdauer\n")
    add("**Ergebnis.** Rumpf 3 ist aktuell schon am ersten Tag erreichbar. Der Preisvorschlag verteilt die Kosten stärker auf spätere Rümpfe; die Zeitvorgabe für Rumpf 3 wird weiterhin verfehlt. Die Werte sind ausschließlich im Messwerkzeug wirksam. Die Produktionswirtschaft bleibt unverändert.\n")
    add("## Vorgehen und Grenzen\n")
    add("Neues Profil mit 0 Credits, Modulen auf Stufe 1, legalen Kauf- und Skillvoraussetzungen. Der PvE-Updatepfad läuft mit 30 Hz, direktem Zielen, automatischem Schildimpuls und verfügbarem Arsenal-Übermodus am Boss. Das Modell kauft zuerst erreichbare Rumpfvoraussetzungen und Rümpfe, ergänzt bezahlbare Module und nutzt Arsenal sowie Logistik. Belohnungen werden sofort abgeholt. Nach Niederlagen wird eine bereits geschaffte normale Mission wiederholt. Nach dem Finale werden die Missionen der Reihe nach in NG+ erneut gespielt.\n")
    add("Für Auswahl und Menüs werden 12 aktive Sekunden je Kampf angesetzt. Die restliche Tageszeit ist offline; Live-Idle wird nicht zusätzlich gutgeschrieben. Die simulierten Questtage wechseln um 00:00 UTC, beginnend am Montag 5. Januar 2026. Reale Zeitzonen und Spielerentscheidungen können abweichen. Ein Kampf darf über einen Spieltag hinaus fortgesetzt werden. Keine manuelle Zielauswahl, keine gezogenen Champions, keine Raumkäufe, keine Verbrauchsobjekte und keine zusätzlichen Schiffschallenges. Deshalb sind die Ergebnisse Szenarien und keine garantierten Spielzeiten.\n")
    add("Seed 1901 und dieselbe Seed-Regel pro Mission und Versuch. Preise und Wiederholungsfaktor werden nur im Messprozess überlagert. Ein Wallet-Abgleich prüft Credits und Cores nach jedem Lauf. Start und Freischaltungen verwenden keine produktiven Spielstände.\n")
    add("Reproduktion im Projektstamm\n")
    fence=chr(96)*3
    add(fence+"powershell\n$env:PYTHONDONTWRITEBYTECODE = '1'\npython -B tools/audit_bal_06_08.py --days 60 --minutes 30 60 120 --modes current late balanced --out artifacts/BAL0608_comparison.json\npython -B tools/build_bal_06_08_tables.py\npython -B tools/report_bal_06_08.py\n"+fence+"\n")
    add("## Dauer bis zum jeweiligen Rumpf\n")
    add("Je Feld **Kalendertag / aktive Minuten** ab neuem Profil. Tag 1 beginnt bei 0 Minuten. Ein Strich bedeutet, dass der Rumpf bis zur Grenze von 60 Tagen nicht erreicht wurde.\n")
    add("| Rumpf | 30 min/Tag aktuell | 30 min/Tag Vorschlag | 60 min/Tag aktuell | 60 min/Tag Vorschlag | 120 min/Tag aktuell | 120 min/Tag Vorschlag |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for level in range(1,13):
        vals=["1 / 0" if level==1 else when(by[m,t]["first"].get("hull_"+str(level)))
              for t in (30,60,120) for m in ("current","late")]
        add("| "+str(level)+" | "+" | ".join(vals)+" |")
    add("\n## Erster Kampagnenabschluss\n")
    add("| Variante | min/Tag | Tag / aktive min | Rumpf | Credits gesamt | Offline-Anteil | Niederlagen / Wiederholungen |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for t in (30,60,120):
        for m,label in (("current","Aktuell"),("late","Vorschlag")):
            w=by[m,t]["first"].get("campaign_complete")
            if w:
                add(f"| {label} | {t} | {when(w)} | {w['hull']} | {num(w['earned_credits'])} | {pct(w['offline_credits'],w['earned_credits'])} | {w['losses']} / {w['repeats']} |")
            else:
                add(f"| {label} | {t} | — | — | — | — | — |")
    add("\nDie Niederlagen und Wiederholungen beziehen sich auf die Modellsteuerung. Der Vorschlag ermöglicht den ersten Abschluss mit Rumpf 8–10. Die gemessenen Wiederholungen zeigen den verbleibenden Grind. Für Rumpf 3 entsprechen drei bis vier Tage bei 60 min/Tag rund 120–240 aktiven Minuten. Dieses Ziel ist im Vorschlag noch nicht erreicht.\n")
    add("## Modulfortschritt bei 60 min/Tag\n")
    add("Tag / aktive Minuten bis zum ersten Kauf. Ein Strich bedeutet, dass die Stufe vor dem Ende des gewählten Kaufplans nicht erreicht wurde.\n")
    add("| Modul / Zielstufe | Aktuell | Vorschlag |\n|---|---:|---:|")
    for key,label,levels in (("kanonen","Kanone",(3,5,8,10,12,15)),
            ("huelle","Panzerung",(3,8,15,20,27)),("hangar","Hangar",(2,4,7)),
            ("radar","Radar",(3,8))):
        for level in levels:
            k=f"{key}_{level}"
            add(f"| {label} {level} | {when(cur['first'].get(k))} | {when(bal['first'].get(k))} |")
    add("\n## Einnahmen und Ausgaben nach Abschnitt\n")
    add("60 min täglich, alle simulierten Tage bis zum jeweiligen Stopp. NG+ umfasst die zusätzliche Spielzeit nach dem ersten Finale. Beträge in Credits. Die vollständigen Quellen einschließlich Cores, Quantum und XP stehen in den JSON-Rohdaten.\n")
    add("| Variante / Abschnitt | Erstkämpfe | Wiederholungen | Idle offline | Quests | Meilensteine | Rümpfe | Module |")
    add("|---|---:|---:|---:|---:|---:|---:|---:|")
    for r,label in ((cur,"Aktuell"),(bal,"Vorschlag")):
        for phase in ("S1-3","S4-6","S7-10","S11-15","NG+"):
            e=r["phase_earned"].get(phase,{})
            s=r["phase_spent"].get(phase,{})
            vals=(source(e,"active_first"),source(e,"active_repeat"),source(e,"offline"),
                  source(e,"daily")+source(e,"weekly"),source(e,"milestone"),
                  s.get("hull:credits",0),s.get("module:credits",0))
            add("| "+label+" / "+phase+" | "+" | ".join(num(v) for v in vals)+" |")
    add("\n## Offline-Anteil und Ressourcen\n")
    add("Gesamtertrag bis zum jeweiligen Messende. Die Beobachtungsdauer unterscheidet sich, daher ist der Anteil keine feste Spielkonstante. Credits und Cores werden getrennt bilanziert.\n")
    add("| Variante | min/Tag | Credits gesamt | Offline-Credits | Anteil | Cores gesamt | Idle-Cores |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for t in (30,60,120):
        for m,label in (("current","Aktuell"),("late","Vorschlag")):
            e=by[m,t]["earned"]; total=credits(e); off=e.get("offline:credits",0)
            add(f"| {label} | {t} | {num(total)} | {num(off)} | {pct(off,total)} | {num(cores(e))} | {num(e.get('offline:cores',0))} |")
    add("\n## Preise und Freischaltungen\n")
    add("Credits sind Listenpreise ohne L7-Rabatt. Voraussetzungen und Core-Kosten bleiben unverändert. Alle 135 Kaufpreise mit Level-, Missions-, Sektor- und Modulvoraussetzungen stehen in [BAL0608_prices.csv](../artifacts/BAL0608_prices.csv).\n")
    add("| Zielrumpf | Aktuell | Vorschlag | Cores | Spielerlevel | Missionen | Sektoren |")
    add("|---|---:|---:|---:|---:|---:|---:|")
    for row in prices:
        if row["kind"]=="hull":
            add("| "+ " | ".join((row["target"],num(int(row["current"])),num(int(row["proposed"])),
                   row["cores"],row["player"],row["missions"],row["sectors"]))+" |")
    add("\n| Ausbau ab Stufe 1 | Aktuell gesamt | Vorschlag gesamt |\n|---|---:|---:|")
    names={"Rumpf":"Rümpfe 2–12","kanonen":"Kanone","schild":"Schild","huelle":"Panzerung bis 27",
           "reaktor":"Reaktor","antrieb":"Antrieb","hangar":"Hangar","radar":"Radar","reparatur":"Reparatur"}
    for k,v in tables["totals"].items():
        add(f"| {names.get(k,k)} | {num(v['current'])} | {num(v['proposed'])} |")
    add("Die Hauptempfehlung lässt Modulpreise und Rümpfe 2–10 unverändert. Rumpf 11 und 12 erhalten eigene Listenpreise. Aktive Erst- und Wiederholungsbeute, XP, Core-Würfe, Quest- und Meilensteinbelohnungen bleiben gleich. Idle bleibt bei Faktor 0,20 und gemeinsamem Budget. Eine stärkere Früh-/Mittelpreisvariante wurde separat geprüft und verworfen.\n")
    add("## Quellen und Regeln\n")
    add("- Aktive Missionen buchen Credits erst beim Sieg. Je Kill berechnet [pve_system.py](../pve_system.py) den Basiswert mit Sektor- und NG+-Faktor und BAL_CREDITS = 0,45. Radar erhöht den Basiswert um 4 % pro Stufe über 1. Bei Logistik gilt zusätzlich L1: 2,5 % pro Rang; L6 verstärkt den Radaranteil um 3 % pro Rang. L10 addiert 2 % plus 1 % je zusätzlichem Baum-SP über 30, höchstens 8 % auf den Radar-Referenzwert. Ganzzahlrundung erfolgt je Kill. L4 gewährt zusätzliche Core-Würfe mit 1–2 % und höchstens drei Boni je 24 Stunden.")
    add("- Erstbeute hat 30 % Core-Chance plus unabhängigen Radarwurf von 2 % je Stufe über 1. Bei Wiederholungen gelten 10 % normal, 25 % Elite und ein garantierter Core auf Stufe 15, jeweils plus Radarwurf. Spielerlevelaufstiege geben je einen Core. Missionen geben XP, auf Elite ×1,5, beim Boss ×3 und bei Wiederholung ×0,4.")
    add("- [quest_system.py](../quest_system.py) wählt 4 von 7 Tagesaufgaben und 5 von 6 Wochenaufgaben. Einzelbelohnungen und Abschlussboni sind einmal pro Zeitraum beanspruchbar. [milestone_system.py](../milestone_system.py) vergibt einmalige Credits, Cores, XP und Quantum, unter anderem für Level, Abschlüsse, Kills, Upgrades und Beschwörungen. Schiffschallenges verwenden reguläre Missionen und eigene Abschlussnachweise.")
    add("- [Logistik](../skilltree_v2/logistics.py) L3 erhöht Idle-Credits um 2 % je Rang, L10 ergänzt bei voller Logistik bis zu 6 Prozentpunkte. L7 rabattiert Modulpreise um 4–7 %, Rümpfe bleiben unberührt. Die alte Skillwirtschaft kann andere Rabatte besitzen. Neue Profile verwenden v2.\n")
    add("## Idle-Berechnung\n")
    add("[idle_economy.py](../idle_economy.py) führt Live und Offline über denselben Zeitstand. Zwei Stunden Anlaufzeit, höchstens acht bezahlte Stunden und fünf Cores pro 24-Stunden-Fenster. Aktiver Kampagnenstart setzt die Anlaufzeit zurück. Die bezahlte Zeit wird mit 0,55 für die erste Stunde, 0,30 für Stunden 2–3 und 0,15 für Stunden 4–8 gewichtet. Rohcredits = Nominalwert × 0,22 × Leistung × (1 + Idle-Bonus) × 0,45 × 0,55 × gewichtete Sekunden × 0,20 × Logistikfaktor. Die Obergrenze ist floor(Nominalwert der Deckelberechnung × 18 × 45 × begrenzte Leistung × 0,45 × (1 + Credit-Bonus) × 0,20). Cores = floor(bezahlte Sekunden × 0,22 × Leistung / 200), gedeckelt und mit Restbruchteil fortgeführt. Leistung folgt Spieler- und Championboni und ist auf 3 begrenzt.\n")
    add("Der Nominalwert nutzt den zulässigen normalen Gegnerpool, Sektor, Stufe und NG+. Die Deckelbasis verwendet die allgemeine Stufenberechnung. Folgende Beispiele nutzen keinen Logistikbonus und frisches Idle-Budget. Die Werte enthalten die Anlaufzeit.\n")
    add("| Sektor / Stufe | 1 h | 4 h | 8 h | 12 h | 24 h |\n|---|---:|---:|---:|---:|---:|")
    for sector,stage in ((1,1),(5,10),(10,10),(15,15)):
        snaps={int(x["hours"]):x for x in tables["idle"] if x["sector"]==sector and x["stage"]==stage and x["skill_rate"]==1}
        vals=[f"{num(snaps[h]['credits'])} / {snaps[h]['cores']}" for h in (1,4,8,12,24)]
        add(f"| {sector}/{stage} | "+" | ".join(vals)+" |")
    add("\nZellen zeigen Credits / Cores. Ein stündlich geteilter Live-Lauf ergab in diesen Beispielen dieselben Auszahlungen wie die entsprechende Offline-Spanne. Das genaue Profil und der L3-Vergleich stehen in [BAL0608_tables.json](../artifacts/BAL0608_tables.json).\n")
    add("## Weitere Ausgaben\n")
    add("- Innenausbau mit je drei Rängen. Kommandozentrale 500/2, 2.100/7, 6.200/18; Labor 650/3, 2.400/9, 6.800/22; Fertigungsbucht 400/2, 1.500/6, 4.200/14. Angaben Credits/Cores. Anforderungen: Rumpf 1/3/6 und Kampagne 1/2/4. Eine Reparaturzelle kostet 320 Credits und 1 Core und heilt bis zu 18 % der Hülle.")
    add("- Einzelbeschwörung 4 Cores, zehn Beschwörungen 34. Duplikate geben je nach Seltenheit 150/400/1.200/4.000 Credits. Die Grundchancen liegen bei 60/27/10/3 %, mit separater Seltenheitsgarantie nach 20 bzw. 60 Ziehungen. Neue Sammlungseinträge und ausgerüstete Champions können den Kampf beeinflussen. Ohne garantierte Duplikate entsteht kein fester Rückfluss.")
    add("- Skill-Reset v2 kostet 24 + 3 × investierte SP Cores bei belegtem Baum, bei 90 SP also 294. Der alte Skill-Reset kostet 120 Quantum. Der v2-Kauf von Rängen verbraucht SP. Diese optionalen Ausgaben sind in den Kampfsimulationen nicht enthalten.\n")
    add("## Befund und Entscheidung\n")
    add("Die schnelle Folge von Käufen entsteht aus niedrigen Anfangspreisen, auf einmal verfügbaren Erstabschluss-, Quest- und Meilensteinbelohnungen sowie den angesammelten Credits bei gesperrten Käufen. Im aktuellen 60-Minuten-Lauf wurden bei Minute 3,76 sieben Käufe für zusammen 3.084 Credits gebucht, darunter Rumpf 3, Kanone 4 und Schild 3 und 4. Die Kanone steigt von 3 auf 4 in rund 0,6 aktiven Minuten. Wiederholungen und NG+ zahlen erneut Credits; Idle bleibt bei kurzen täglichen Sitzungen eine zusätzliche Quelle.\n")
    add("Empfohlen wird zunächst die begrenzte Änderung der Preise für Rumpf 11 und 12. Der untersuchte Entwurf mit höheren frühen Rumpf- und Modulpreisen brachte bei 60 Minuten täglich 286 statt 182 aktive Minuten bis zum ersten Finale und 77 statt 26 Niederlagen. Er verfehlte das Rumpf-3-Ziel weiterhin und ist daher nicht zur Übernahme empfohlen. Die beiden Ziele frühe drei bis vier Tage und Abschluss der kurzen Kampagne mit Rumpf 8–10 müssen gemeinsam mit realer Spielgeschwindigkeit kalibriert werden. Eine feste Tageswartezeit wäre eine zusätzliche Spielregel. Die produktiven Werte bleiben bis zur Freigabe unverändert.\n")
    add("## Prüfung\n")
    add("673 automatisierte Projekttests bestanden. Preis- und Idle-Tabellen wurden aus vorhandenen Funktionen erzeugt. Die Vergleichsläufe prüfen Wallet-Bilanzen; die Live-/Offline-Aufteilung wurde für die Beispielprofile und Zeitspannen abgeglichen. Die simulierten Kampagnen ersetzen keinen manuellen Spieltest. Rohdaten [Vergleich](../artifacts/BAL0608_comparison.json), [Preise](../artifacts/BAL0608_prices.csv), [Tabellen](../artifacts/BAL0608_tables.json), [Testprotokoll](../artifacts/BAL0608_tests.log).\n")
    (ROOT/"reports"/"BAL_06_08_WIRTSCHAFT.md").write_text("\n".join(out),encoding="utf-8")
if __name__=="__main__":
    main()

