"""Summarize MOD-01 experimental build probes; no game saves are accessed."""
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.probe_mod01_build_diversity import BUILDS, TYPES, GEAR, allocation, SECTOR
from skilltree_v2.logistics import LogisticsStats

REPORTS = Path(__file__).resolve().parents[1] / 'reports'
NAMES = dict(zip(TYPES, ('Schwarm', 'Belagerung', 'Elite', 'Störung', 'Boss', 'Gemischt')))
MARKS = ((25, 2, 1, 2), (50, 4, 2, 3), (100, 8, 3, 5), (200, 12, 5, 8),
         (500, 20, 8, 12), (1000, 40, 12, 20))


def load(name):
    return json.loads((REPORTS / name).read_text(encoding='utf-8'))['results']


def fmt(value):
    return f'{value:.1f}'.replace('.', ',')


def isolated_cell(rows):
    wins = [r for r in rows if r['win']]
    return f"{len(wins)}/{len(rows)} · {fmt(median(r['seconds'] for r in rows))} s · {fmt(median(r['hull_pct'] for r in rows))} %"


def chain_rewards(row):
    """Proposed payouts, assuming unused 24h budget and unclaimed first clears."""
    b = int(40+25*(SECTOR-1)-(15/16)*max(0, SECTOR-7)**2+.5)
    ranks = allocation(row['build'])['logistics']
    stats = LogisticsStats.resolve(ranks, 0) if ranks else None
    bonus = min(.15, max(0., (stats.credits(b, GEAR[row['gear']].radar)[1] -
                               stats.credits(b, GEAR[row['gear']].radar)[0])/b)) if stats else 0.
    wins = [w for w in row['waves'] if w['result'] == 'win']
    paid = cores = pending = 0
    for w in wins:
        pending += 5 if w['type'] == 'boss' else 1
        if w['type'] == 'boss':
            paid += min(max(0, 100000-paid), int(pending*b*(1+bonus)))
            cores += min(max(0, 12-cores), 1)
            pending = 0
    marks = [m for m in MARKS if row['start'] <= m[0] and any(w['wave'] == m[0] for w in wins)]
    return paid, cores, len(wins), sum(m[1]*b for m in marks), sum(m[2] for m in marks), sum(m[3] for m in marks)


def chain_summary(rows):
    rewards = [chain_rewards(r) for r in rows]
    seconds = sum(w['seconds'] for r in rows for w in r['waves'])
    hours = seconds / 3600
    total = [sum(x[i] for x in rewards) for i in range(6)]
    wins = [sum(w['result'] == 'win' for w in r['waves']) for r in rows]
    completed = sum(r['waves'][-1]['result'] == 'win' and r['waves'][-1]['wave'] == r['end'] for r in rows)
    hull = median(r['waves'][-1]['hull_pct'] for r in rows)
    raw = sum(r['metrics'].get('raw', 0) for r in rows)
    applied = sum(r['metrics'].get('applied', 0) for r in rows)
    prevented = sum(r['metrics'].get('prevented', 0) for r in rows)
    healing = sum(r['metrics'].get('healing', 0) for r in rows)
    return dict(completed=completed, n=len(rows), wins=median(wins), seconds=seconds/len(rows),
                seconds_per_win=seconds/sum(wins) if sum(wins) else None, hull=hull,
                raw=raw, applied=applied, prevented=prevented, healing=healing,
                cells=sum(r['repair_cells'] for r in rows),
                credits=total[0]/hours, cores=total[1]/hours, gems=total[2]/hours,
                first_credits=total[3]/hours, first_cores=total[4]/hours, first_gems=total[5]/hours)


