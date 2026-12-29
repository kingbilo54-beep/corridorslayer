"""Summarize MOD-01 proposal probes without reading player saves."""
import json
from collections import deque
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
WAVES = (10, 25, 50, 100, 200, 500, 1000)
MARKS = ((25, 2, 1, 2), (50, 4, 2, 3), (100, 8, 3, 5),
         (200, 12, 5, 8), (500, 20, 8, 12), (1000, 40, 12, 20))


def read(name):
    return json.loads((REPORTS / f"MOD_01_PVE_V2_{name}.json").read_text(encoding="utf-8"))["results"]


def number(n):
    return f"{n:.1f}".replace(".", ",")


def base_credit(sector):
    return int(40 + 25*(sector-1) - (15/16)*max(0, sector-7)**2 + .5)


def cell(rows):
    waves = [r["waves"][0] for r in rows]
    return (f"{sum(w['result'] == 'win' for w in waves)}/{len(waves)} · "
            f"{number(median(w['seconds'] for w in waves))} s · "
            f"{number(median(w['hull_pct'] for w in waves))} %")


def projected_long_rewards(run):
    """Checkpoint settlements, rolling 24-hour budgets, no logistics bonus."""
    b = base_credit({"early": 1, "mid": 7, "late": 15}[run["profile"]])
    clock = credits = cores = pending = wins = 0
    credit_ledger, core_ledger = deque(), deque()
    for wave in run["waves"]:
        clock += wave["seconds"]
        if wave["result"] != "win":
            break
        wins += 1
        pending += 5 if wave["boss"] else 1
        if wave["boss"]:
            while credit_ledger and credit_ledger[0][0] <= clock - 86400:
                credit_ledger.popleft()
            while core_ledger and core_ledger[0][0] <= clock - 86400:
                core_ledger.popleft()
            paid = min(pending*b, 100000-sum(n for _, n in credit_ledger))
            core = min(1, 12-sum(n for _, n in core_ledger))
            credits += paid
            cores += core
            credit_ledger.append((clock, paid))
            core_ledger.append((clock, core))
            pending = 0
    marks = [m for m in MARKS if m[0] <= wins]
    return credits + b*sum(m[1] for m in marks), cores+sum(m[2] for m in marks), wins+sum(m[3] for m in marks)


