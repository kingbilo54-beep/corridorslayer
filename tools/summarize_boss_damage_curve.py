"""Combine the measured boss runs into encounter and attack tables."""
import csv
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1] / "reports"
sys.path.insert(0, str(ROOT.parent))
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import boss_attack_sequences as sequences
import enemy_damage_balance as balance
import pve_system as pve


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def key(row):
    return row["sector"], row["stage"]


def outcome(row):
    return "win" if row["won"] else "death" if row["died"] else "timeout"


def write_csv(name, rows):
    with (ROOT / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def attack_rules(kind, form, spawn, sector_mult, base_scale, baseline):
    phase_factor = (balance.BOSS_PHASE_BASE * balance.BOSS_PHASE_ESCALATION if baseline
                    else balance.phase_damage_multiplier(kind))
    damage = spawn if form == 1 else int(spawn * phase_factor)
    registry = sequences.BOSS_SEQUENCES.get(kind, {})
    # The dragon's rage keeps the first-form action list.
    actions = registry.get(1 if kind == "dragon" else form, ())
    for action in actions:
        factor = balance.boss_hit_scale(action.kind, action.key, bool(action.hits or action.releases))
        count = len(action.hits or action.releases) or 1
        if action.kind == "dash":
            yield action.key, "movement_only", 0, 0, 0, 0
        else:
            yield action.key, "full_beam" if action.kind == "beam" else "contact_or_projectile", \
                factor, damage * factor, damage * factor, count
    if kind == "colossal_armadillo" and form == 1:
        factor = balance.boss_hit_scale("contact")
        yield "armadillo_roll", "contact", factor, damage * factor, damage * factor, 1
    if kind == "spire_walker":
        factor = balance.boss_hit_scale("beam") * pve.SPIRE_WALKER_COMBAT["weapon_damage_multiplier"]
        yield "spire_weapon", "beam_with_generators", factor, 0, damage * factor, 1
        factor = balance.boss_hit_scale("ground") * pve.SPIRE_WALKER_COMBAT["stomp_damage_multiplier"]
        yield "spire_leg_stomp", "area", factor, damage * factor, damage * factor, 1
    if kind == "dreadmaw_behemoth":
        if form == 1:
            factor = balance.boss_hit_scale("projectile", "dreadmaw_discharge")
            yield "dreadmaw_absorption_discharge", "projectile_with_energy", factor, damage * factor, damage * factor * 2, 1
        if form == 2:
            factor = balance.boss_hit_scale("beam") * pve.dreadmaw.CONFIG.drain_damage_per_second_multiplier
            yield "dreadmaw_drain", "per_second", factor, damage * factor, damage * factor, 1
    if kind == "obsidian_mantis" and form == 1:
        action = sequences.MANTIS_COUNTER
        factor = balance.boss_hit_scale(action.kind, action.key, bool(action.hits or action.releases))
        yield action.key, "conditional_contact", factor, damage * factor, damage * factor, 1
    if kind in ("interceptor", "brute"):
        for action in pve.BOSS_ATTACKS[kind]:
            factor = balance.boss_hit_scale("ground" if action["damage_mult"] >= 1.1 else "projectile")
            factor *= action["damage_mult"] * (1.12 if form == 2 else 1.)
            hit = max(1, int(damage * factor))
            count = action["count"] + (2 if form == 2 and action["pattern"] in ("fan", "radial") else 0)
            waves = action["waves"] + (1 if form == 2 and action["waves"] > 1 else 0)
            yield action["name"], "projectile", factor, hit, hit, count * waves
        effect = "legacy_spike" if kind == "interceptor" else "legacy_bomb"
        fx = (pve.SPIKE_DMG if kind == "interceptor" else pve.BOMB_DMG) * pve.BAL_ENEMY_DMG \
            * sector_mult * balance.legacy_boss_effect_scale(base_scale=base_scale)
        if form == 2:
            fx *= 1.2 * balance.BOSS_PHASE_ESCALATION
        count = (pve.SPIKE_COUNT + (1 if form == 2 else 0) if kind == "interceptor"
                 else pve.BOMB_COUNT + (2 if form == 2 else 0))
        yield effect, "area", round(fx / max(1, damage), 4), fx * (.55 if kind == "brute" else 1.), fx, count


def report(encounters):
    def number(x):
        return f"{float(x):.1f}"

    def fight(row, prefix):
        return (f"{row[f'{prefix}_result']} {number(row[f'{prefix}_seconds'])} s / "
                f"{number(row[f'{prefix}_remaining_hp'])} HP")

    non_escalating = [sum(r[f"phase2_applied_per_min_{v}"] <= r[f"phase1_applied_per_min_{v}"]
                          for r in encounters) for v in ("before", "after")]
    current_results = {name: sum(r["reachable_current_result"] == name for r in encounters)
                       for name in ("win", "death", "timeout")}

    lines = ["# Boss-Schadensskalierung – technischer Bericht", "",
             "## Ursachen und Korrektur", "",
             "Ab Sektor 9 erbten mehrere zugewiesene Archetypen den Basisschaden des "
             "wiederverwendeten Stufenslots (24/26). Die individuellen Werte aus Sektor 6–8 "
             "betrugen 28–42. Dadurch konnte etwa derselbe Void Lurker in Sektor 12 "
             "weniger Schaden verursachen als in Sektor 8.", "",
             "Für Sektor 9–15 wird der Mittelwert aus dem bisherigen Slot-Referenzwert 26 "
             "und dem vorhandenen Archetypenwert verwendet. Die Bosskurve für Sektor "
             "13/14/15 steigt auf 3,85/4,25/4,65. Die normale Gegnerkurve bleibt gleich. "
             "Die separaten Alt-Effekte für Bomben und Eisspieße berücksichtigen nun NG+ "
             "einmal. Die Sonderfaktoren für 1/5 und 1/10 bleiben erhalten.", "",
             "Der Rohschaden beim Erscheinen ist `int(Basis × 0,7 × Boss-Sektorfaktor "
             "× Begegnungsfaktor)` bei NG 0. Für NG+ wird anschließend gerundet und "
             "mit `1 + 0,25 × NG` skaliert. Phase 2 setzt den Wert einmal auf "
             "`int(Phase-1-Wert × 1,38)`. Bei Schattenweber, Ur-Serpent und "
             "Turmwandler wird vor dem Abrunden zusätzlich mit 1,20 multipliziert. Diese drei Formen hatten "
             "im stationären Test weniger Druck pro Minute. Angriffsfaktoren und "
             "Kontaktfenster bleiben unverändert. Mehrfach- und Strahlkontakte "
             "werden entsprechend ihrem vorhandenen Ablauf gezählt.", "",
             "Die zentrale Schadensannahme reduziert mit Schiffspanzerung und während "
             "des Schildimpulses zusätzlich um 75 %. Diskrete Treffer werden auf "
             "mindestens 1 abgerundet, kontinuierlicher Schaden bleibt gleitkomma-genau. "
             "Für Strahlen ist der volle angegebene Trefferwert die Summe über das "
             "aktive Fenster. Einzelne Treffer können verfehlen.", "",
             "## Messaufbau", "",
             "Die Rate nutzt 75 Sekunden je Form im echten PvE-Update bei 30 Hz, "
             "stationärem Ziel, 18 % Panzerung, ohne Schildimpuls und ohne Schüsse. "
             "Für diese Messung sind die HP künstlich erhöht und die Formen erzwungen. "
             "Die Gefechte laufen mit echten HP, Hauptkanone und Drohnen, "
             "bis Sieg, Niederlage oder höchstens 240 Sekunden. Der feste Build nutzt "
             "Spielerlevel 30, Schiff 6 und Module 7. Die Steuerung nutzt einen "
             "automatischen Schild-Zeitplan. Die Vergleichs-Builds stammen aus dem "
             "erfolgreichen alten Kampagnenlauf 1901. Die Spalte „aktuell“ nutzt die "
             "nach der Änderung tatsächlich erreichten Builds aus Lauf 1901 mit "
             "freigeschalteten Skills und Überladung. Die Steuerung ist skriptgesteuert "
             "und ersetzt keinen manuellen Spieltest.", "",
             "Die Raten gelten für den jeweiligen beobachteten Zielkontakt und sind keine "
             "garantierten Schäden im normalen Kampf. Die Form einer Messung wird "
             "für den gesamten Ratenlauf festgelegt. Bei Tarnjäger, Schlachtschiff und "
             "Eisdrache bezeichnet Form 2 die vorhandene Wutphase.", "",
             "Der Ur-Serpent liefert ein Beispiel für den Vergleich gleicher Archetypen. "
             "In 12/10 und 15/5 lag sein Spawn-Schaden vorher bei 254 und 282, "
             "nachher bei 303 und 403. Die gemessene Form-1-Rate steigt nachher "
             "von 5.576 auf 7.417 effektiven Schadenspunkten pro Minute.", "",
             f"In der stationären Messung hatte Form 2 vorher bei {non_escalating[0]} "
             f"Begegnungen keine höhere Rate als Form 1. Nachher waren es {non_escalating[1]}. "
             f"Mit den aktuell erreichten Builds ergaben einzelne Vergleichskämpfe "
             f"{current_results['win']} Siege, {current_results['death']} Niederlagen und "
             f"{current_results['timeout']} Zeitlimits. Die Kampagnenläufe enthalten Wiederholungen.", "",
             "## Alle 45 Begegnungen", "",
             "Spawn zeigt den Rohwert vor Angriffsfaktoren. Raten sind nach Panzerung. "
             "Sieg, Niederlage und Zeitlimit stehen für `win`, `death`, `timeout`. "
             "Der feste Build und die alten erreichbaren Builds stehen mit sämtlichen "
             "Werten in der verlinkten Begegnungstabelle.", "",
             "| Sektor/Stufe | Boss | Spawn vorher → nachher | Form 1 / min vorher → nachher | Form 2 / min vorher → nachher | Aktueller Build |",
             "|---|---|---:|---:|---:|---|"]
    for r in encounters:
        lines.append(f"| {r['sector']}/{r['stage']} | {r['boss']} | "
            f"{r['spawn_damage_before']} → {r['spawn_damage_after']} | "
            f"{number(r['phase1_applied_per_min_before'])} → {number(r['phase1_applied_per_min_after'])} | "
            f"{number(r['phase2_applied_per_min_before'])} → {number(r['phase2_applied_per_min_after'])} | "
            f"{fight(r, 'reachable_current')} |")
    lines += ["", "## Kampagnenläufe", ""]
    for seed in (1901, 1902):
        before = read(f"progression_final_verified_seed{seed}.json")
        after = read(f"boss_curve_campaign_seed{seed}.json")
        lines.append(f"- Seed {seed} vorher {before['completed']} Stufen, {before['minutes']} Minuten, "
                     f"{before['losses']} Niederlagen, {before['repeats']} Wiederholungen. "
                     f"Nachher {after['completed']} Stufen, {after['minutes']} Minuten, "
                     f"{after['losses']} Niederlagen, {after['repeats']} Wiederholungen.")
    lines += ["", "## Detaildaten und Code", "",
              "- [Begegnungen](boss_damage_encounters.csv) enthalten feste und erreichbare Builds, "
              "Kampfzeit, Ergebnis, Rest-HP, Spitzen und Raten.",
              "- [Angriffsmessungen](boss_damage_attacks.csv) enthalten beobachtete Treffer, "
              "Rohwerte und effektive Werte pro Angriff und Form.",
              "- [Angriffsregeln](boss_damage_attack_rules.csv) enthalten Faktoren und "
              "theoretische Rohwerte auch für registrierte Angriffe ohne Treffer im Messlauf. "
              "Bei Bewegungsaktionen entsteht kein eigener Schaden. Bei Strahlen gilt der "
              "Wert für vollständige Exposition. Die möglichen Werte bei Spire hängen von "
              "Generatoren ab, bei Dreadmaw von absorbierter Energie.",
              "Bei kontinuierlichen Angriffen geben die Messdaten zusätzlich den höchsten "
              "Einzelwert pro Update und die Summe einer zusammenhängenden Exposition an. "
              "Der Lebensentzug in der Regeldatei ist pro Sekunde angegeben.",
              "- [Bosswerte und Schadenspfade](../pve_system.py), "
              "[Skalierung](../enemy_damage_balance.py), "
              "[Formwechsel](../boss_phases.py), "
              "[Messskript](../tools/audit_boss_damage_curve.py).", "",
              "## Grenzen", "",
              "Zwei deterministische Kampagnen und stationäre Messungen decken nicht jede "
              "Spielweise ab. Flächenabstand, Ausweichen, zerstörte Module, "
              "Projektilflugzeit und tatsächliche Fähigkeitsnutzung verändern die Werte. "
              "Eine theoretisch registrierte Aktion muss in einem einzelnen Messlauf "
              "keinen Treffer erzielen. Die Phase der gemessenen Treffer entspricht "
              "der Bossphase beim Einschlag.", ""]
    (ROOT / "boss_damage_scaling_report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    fixed = {version: {(key(r), r["mode"], r["form"]): r
                       for r in read(f"boss_damage_{version}_fixed.json")}
             for version in ("before", "after")}
    reachable = {version: {key(r): r for r in read(f"boss_damage_{version}_reachable.json")}
                 for version in ("before", "after")}
    actual = {key(r): r for r in read("boss_damage_after_reachable_actual.json")}
    encounters, attacks, rules = [], [], []
    for encounter in sorted(reachable["before"]):
        sector, stage = encounter
        row = dict(sector=sector, stage=stage, boss=reachable["before"][encounter]["boss"])
        for version in ("before", "after"):
            rate1 = fixed[version][encounter, "rate", 1]
            rate2 = fixed[version][encounter, "rate", 2]
            row.update({f"base_{version}": rate1["base"],
                        f"sector_mult_{version}": rate1["sector_mult"],
                        f"base_scale_{version}": rate1["base_scale"],
                        f"phase_multiplier_{version}": rate1["phase_mult"],
                        f"ng_multiplier_{version}": rate1["ng_mult"],
                        f"spawn_damage_{version}": int(rate1["base"] * .7 *
                            rate1["sector_mult"] * rate1["base_scale"]),
                        f"phase1_applied_per_min_{version}": rate1["applied_per_min"],
                        f"phase2_applied_per_min_{version}": rate2["applied_per_min"],
                        f"phase1_peak_applied_tick_{version}": rate1["peak_applied_tick"],
                        f"phase2_peak_applied_tick_{version}": rate2["peak_applied_tick"],
                        f"phase1_peak_second_{version}": rate1["peak_second"],
                        f"phase2_peak_second_{version}": rate2["peak_second"]})
            for label, fight in (("fixed", fixed[version][encounter, "fight", 0]),
                                 ("reachable_same_build", reachable[version][encounter])):
                for field in ("seconds", "remaining_hp", "player_max_hp", "reduction", "applied_per_min"):
                    row[f"{label}_{field}_{version}"] = fight[field]
                row[f"{label}_result_{version}"] = outcome(fight)
            for form in (1, 2):
                rate = fixed[version][encounter, "rate", form]
                for name, unit, factor, low, high, count in attack_rules(rate["boss"], form,
                        row[f"spawn_damage_{version}"], rate["sector_mult"], rate["base_scale"],
                        version == "before"):
                    rules.append(dict(sector=sector, stage=stage, boss=rate["boss"], version=version,
                        form=form, attack=name, unit=unit, attack_factor=round(factor, 4),
                        raw_min=round(low, 2), raw_max=round(high, 2), windows_or_projectiles=count))
                for attack in rate["attacks"]:
                    name = {"dreadmaw_absorb": "dreadmaw_absorption_discharge",
                            "_update_armadillo_cycle": "armadillo_roll"}.get(
                                attack["attack"], attack["attack"])
                    attacks.append(dict(sector=sector, stage=stage, boss=rate["boss"],
                        version=version, form=form, attack=name, ticks=attack["ticks"],
                        exposures=attack["exposures"],
                        max_raw_tick=round(attack["max_raw_tick"], 2),
                        max_applied_tick=round(attack["max_applied_tick"], 2),
                        max_raw_exposure=round(attack["max_raw_exposure"], 2),
                        max_applied_exposure=round(attack["max_applied_exposure"], 2),
                        raw_per_min=round(attack["raw"] * 60 / rate["seconds"], 2),
                        applied_per_min=round(attack["applied"] * 60 / rate["seconds"], 2)))
        fight = actual[encounter]
        for field in ("seconds", "remaining_hp", "player_max_hp", "reduction", "applied_per_min"):
            row[f"reachable_current_{field}"] = fight[field]
        row["reachable_current_result"] = outcome(fight)
        encounters.append(row)
    write_csv("boss_damage_encounters.csv", encounters)
    write_csv("boss_damage_attacks.csv", attacks)
    write_csv("boss_damage_attack_rules.csv", rules)
    report(encounters)
    print(f"{len(encounters)} encounters, {len(attacks)} measured attack rows")


if __name__ == "__main__":
    main()