def tradeoffs(chains, gear, start):
    points = {}
    for build in BUILDS:
        rows = [r for r in chains if r['gear'] == gear and r['start'] == start and r['build'] == build]
        s = chain_summary(rows)
        wins = sum(w['result'] == 'win' for r in rows for w in r['waves'])
        seconds = sum(w['seconds'] for r in rows for w in r['waves'])
        points[build] = (s['wins'], seconds/wins if wins else float('inf'), s['credits'])
    best_reach = max(p[0] for p in points.values())
    best_speed = min(p[1] for p in points.values())
    best_money = max(p[2] for p in points.values())
    if not any(p[1] < float('inf') for p in points.values()):
        return f'{gear}, ab W{start} · Kein Sieg im Abschnitt, Tempo und Ertrag nicht sinnvoll vergleichbar.'
    leaders = lambda i, v: {b for b, p in points.items() if abs(p[i]-v) < 1e-8}
    reach, speed, money = leaders(0, best_reach), leaders(1, best_speed), leaders(2, best_money)
    def dominates(a, b):
        return (a[0] >= b[0] and a[1] <= b[1] and a[2] >= b[2] and a != b)
    frontier = [b for b, p in points.items() if not any(dominates(q, p) for q in points.values())]
    show = lambda values: ', '.join(b for b in BUILDS if b in values) or 'keiner'
    return (f"{gear}, ab W{start} · Reichweite {show(reach)} · Tempo {show(speed)} · "
            f"Credits/h {show(money)} · alle drei {show(reach & speed & money)} · "
            f"Pareto {show(set(frontier))}")


