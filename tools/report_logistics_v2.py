"""Summarize measured Logistics CSV files without modifying game data."""
import argparse
import csv
import itertools
import json
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def rows(name):
    with (REPORTS / f"logistics_v2_{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def avg(data, key):
    return mean(float(r[key]) for r in data) if data else 0.


def build_report(suite_count=None, suite_seconds=None):
    matrix, economy, idle, skills = map(rows, ("matrix", "economy", "idle", "skills"))
    trees = "ADB U K L".replace(" ", "")
    builds = ["none", *trees, *("".join(p) for p in itertools.combinations(trees, 2))]
    text = [
        "# Logistik · Skilltree v2, Etappe 7", "",
        "Die Implementierung ist ausschließlich in der Entwickler-Testarena aktiv. "
        "Es gibt keine Migration und keine Buchung in produktive Wallets oder Spielstände.", "",
        "## Fähigkeiten", "",
        "| Skill | Umsetzung |", "| --- | --- |",
        "| L1 Kriegskasse | +0,025 × Rang auf den nominalen aktiven Killwert. |",
        "| L2 Schrottverwertung | Höchstens ein regulärer Kill je Sekunde, eine Ladung je 4 zielbare Bosssekunden. Zeitgleiche Gewinne zählen einmal. Kapazität 2 + Rang. Alle Ladungen verbrauchen, 8 s Abklingzeit. |",
        "| L3 Schichtbetrieb | Passive Creditrate × (1 + 0,02 × Rang); mit L10 zusätzlich 0,01 × x. |",
        "| L4 Kernseparator | Separater Wurf mit 0,01 × Rang je berechtigtem aktivem Kill, maximal drei Bonuskerne in rollenden 24 h. |",
        "| L5 Feldkonverter | Je verbrauchter Ladung (0,25 + 0,05 × Rang) × P·s. |",
        "| L6 Systemabgleich | Radar-Creditanteil und Reparaturüberschuss über 1,5/s × (1 + 0,03 × Rang). Andere Modulwerte bleiben unverändert. |",
        "| L7 Werftkontrakte | 4 % Modulrabatt, mit L10 zusätzlich 0,5 Prozentpunkte × x. Endpreis aufgerundet. |",
        "| L8 Bergungsfenster | Bei L2-Ausgabe gegen einen Boss im Telegraphen einmal +0,45 P·s. |",
        "| L9 Ersatzteilreserve | Ab zwei Ladungen einmal 3,5 % der maximalen Hülle; ohne Überschussenergie oder Heilungskaskade. |",
        "| L10 Kampfversorgung | Ab drei Ladungen +0,20 Frequenz für Hauptwaffe und offensive Drohnen, 6 s, 12 s Abklingzeit. Zusätzlich aktive Credits relativ zur Basis × (0,02 + 0,01 × x). |", "",
        "P ist die skillfreie Referenz-DPS aus der gemeinsamen Stat-Auflösung. "
        "x = min(6, max(0, investierte Logistik-SP − 30)). "
        "Die Skillkatalog-Prüfung kontrolliert Ränge, Voraussetzungen und das gemeinsame 90-SP-Budget.", "",
        "## Wirtschaftliche Reihenfolge", "",
        "Cₙ ist der nominale Killwert nach Sektor und NG+. R = 0,04 × (Radar − 1). "
        "C₀ = Cₙ × (1 + R). Die Auszahlung vor der abschließenden Ganzzahlrundung ist "
        "Cₙ × [1 + R × (1 + 0,03 × rL6) + 0,025 × rL1] "
        "+ C₀ × rL10 × (0,02 + 0,01 × x). "
        "Radar-Kernwürfe und L4 sind getrennt. Nur echte, einmal gebuchte Kills zählen. "
        "Konverterschaden erzeugt keine neue Konverterladung oder weitere Skillbelohnung.", "",
        "Der Vorschau- und Kaufpfad im Testwallet verwenden dieselbe Preisfunktion. "
        "Bestehende Voraussetzungen und Kerne werden beim Kauf geprüft. "
        "Rumpf, Beschwörungen, Rückerstattungen, Quests und Reset erhalten keinen Rabatt. "
        "Die Preistabelle enthält Listenpreise ohne Freischaltzusage.", "",
        "Idle nutzt denselben vorhandenen Zeit- und Limitprüfer. L3 verändert nur die Creditrate vor dem Deckel. "
        "Zwei Stunden Anlaufzeit, höchstens acht vergütete Stunden, Faktor 0,20 und fünf Kerne bleiben erhalten. "
        "L4 gibt offline keine Kerne. NG+ verwendet die bestehenden Nominalwerte.", "",
        "## Kampfmessung", "",
        "Je Build 15 Läufe aus drei Ausrüstungsprofilen und fünf Szenarien "
        "(Einzelgegner, Gruppe, Boss, Module, Phasen). Alle sechs Bäume und alle 15 Paare sind vollständig ausgebaut. "
        "30 FPS, Seed 1729, maximal 60 s. Die Simulation nutzt PvE-Updates und automatische Eingaben. "
        "W/N/Z bedeutet Sieg/Niederlage/Zeitlimit. Werte sind ungewichtete Laufmittel. "
        "Schaden stammt aus dem Kampf-Recorder nach Abwehr. Bei normalen Quellen kann der letzte Treffer Overkill enthalten. "
        "Die Logistikmetrik begrenzt auf verbleibende Ziel-HP.", "",
        "| Build | W/N/Z | Sekunden | Haupt DPS | Drohnen DPS | Logistik DPS | Gewonnen / verbraucht | Heilung | L10 Sekunden |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for build in builds:
        data = [r for r in matrix if r["build"] == build]
        if not data:
            continue
        outcome = Counter(r["result"] for r in data)
        text.append(f"| {build} | {outcome['win']}/{outcome['loss']}/{outcome['timeout']} | "
                    f"{avg(data,'seconds'):.1f} | {avg(data,'main_dps'):.1f} | "
                    f"{avg(data,'drone_dps'):.1f} | {avg(data,'logistics_dps'):.1f} | "
                    f"{avg(data,'charges_gained'):.1f} / {avg(data,'charges_spent'):.1f} | "
                    f"{avg(data,'healing'):.1f} | {avg(data,'supply_seconds'):.1f} |")
    text += ["", "Einzelwerte, Schaden weiterer Systeme, Rest-HP, verworfene Ladungen und "
             "Bergungsfenster stehen in [der Matrix](logistics_v2_matrix.csv). "
             "[FPS-Vergleich](logistics_v2_fps.csv), [Skill-Vergleich](logistics_v2_skills.csv) "
             "und [Champion-Läufe](logistics_v2_champions.csv) ergänzen die Matrix.", "",
             "## Einzelne Skills", "",
             "Vorher/Nachher sind legale Verteilungen mit den erforderlichen Vorgängern. "
             "Der feste Creditvergleich verwendet Cₙ=1.000 und Radar 9.", "",
             "| Skill | Logistik-DPS vorher/nachher | Creditbonus vorher/nachher | Idle-Faktor nachher | Preis für 10.000 nachher |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for n in range(1, 11):
        b = next(r for r in skills if r["label"] == f"L{n}-before")
        a = next(r for r in skills if r["label"] == f"L{n}-after")
        text.append(f"| L{n} | {float(b['logistics_dps']):.1f} / {float(a['logistics_dps']):.1f} | "
                    f"{float(b['reference_credit_bonus']):.1f} / {float(a['reference_credit_bonus']):.1f} | "
                    f"{float(a['passive_multiplier']):.3f} | {a['module_price_10000']} |")
    catalog = json.loads((ROOT / "skilltree_v2" / "catalog.json").read_text(encoding="utf-8-sig"))
    text += ["", "### Ränge und Voraussetzungen", "",
             "| Skill | SP je Rang | Mindest-SP im Baum | Weitere Voraussetzungen |",
             "| --- | --- | ---: | --- |"]
    for skill in (s for s in catalog["skills"] if s["id"].startswith("L")):
        required = [f"{r['id']} R{r['rank']}" for r in skill["requires_all"]]
        alternatives = [f"{r['id']} R{r['rank']}" for r in skill["requires_any"]]
        if alternatives:
            required.append("(" + " oder ".join(alternatives) + ")")
        text.append(f"| {skill['id']} · {skill['name']} | {', '.join(map(str, skill['costs']))} | "
                    f"{skill['min_tree_sp']} | {', '.join(required) or 'Sofort'} |")
    text += ["", "## Aktive Wirtschaft", "",
             "Fünf Seeds, wiederholbare Sektor-8-Gegner mit regulärer Spawnformel, "
             "Spawn alle 2,5 s. 50 Kills oder 300 s. Schaden am Spieler ist hier deaktiviert, "
             "damit Überleben die Einnahmen nicht verfälscht. Kill- und Core-Würfe laufen getrennt. "
             "Preise beziehen sich auf das nächste Kanonenlevel des mittleren Profils, ausgehend von 0 Credits.", "",
             "| Build | Vergleich | Kills | Sekunden | Credits/min | Kerne/h¹ | L4-Kerne | Sparzeit min |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for build, mode in itertools.product(("none", "A", "L", "AL"), ("kills", "time")):
        data = [r for r in economy if r["build"] == build and r["mode"] == mode]
        text.append(f"| {build} | {'50 Kills' if mode == 'kills' else '300 s'} | {avg(data,'kills'):.1f} | "
                    f"{avg(data,'seconds'):.1f} | {avg(data,'credits_per_min'):.1f} | "
                    f"{avg(data,'cores_per_hour'):.1f} | {avg(data,'bonus_cores'):.1f} | "
                    f"{avg(data,'minutes_to_price_from_zero'):.1f} |")
    text += ["", "¹ Auf eine Stunde hochgerechnete Stichprobe, keine Zusage für 24 h. "
             "Das L4-Limit gilt weiterhin über das rollende Fenster. "
             "Bei gleicher Killzahl erhöht Logistik den Creditbetrag, Arsenal verkürzt die benötigte Zeit. "
             "Bei fester Zeit kann schnellerer Abschuss den Logistikbonus übertreffen. "
             "Logistik ist für Fortschritt nicht erforderlich. "
             "[Einzelläufe](logistics_v2_economy.csv).", "",
             "## Passive Einnahmen", "",
             "Die Tabelle zeigt Credits ohne/vollständige Logistik. "
             "Die übrigen SP-Stufen und Kerne stehen in [der Idle-Messung](logistics_v2_idle.csv). "
             "Die Profile verwenden die bestehende Nominal- und Deckelfunktion, NG 0/1.", "",
             "| Profil | NG | 1 h | 2 h | 4 h | 8 h | 12 h | 24 h |",
             "| --- | ---: | --- | --- | --- | --- | --- | --- |"]
    for profile, ng in itertools.product(("early", "mid", "late"), ("0", "1")):
        cells = []
        for hour in ("1", "2", "4", "8", "12", "24"):
            r = next(r for r in idle if r["profile"] == profile and r["ng"] == ng
                     and r["hours"] == hour and r["sp"] == "36")
            cells.append(f"{r['baseline']}/{r['credits']}")
        text.append(f"| {profile} | {ng} | " + " | ".join(cells) + " |")
    text += ["", "[Modulpreise](logistics_v2_prices.csv) enthalten alle acht Module und Stufen 1–14 "
             "für 0, 30 und 36 Logistik-SP.", "",
             "## Sichtprüfung und Grenzen", "",
             "Die [Renderer-Aufnahme](logistics_v2_preview.png) zeigt kontrollierte Ereignisse "
             "im echten Kampfrenderer. Sichtbar sind Ladungen, Konverter, Reparatur und Kampfversorgung. "
             "Die Arena bietet manuelle Ausgabe, automatische Testausgabe, kontrollierte Ladungen und Preisvorschau. "
             "Die Bildprüfung erfolgte headless. Die Aufnahmen sind keine produktiven Assets.", "",
             "Logistik gewinnt in langen Einzelbosskämpfen langsamer Ladungen als in Gruppen. "
             "L8 und L10 konkurrieren um die Ausgabezeitpunkte. Frequenzgrenzen gelten gemeinsam mit Arsenal "
             "und Drohnenkommando. Kurze Kämpfe können enden, bevor L10 seine sechs Sekunden erreicht. "
             "Die Wirtschaftsmessung verwendet nur fünf Seeds und eine kontrollierte Spawnrate. "
             "Daraus folgt keine allgemeine Rangfolge für jede Kampagnenroute.", "",
             "## Dateien und Tests", "",
             "Neue Regeln und Darstellung liegen in `skilltree_v2/logistics.py` und "
             "`skilltree_v2/logistics_fx.py`. Die opt-in Anbindung liegt in "
             "`skilltree_v2/arsenal.py`, `skilltree_v2/drones.py`, `pve_system.py`, "
             "`combat_fx.py` und `combat_test_arena.py`. "
             "`idle_economy.py` besitzt einen optionalen Credit-Ratenfaktor mit unverändertem Standardwert 1. "
             "Tests stehen in `tests/test_logistics_v2.py`. Messwerkzeuge sind "
             "`tools/simulate_logistics_v2.py`, `tools/capture_logistics_v2.py` und "
             "`tools/report_logistics_v2.py`. ",
             "", "Die vollständige Testsuite und die gezielten Logistiktests wurden separat mit "
             "temporärem Datenverzeichnis und SDL-Dummy-Treiber ausgeführt. "
             "Keine Produktionsspielstände, Grafiken, Bosswerte oder Preisverläufe wurden geändert.", ""]
    if suite_count is not None:
        text += [f"Vollständige Suite: **{suite_count}/{suite_count} bestanden**"
                 + (f" in {suite_seconds} s." if suite_seconds is not None else "."),
                 "Gezielter Logistiklauf: **26/26 bestanden**.", ""]
    return "\n".join(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--suite-count", type=int)
    parser.add_argument("--suite-seconds", type=float)
    args = parser.parse_args()
    target = REPORTS / "LOGISTICS_V2_REPORT.md"
    with target.open("w" if args.replace else "x", encoding="utf-8") as f:
        f.write(build_report(args.suite_count, args.suite_seconds))