def main():
    samples, continuous, challenges, extended = (read(n) for n in
                                                ("SAMPLES", "CONTINUOUS", "CHALLENGES", "EXTENDED"))
    lines = ["# MOD-01 – Auswertung der experimentellen PvE-Proben", "",
             "Alle Angaben stammen aus dem PvE-Updatepfad bei 30 Hz. Einzelproben starten mit voller Hülle. "
             "Die Dauer umfasst auch verlorene Versuche. Angaben je Zelle Siege/Versuche, Medianzeit, Medianhülle.", "",
             "## Einzelwellen ohne SP", "",
             "| Welle | Früh | Mitte | Spät |", "| ---: | --- | --- | --- |"]
    for wave in WAVES:
        cells = [cell([r for r in samples if r["profile"] == p and r["tree"] == "none"
                       and r["risk"] == "standard" and r["start"] == wave])
                 for p in ("early", "mid", "late")]
        lines.append(f"| {wave} | {' | '.join(cells)} |")
    lines += ["", "## Einzelbäume in der Mitte", "",
              "24 SP, jeweils ein Seed. A Arsenal, D Drohnenkommando, B Bastion, U Überleben, "
              "K Kommandant, L Logistik.", "", "| Baum | W50 | W200 |", "| --- | --- | --- |"]
    for tree in ("A", "D", "B", "U", "K", "L"):
        cells = [cell([r for r in samples if r["tree"] == tree and r["start"] == w]) for w in (50, 200)]
        lines.append(f"| {tree} | {' | '.join(cells)} |")
    lines += ["", "## Herausforderungen", "", "| Wahl | W49 normal | W50 Boss |", "| --- | --- | --- |"]
    for risk in ("standard", "storm", "armor", "ranged", "close", "switch", "boss"):
        cells = [cell([r for r in challenges if r["risk"] == risk and r["start"] == w]) for w in (49, 50)]
        lines.append(f"| {risk} | {' | '.join(cells)} |")
    lines += ["", "## Zusammenhängende Läufe", "",
              "Die Hülle, Cooldowns und Ressourcen werden zwischen Wellen übernommen. "
              "Die Auszahlung ist eine nachträgliche Modellrechnung aus gesicherten Abschnitten, "
              "ohne Logistikbonus. Erstjuwelen zählen auch vor dem letzten Prüfpunkt. "
              "Die einmaligen Meilensteine sind in der Auszahlung enthalten.", "",
              "| Profil / Seed | Besiegt | Ausgang | Zeit | Hülle | Credits | Cores | Juwelen |",
              "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |"]
    for run in sorted(continuous, key=lambda x: (x["profile"], x["seed"])):
        wins = sum(w["result"] == "win" for w in run["waves"])
        bank = wins // 10 * 10
        b = base_credit({"early": 1, "mid": 7, "late": 15}[run["profile"]])
        marks = [m for m in MARKS if m[0] <= wins]
        credits = (bank // 10 * 14 + sum(m[1] for m in marks)) * b
        cores = bank // 10 + sum(m[2] for m in marks)
        gems = wins + sum(m[3] for m in marks)
        sec = sum(w["seconds"] for w in run["waves"])
        lines.append(f"| {run['profile']} / {run['seed']} | {wins} | {run['waves'][-1]['result']} | "
                     f"{number(sec)} s | {number(run['waves'][-1]['hull_pct'])} % | "
                     f"{credits} | {cores} | {gems} |")
    campaign = read("CAMPAIGN")
    lines += ["", "## Ertragsvergleich als Zeitproxy", "",
              "Kampagne verwendet echte Wiederholungsmissionen S/3 und S/15 ohne SP. "
              "Endless verwendet je neunmal die mediane W25-Normalzeit und einmal die W10-Bosszeit. "
              "Kampagne verwendet entsprechend neun S/3 und einmal S/15. "
              "Die Rechnung ist ein Proxy, kein zusammenhängender Kampagnenvergleich. "
              "Nur Kill-Credits, ohne Quest, Idle oder Logistik.", "",
              "| Profil | Kampagne Credits/min | Endless Credits/min |", "| --- | ---: | ---: |"]
    for profile, sector in (("early", 1), ("mid", 7), ("late", 15)):
        base = base_credit(sector)
        normal = [r for r in campaign if r["profile"] == profile and r["stage"] == 3 and r["result"] == "win"]
        boss = [r for r in campaign if r["profile"] == profile and r["stage"] == 15 and r["result"] == "win"]
        en = [r["waves"][0] for r in samples if r["profile"] == profile and r["tree"] == "none"
              and r["start"] == 25 and r["risk"] == "standard"]
        eb = [r["waves"][0] for r in samples if r["profile"] == profile and r["tree"] == "none"
              and r["start"] == 10 and r["risk"] == "standard"]
        if normal and boss and all(r["result"] == "win" for r in en+eb):
            campaign_rate = 60*(9*median(r["credits"] for r in normal)+median(r["credits"] for r in boss)) / (
                9*median(r["seconds"] for r in normal)+median(r["seconds"] for r in boss))
            endless_rate = 60*14*base/(9*median(r["seconds"] for r in en)+median(r["seconds"] for r in eb))
            lines.append(f"| {profile} | {number(campaign_rate)} | {number(endless_rate)} |")
        else:
            lines.append(f"| {profile} | nicht vergleichbar | nicht vergleichbar |")
    lines += ["", "## Langzeit und NG+", "",
              "| Profil / Seed | Start–Ziel | q | NG+ | Besiegt / Ausgang | Zeit | Hülle |",
              "| --- | --- | ---: | ---: | --- | ---: | ---: |"]
    for run in sorted(extended, key=lambda x: (x["start"], x["pressure"], x.get("ng_plus", 0), x["seed"])):
        wins = sum(w["result"] == "win" for w in run["waves"])
        sec = sum(w["seconds"] for w in run["waves"])
        lines.append(f"| {run['profile']} / {run['seed']} | {run['start']}–{run['end']} | "
                     f"{run['pressure']} | {run.get('ng_plus', 0)} | {wins} / {run['waves'][-1]['result']} | "
                     f"{number(sec)} s | {number(run['waves'][-1]['hull_pct'])} % |")
    lines += ["", "## Modellierte Auszahlung der langen Läufe", "",
              "Ohne Logistikbonus, mit rollierenden Budgets und einmaligen Meilensteinen. "
              "Der letzte ungesicherte Abschnitt zählt nur für Erstjuwelen.", "",
              "| Seed | Credits | Cores | Juwelen |", "| --- | ---: | ---: | ---: |"]
    for run in sorted((r for r in extended if r["start"] == 1 and r["end"] == 1000), key=lambda x: x["seed"]):
        cr, co, je = projected_long_rewards(run)
        lines.append(f"| {run['seed']} | {cr} | {co} | {je} |")
    lines += ["", "Zwei Seeds ergeben keine belastbare Siegquote. Die langen Läufe enden bei Niederlage "
              "oder am Ziel. Die Tabelle zeigt weder manuelles Ausweichen noch eine geprüfte "
              "produktive Buchung. Einzelproben ersetzen keine zusammenhängenden Läufe.", ""]
    (REPORTS / "MOD_01_PVE_V2_AUSWERTUNG.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
