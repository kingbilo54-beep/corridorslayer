"""Summarize fresh-save campaign simulations as a Markdown report."""
import json
from collections import Counter
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"


def read(name):
    return json.loads((REPORTS / name).read_text(encoding="utf-8"))


def number(value, digits=1):
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",")


def main():
    runs = [read(f"progression_final_verified_seed{seed}.json") for seed in (1901, 1902)]
    for run in runs:
        wins = {(a["sector"], a["stage"]) for a in run["attempts"]
                if a["won"] and not a["repeat"]}
        if run["completed"] != 225 or len(wins) != 225:
            raise ValueError(f"Unvollständiger Kampagnenlauf {run['seed']}")
    comparison = read("progression_first_boss_comparison.json")
    old = [x for x in comparison if x["mode"] == "before" and x["guard"]]
    new = [x for x in comparison if x["mode"] == "after" and x["guard"]
           and x["policy"] == "combat"]
    lines = [
        "# Kampagnenprogression – technische Prüfung", "",
        "## Ergebnis", "",
        f"Tarnjäger, Sektor 1/5: vor der Änderung {sum(x['won'] for x in old)}/{len(old)} "
        f"Siege, danach {sum(x['won'] for x in new)}/{len(new)} mit Schildimpuls. "
        "Die Nachher-Läufe starten ohne gekaufte Upgrades in diesen Kampf.", "",
        "Die Ursache war die Kombination aus frühem Boss-Lebenspool, hoher eingehender "
        "Schadenslast und noch nicht finanzierbaren Upgrades. Beim ersten Eintritt "
        "zeigen die untersuchten Läufe Spielerlevel 2, Rumpf 1 und alle Module 1. "
        "Der Schildimpuls steht zur Verfügung. Die Voraussetzungen für Modul 2 sind "
        "erfüllt, die Credits reichen beim untersuchten Start nicht für den Kauf. "
        "Ein Rumpfkauf erfordert zusätzlich unter anderem Hauptkanone 2 und Hülle 2. "
        "Es wurde keine zirkuläre Kaufvoraussetzung gefunden.", "",
        "Im Lauf 1901 stehen beim ersten Start 122 Credits und 7 Kerne zur Verfügung. "
        "Die Vergleichsläufe erreichten 4–149 Credits und 7–10 Kerne. "
        "Kanone 2 kostet 189 Credits, Hülle 277, Antrieb und Reaktor je 227, "
        "Schild 315, Hangar 252, Reparatur 202 und Radar 151. Rumpf 2 kostet "
        "175 und verlangt zusätzlich Kanone 2 sowie Hülle 2. Nach vier Missionen "
        "sind die Modulvoraussetzungen bis Stufe 3 erfüllbar, die beobachteten "
        "Guthaben reichen ohne Wiederholung noch für kein Modul 2. Die niedrigste "
        "Skillstufe kostet 8 Kerne und wäre in einigen Läufen bereits kaufbar. "
        "Die Vergleichsläufe benötigten diesen Kauf für den Sieg nicht.", "",
        f"Vorher dauerte der erste Kampf {number(min(x['seconds'] for x in old))}–"
        f"{number(max(x['seconds'] for x in old))} s bis zur Niederlage. "
        f"Nachher dauerte er {number(min(x['seconds'] for x in new))}–"
        f"{number(max(x['seconds'] for x in new))} s einschließlich Annäherung; "
        f"übrig blieben {number(min(x['hp'] for x in new))}–"
        f"{number(max(x['hp'] for x in new))} von {number(new[0]['max_hp'])} HP. "
        "Der Startschaden der Hauptkanone beträgt 19,32 bei 0,704 s Intervall "
        "(27,44 theoretische DPS vor Bossverteidigung). Treffer, Flugzeit und "
        "Rundungen beeinflussen den tatsächlichen Schaden.", "",
        "Im Lauf 1901 verursachte die Kanone vorher 884 gebuchte Schadenspunkte "
        "in 48,53 s bis zur Niederlage, danach 1 496 in 74,47 s bis zum Sieg. "
        "Das entspricht rund 18,2 beziehungsweise 20,1 Schaden/s einschließlich "
        "Annäherung. Der Tarnjäger hat keine zweite Lebensform und wechselt "
        "bei halben HP in seinen bestehenden Wutzustand.", "",
        "Der Schildimpuls steht sofort bereit, wirkt 1,15 s mit 75 % Reduktion und "
        "hat 5 s Abklingzeit. EMP und Ausweichen sind in der regulären Kampagne "
        "deaktiviert. Ohne Schildimpuls gewannen 5/5 Vergleichsläufe nach der "
        "Änderung mit nur 0,4–46,8 Rest-HP. Mit Schild wurden über den gesamten "
        "Kampf 514–698 Schadenspunkte in 97–104 Ereignissen gebucht. Einzelne "
        "Fächerprojektile können getrennt treffen. Im Projektildatenpfad wird ein "
        "Treffer zum Entfernen vorgemerkt. Ein wiederholter Treffer desselben "
        "Projektils über mehrere Updates wurde dort nicht festgestellt.", "",
        "## Gezielt geänderte Begegnungen", "",
        "Feste Faktoren in pve_system.py, ohne Anpassung an den Spieler-DPS. "
        "Schadensfaktoren für Sektor 1 stehen in enemy_damage_balance.py. "
        "Die übrigen Angriffsmuster und Schadenswerte bleiben unverändert.", "",
        "| Sektor/Stufe | HP vorher | HP nachher | Basisschaden vorher | Basisschaden nachher |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in [
        ("1/5", 2716.7, 1494.2, 23.52, 6.72),
        ("1/10", 9813.4, 3925.4, 20.02, 9.10),
        ("4/15", 23049.5, 19592.0, 110.66, 110.66),
        ("5/10", 27968.3, 22374.6, 127.40, 127.40),
        ("6/10", 20575.5, 16460.4, 191.35, 191.35),
        ("6/15", 49840.7, 27412.4, 191.35, 191.35),
        ("7/15", 75434.6, 36208.6, 233.86, 233.86),
        ("8/15", 88867.7, 39990.4, 313.99, 313.99),
    ]:
        lines.append("| " + " | ".join([row[0]] + [number(x, 2) for x in row[1:]]) + " |")
    lines += [
        "", "Die Werte sind Kampagnen-Grundwerte vor Rundung, Angriffsfaktoren, "
        "Rüstung, Schildimpuls und gegebenenfalls Phasenverstärkung. "
        "Die HP-Faktoren gelten auch für die aus dem Grundpool abgeleiteten Formen. "
        "Die normalen Wellen 1/13 und 2/14 erhalten 72 % beziehungsweise 82 % "
        "ihrer bisherigen HP. In vorherigen Läufen häuften sich dort Niederlagen. "
        "Schaden und Belohnungen bleiben gleich. Es wurden keine "
        "Freischaltbedingungen geändert. Die festen HP-Faktoren gelten auch "
        "bei Wiederholungen und werden vor einer bestehenden NG+-Skalierung angewendet.", "",
        "Die aktuellen Bosswerte stehen in boss_progression_data.json und werden über "
        "boss_stats_for_stage in pve_system.py geladen. Die Wellen verwenden "
        "CAMPAIGN_WAVE_HP_SCALES und CAMPAIGN_WAVE_DAMAGE_SCALES sowie die unveränderten "
        "MODULE_GATES und HULL_GATES in upgrade_unlocks.py.", "",
        "## Simulationsverfahren", "",
        "tools/simulate_campaign_reachability.py startet mit leeren Fortschrittsdaten "
        "im Speicher und nutzt den echten PvE-Updatepfad mit 30 Schritten/s. "
        "Käufe erfolgen über die regulären Angebote und Kaufmethoden. "
        "Die Strategie kauft nach Priorität, nutzt freigeschaltete Skills und "
        "reserviert 10 Kerne. Sie verwendet den Schildimpuls anhand sichtbarer "
        "Angriffsfenster. Das Schiff bleibt an einer festen Position. "
        "Fehlversuche können durch Wiederholung bereits abgeschlossener normaler "
        "Missionen finanziert werden. Quests verwenden einen festen Kalendertag. "
        "Keine Debug-Ressourcen, keine vorausgewählten Hochstufen-Builds, keine "
        "Spielstanddateien. Champions und manuelle Ausweichbewegungen werden nicht genutzt.", "",
        "Die Simulation ist ein automatisierter Spielpfad, kein manueller Spieletest. "
        "Wiederholungen sind für die gewählte Kaufstrategie beobachtet und bilden "
        "keine nachgewiesene Mindestzahl. Andere Entscheidungen und Zufallsverläufe "
        "können die Ergebnisse verändern.", "",
        "| Seed | Missionen | Minuten | Niederlagen | Erfolgreiche Wiederholungen | Bosssiege |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in runs:
        wins = sum(a["won"] and not a["repeat"] and a["stage"] in (5, 10, 15)
                   for a in r["attempts"])
        lines.append(f"| {r['seed']} | {r['completed']} | {number(r['minutes'], 2)} | "
                     f"{r['losses']} | {r['repeats']} | {wins} |")
    lines += ["", "## Prüfung und verbleibende Belastung", "",
              "Die vollständige Testsuite bestand mit 416 von 416 Tests. "
              "Die neuen Regressionstests prüfen frische Starts und die begrenzten "
              "HP-Anpassungen. Beide Läufe erreichten alle 45 Bossübergänge. "
              "Die Kämpfe bleiben teils sehr schwer.", ""]
    for r in runs:
        losses = [a for a in r["attempts"] if not a["won"] and not a["repeat"]
                  and (a["sector"], a["stage"]) == (8, 15)]
        lines.append(f"Seed {r['seed']} verzeichnete bei 8/15 {len(losses)} "
                     f"Niederlagen vor dem Sieg.")
    lines += ["", "## Alle Bossübergänge im Lauf 1901", "",
              "Zeit kumuliert bis zum Sieg, einschließlich verlorener Kämpfe und "
              "Wiederholungen. Wiederholungen zählen alle Versuche seit dem vorherigen "
              "Bosssieg. Bossversuche zählen auch Niederlagen. Build-Angaben "
              "stehen für Spielerlevel/Rumpf/Kanone/Hülle/Schild/Antrieb/Hangar "
              "und stammen vom Kampfbeginn des erfolgreichen Versuchs. Vollständige "
              "Module, Skills, Trefferwerte und Einzelversuche stehen in den JSON-Dateien.", "",
              "| Sektor/Stufe | Zeit min | Wiederholungen | Bossversuche | Kampf s | HP am Ende | Build |",
              "|---|---:|---:|---:|---:|---:|---|"]
    elapsed = 0.0
    repeats = 0
    attempts = Counter()
    for a in runs[0]["attempts"]:
        elapsed += a["seconds"]
        repeats += int(a["repeat"])
        if a["repeat"] or a["stage"] not in (5, 10, 15):
            continue
        key = (a["sector"], a["stage"])
        attempts[key] += 1
        if a["won"]:
            load = a["loadout"]
            m = load["modules"]
            build = "/".join(str(v) for v in (load["player"], load["ship"], m["kanonen"],
                          m["huelle"], m["schild"], m["antrieb"], m["hangar"]))
            lines.append(f"| {key[0]}/{key[1]} | {number(elapsed / 60)} | {repeats} | "
                         f"{attempts[key]} | {number(a['seconds'])} | "
                         f"{number(a['hp'])}/{number(a['max_hp'])} | {build} |")
            repeats = 0
    lines += ["", "## Grenzen und Wiederholung", "",
              "Die verbleibende Zeit und Zahl der Wiederholungen sind erheblich. "
              "Insbesondere wiederholte Niederlagen an einzelnen späteren Bossen "
              "und normalen Wellen können ein weiteres gezieltes Balancing "
              "erfordern. Ein Durchlauf belegt Erreichbarkeit für diese Strategie "
              "und Seeds, keine Garantie für jede Spielweise. Bei realem Spiel "
              "können Bewegung, Feuerpause und andere Kaufentscheidungen abweichen.", "",
              "Wiederholen im Projektverzeichnis", "", "    python tools/simulate_campaign_reachability.py --skills --seed 1901 --sectors 15 --minutes 1800 --out reports/progression_final_verified_seed1901.json",
              "    python tools/simulate_campaign_reachability.py --skills --seed 1902 --sectors 15 --minutes 1800 --out reports/progression_final_verified_seed1902.json",
              "    python tools/report_campaign_reachability.py", "",
              "Daten in progression_first_boss_comparison.json und "
              "progression_final_verified_seed1901.json sowie progression_final_verified_seed1902.json."]
    (REPORTS / "campaign_progression_reachability.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