def main():
    probes = load('MOD_01_BUILD_PROBES.json')
    chains = load('MOD_01_BUILD_CHAINS.json')
    out = ['# MOD-01 – Build-Vergleich', '',
           'Experimentelle PvE-Proben, 30 Hz, Seeds 1901 und 1729. Alle Builds nutzen 24 SP, '
           'Einzelbaum 24 oder Paar 12+12. Referenz ohne SP. Gleiche Ausrüstung und Steuerung '
           'innerhalb eines Profils. Die zwei Profile unterscheiden sich auch bei Innenräumen und Champions. '
           'Die Auswahl ist legal nach Katalog und Rumpfgrenzen. Die tatsächliche Kaufzeit wurde hier nicht gemessen.', '',
           'R9: Spielerlevel 40, Kanone 8, Antrieb 9, Rumpf 9, Reaktor 8, Hangar 7, '
           'Schild 8, Panzerung 10, Reparatur 8, Radar 8. Hangar und Kommando auf Rang 2, '
           'Jäger/Bomber, Fokus/Sperrfeuer, keine Champions. R12: Spielerlevel 60, Rumpf 12, '
           'Panzerung 15, übrige Module 12. Hangar 5 mit fünf belegten Rollen, Kommando 5, '
           'Energie 3/3/2, Schutz Kinetik/Strahl. Kapitän Lunara, Ingenieur, Lyra, Nova und Kuroi '
           'auf fünf Sternen und Level 80. Die Ausrüstung ist innerhalb jedes Profils für alle Builds gleich.', '',
           'A Arsenal, D Drohnenkommando, B Bastion, U Überleben, K Kommandant, L Logistik. '
           'Die Einzelproben starten mit voller Hülle. Zeit und Hülle sind Mediane beider Seeds einschließlich Niederlagen. '
           'W100 und W500 sind alternative Testtiefen für alle Typen, auch wenn dort regulär ein Boss vorgesehen ist.', '']
    for gear in GEAR:
        for wave in (100, 500):
            out += [f'## Einzelproben {gear}, W{wave}', '', '| Build | ' + ' | '.join(NAMES[t] for t in TYPES) + ' |',
                    '| --- | ' + ' | '.join('---' for _ in TYPES) + ' |']
            for build in BUILDS:
                cells = [isolated_cell([r for r in probes if r['gear'] == gear and r['wave'] == wave
                         and r['build'] == build and r['type'] == t]) for t in TYPES]
                out.append(f"| {build} | {' | '.join(cells)} |")
            out.append('')
    out += ['## Zusammenhängende Abschnitte', '',
            'Je zwei Seeds, 20 Wellen ab W91 oder W491. Hülle, Cooldowns und Ressourcen werden übernommen. '
            'Die Zeit endet bei Niederlage oder am Abschnittsende. Siege je Abschnitt und Hülle sind Mediane. '
            'Zeit/Sieg teilt die gesamte Kampfzeit einschließlich Niederlagen durch alle Siege. '
            'Die Stundenraten sind aus der Summe der simulierten Zeiten berechnet. '
            'Nur am Boss gesicherte wiederholbare Erträge zählen, mit frischem 24h-Budget. '
            'Erstwerte setzen alle betreffenden Wellen und Meilensteine als noch unbeansprucht voraus. '
            'Keine echte Auszahlung. Reise- und Menüzeiten fehlen. Kurze Abschnitte sind keine dauerhaften Stundenprognosen.', '']
    for gear in GEAR:
        for start in (91, 491):
            out += [f'### {gear}, W{start}–{start+19}', '',
                    '| Build | Abschnitte fertig | Siege | Zeit | Zeit/Sieg | Endhülle | HP-Schaden¹ | Verhindert¹ | Heilung | Zellen | Credits/h | Cores/h | Erstjuwelen/h | Einmalig extra Credits/Cores/Juwelen je h |',
                    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
            for build in BUILDS:
                rows = [r for r in chains if r['gear'] == gear and r['start'] == start and r['build'] == build]
                s = chain_summary(rows)
                prevented = 100*s['prevented']/s['raw'] if s['raw'] else 0
                per_win = fmt(s['seconds_per_win']) + ' s' if s['seconds_per_win'] is not None else '—'
                out.append(f"| {build} | {s['completed']}/{s['n']} | {fmt(s['wins'])} | {fmt(s['seconds'])} s | {per_win} | "
                    f"{fmt(s['hull'])} % | {fmt(s['applied'])} | {fmt(prevented)} % | {fmt(s['healing'])} | {s['cells']} | "
                    f"{fmt(s['credits'])} | {fmt(s['cores'])} | {fmt(s['gems'])} | "
                    f"{fmt(s['first_credits'])} / {fmt(s['first_cores'])} / {fmt(s['first_gems'])} |")
            out.append('')
    out += ['¹ Anteil von Rohschaden minus angewandtem Schaden am protokollierten Rohschaden. '
            'Enthält Grundreduktion und vorläufig verschobenen Schaden, keine reine Build-Quote. '
            'Offene Kommandoschuld und deren Zahlungen sind gesondert in den Rohdaten zu prüfen.', '',
            '## Zielkonflikte im Vergleich', '',
            'Reichweite ist die mediane Zahl besiegter Testwellen. Tempo ist Gesamtzeit je Sieg '
            'einschließlich verlorener Versuche. Credits/h zählt nur wiederholbare, am Boss gesicherte Credits. '
            'Gleichstände und die Begrenzung auf 20 Wellen schränken den Vergleich ein.', '']
    for gear in GEAR:
        for start in (91, 491):
            out.append('- ' + tradeoffs(chains, gear, start))
    out += ['', '## Wellentypen und Einzelbäume', '',
            'Je zwei Seeds, nur Einzelbäume mit 24 SP. Tempo und Endhülle werden nur für Siege '
            'verglichen. Gleichstände bleiben sichtbar. Die vollständigen Paarergebnisse stehen oben.', '',
            '| Profil | Typ | Schnellster Einzelbaum | Höchste Siegerhülle | Referenzsiege |',
            '| --- | --- | --- | --- | ---: |']
    for gear in GEAR:
        for kind in TYPES:
            rows = [r for r in probes if r['gear'] == gear and r['wave'] == 500 and r['type'] == kind]
            scores = {}
            for build in BUILDS[1:7]:
                won = [r for r in rows if r['build'] == build and r['win']]
                if won:
                    scores[build] = (median(r['seconds'] for r in won), median(r['hull_pct'] for r in won))
            def leaders(index, value):
                return ', '.join(b for b, s in scores.items() if abs(s[index]-value) < 1e-8)
            fastest = leaders(0, min(s[0] for s in scores.values())) if scores else 'kein Sieg'
            hull = leaders(1, max(s[1] for s in scores.values())) if scores else 'kein Sieg'
            ref = sum(r['win'] for r in rows if r['build'] == 'none')
            out.append(f'| {gear} | {NAMES[kind]} | {fastest} | {hull} | {ref}/2 |')
    out += ['', '## Ausrüstung und Forschung', '',
            'Die Zusatzprobe vergleicht bei R12/W500 neun Builds mit 24 SP, zwei Wellentypen und einem Seed. '
            'Die Ausrüstung und Energieverteilung ändern sich gemeinsam. Unterschiede lassen sich daher '
            'keinem einzelnen Modul oder Forschungsgerät kausal zuordnen.', '',
            '| Variante | Siege | Medianzeit | Mittlere Endhülle |', '| --- | ---: | ---: | ---: |']
    variants = load('MOD_01_SYSTEM_VARIANTS.json')
    for variant in ('standard', 'druck', 'strahl', 'schutz'):
        rows = [r for r in variants if r['variant'] == variant]
        out.append(f"| {variant} | {sum(r['win'] for r in rows)}/{len(rows)} | "
                   f"{fmt(median(r['seconds'] for r in rows))} s | "
                   f"{fmt(sum(r['hull_pct'] for r in rows)/len(rows))} % |")
    out += ['','Druck verwendet F01/F09/F10 und Energie 4/2/2. Strahl verwendet F02/F10 und '
            '2/4/2. Schutz verwendet F11 und 2/2/4. Standard verwendet 3/3/2. '
            'Die Rohdaten enthalten ausgelöste Forschungsereignisse. Bei Schutz blieb das Feld '
            'in diesen Proben ungenutzt, wenn die Hüllenschwelle nicht unterschritten wurde.', '',
            '## Mehrphasige Bosse', '',
            'Zusatzproben mit identischem R12-Profil bei W500, jeweils zwei Seeds. '
            'Phasen in der Tabelle sind tatsächlich erreichte Schadensgrenzen, keine angenommene Transformation.', '',
            '| Boss | Build | Siege | Medianzeit | Medianhülle | Erreichte Phasengrenzen |',
            '| --- | --- | ---: | ---: | ---: | --- |']
    forms = load('MOD_01_BOSS_FORMS.json')
    for sector, boss in ((13, 'Armadillo'), (14, 'Mantis')):
        for build in BUILDS:
            rows = [r for r in forms if r['sector'] == sector and r['build'] == build]
            phases = sorted(set(p for r in rows for p in r['depletion_phases']))
            out.append(f"| {boss} | {build} | {sum(r['win'] for r in rows)}/{len(rows)} | "
                       f"{fmt(median(r['seconds'] for r in rows))} s | "
                       f"{fmt(median(r['hull_pct'] for r in rows))} % | {', '.join(map(str, phases)) or 'keine'} |")
    out += ['', '## Tatsächlich ausgelöste Fähigkeiten', '',
            '| Build | Ereignisse und Wirkungen in allen Abschnitten |', '| --- | --- |']
    for build in BUILDS:
        count = Counter()
        for r in chains:
            if r['build'] != build:
                continue
            count.update({k: v for k, v in r['metrics'].items() if k.startswith('activate_') or k == 'healing'})
            for runtime, values in r['runtimes'].items():
                for k, v in values.items():
                    if k in ('sync_salvos', 'strike_triggers', 'intercepts', 'discharges', 'shield_activations',
                             'rescues', 'marks', 'dodges', 'interruptions', 'spend_activations', 'bonus_cores',
                             'cadence_salvos', 'critical_salvos', 'successful_salvos', 'arsenal_splash_damage',
                             'arsenal_pierce_damage', 'dodge_activations', 'chain_triggers', 'superiority_triggers',
                             'cascade_triggers', 'pulse_units', 'pulse_damage', 'actual', 'precision_blocks') or k.startswith('casts_'):
                        count[runtime + '.' + k] += v
        out.append(f"| {build} | " + ', '.join(f'{k}={fmt(v)}' for k, v in sorted(count.items()) if v) + ' |')
    out += ['', '## Feste Druckvarianten für späte Wellen', '',
            'Die Varianten verändern nur die Probe. Für t=max(0,(w−150)/100) werden H und Hb durch '
            '1+a·t, D und Db durch 1+b·t geteilt. V1 nutzt a=0,07 und b=0,17, V2 a=0,15 und b=0,45. '
            'Beide bleiben unbegrenzt steigend. Verglichen werden R9/W500 einzeln sowie W491–510 am Stück. '
            'Einzelsiege zählen über sechs Typen und zwei Seeds, die Kette umfasst zwei Seeds.', '',
            '| Build | Basis Siege / 12 | V1 / 12 | V2 / 12 | Basis Kettensiege | V1 Kettensiege | V2 Kettensiege |',
            '| --- | ---: | ---: | ---: | --- | --- | --- |']
    pressures = [load(f'MOD_01_PRESSURE_V{i}.json') for i in (1, 2)]
    for build in BUILDS:
        singles = [sum(r['win'] for r in group if r['gear'] == 'r9' and r['build'] == build
                       and r.get('wave') == 500) for group in [probes, *pressures]]
        sequences = [[sum(w['result'] == 'win' for w in r['waves']) for r in group
                      if r['gear'] == 'r9' and r['build'] == build and r.get('start') == 491]
                     for group in [chains, *pressures]]
        out.append(f"| {build} | " + ' | '.join(map(str, singles)) + ' | ' +
                   ' | '.join('/'.join(map(str, sorted(seq))) for seq in sequences) + ' |')
    out += ['', 'Die Kettenspalten zeigen die beiden erreichten Siegzahlen, jeweils höchstens 20. '
            'Die Varianten wurden zur Eingrenzung des Drucks geprüft. Ihre Freigabe und die '
            'Bewertung mit manueller Steuerung stehen aus.', '',
            '### V3 und V4 mit zusätzlicher fester Bosskorrektur', '',
            'Beide nutzen die normalen Faktoren von V2 und teilen zusätzlich Hb durch 1+a·t und '
            'Db durch 1+0,60t. V3 verwendet a=0,12, V4 a=0,35. Geprüft wurden isolierte Bosse '
            'und fortgesetzte Abschnitte bei R9. Die anderen Wellentypen entsprechen rechnerisch V2 '
            'und wurden nicht erneut einzeln gemessen.', '',
            '| Build | V2 Boss / 2 | V3 Boss / 2 | V4 Boss / 2 | V2 Kettensiege | V3 Kettensiege | V4 Kettensiege |',
            '| --- | ---: | ---: | ---: | --- | --- | --- |']
    v3, v4 = (load(f'MOD_01_PRESSURE_V{i}.json') for i in (3, 4))
    for build in BUILDS:
        groups = [pressures[1], v3, v4]
        bosses = [sum(r['win'] for r in group if not r['chain'] and r['build'] == build
                      and r.get('type') == 'boss') for group in groups]
        sequences = [[sum(w['result'] == 'win' for w in r['waves']) for r in group
                      if r['chain'] and r['build'] == build] for group in groups]
        out.append(f"| {build} | " + ' | '.join(map(str, bosses)) + ' | ' +
                   ' | '.join('/'.join(map(str, sorted(seq))) for seq in sequences) + ' |')
    out += ['', '### Einordnung V4', '',
            tradeoffs([r for r in v4 if r['chain']], 'r9', 491), '',
            'Die kürzeste Zeit je Sieg enthält auch den verlorenen Folgeversuch. '
            'Die Erträge werden nur an besiegten Bossprüfpunkten gesichert. '
            '17 von 44 isolierten Bossproben waren erfolgreich. Kein Abschnitt erreichte W510. '
            'Das ist ein Hinweis auf unterschiedliche Stärken und zugleich ein offener Druck- und '
            'Kontrollkonflikt. Ein belastbarer Nachweis für alle Builds und Wellentypen fehlt.']
    out += ['', '## Grenzen', '',
            'Die Probe nutzt feste Schiffposition, verkürzte Anflugwege und automatisierte Fähigkeiten. '
            'Gegnerauswahl und Startseeds sind identisch, kampfbedingte Zufallsverbräuche können danach abweichen. '
            'Die Eliteprobe verstärkt ausgewählte vorhandene Gegner um ×1,8 HP. Störung bedeutet '
            'hier Druck durch vorhandene Fernangriffe, kein erfundener Debuff. Die kurze Kette ist '
            'kein Lauf von W1 bis zum Startpunkt. Eine Obergrenze von 20 Testwellen zensiert die Reichweite. '
            'Die erreichte Welle ist Start plus Anzahl Siege minus eins, bei null Siegen wurde keine Welle abgeschlossen. '
            'Zwei Seeds erlauben keine belastbare Rangfolge oder Aussage über das tatsächliche Maximum. '
            'Siehe Rohdaten für Schadensquellen, Ressourcen und individuelle Laufzeitmetriken.', '',
            '## Reproduktion', '', '```powershell',
            'python -B tools/probe_mod01_build_diversity.py --workers 3',
            'python -B tools/probe_mod01_build_diversity.py --chain --waves 91 491 --out reports/MOD_01_BUILD_CHAINS.json --workers 3',
            'python -B tools/probe_mod01_boss_forms.py --workers 3',
            'python -B tools/probe_mod01_system_variants.py --workers 3',
            'foreach ($v in 1,2,3,4) { python -B tools/probe_mod01_pressure_variant.py --variant $v --workers 3 }',
            'python -B tools/summarize_mod01_builds.py', '```', '']
    (REPORTS/'MOD_01_BUILD_AUSWERTUNG.md').write_text('\n'.join(out), encoding='utf-8')


if __name__ == '__main__':
    main()
