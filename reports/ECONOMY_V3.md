# Wirtschaftsüberarbeitung und Progressionsbalancing

## Entscheidungsstand

Die hier beschriebenen Modelle sind Vorschläge. Der Spielcode, produktive Preise, Belohnungen, Dropchancen und Spielstände bleiben unverändert. Die numerischen Einzelwerte stehen in [der Bestandsaufnahme](ECON_INVENTORY.json), die Szenarien in [den Langzeitdaten](ECON_LONG_MODEL.jsonl) und [den Vergleichstabellen](ECON_V3_TABLES.md).

## Bestand und Quellen

| Ressource | Einnahme | Verwendung |
| --- | --- | --- |
| Credits | Aktive Abschüsse, Elite und Bosse, Aufgaben, Meilensteine, Expeditionen, Idle, Legacy-Duplikatentschädigung | Rümpfe, Außenmodule, Räume, Forschung, Fertigung, Reparaturzellen |
| Data Cores | Abschusswürfe, Spielerlevel, Aufgaben und Meilensteine, Idle, begrenzte Logistik-Boni, erstmalige riskante Expedition je Sektor | Rümpfe, Räume, Forschung, Fertigung, Beschwörungen, Reparaturzellen, Skill-Reset |
| Quantum | Aufgaben, Wochen- und Meilensteinbelohnungen | Bestehende Legacy-Skillkäufe und Resets gemäß Skillbaum |
| Spieler-EXP | Missionsabschluss, Aufgaben, Meilensteine | Spielerlevel und daran gebundene Freischaltungen |
| Champion-EXP und Shards | Das V2-Modell verwendet gemeinsame Missions-EXP, Beschwörungsitems, Volltreffer, Shard-Pakete und einmalige Meilensteine | Champion-Entwicklung gemäß dem noch nicht freigegebenen V2-Konzept |
| Geräte und Reparaturzellen | Forschung und Fertigungsrezepte beziehungsweise Reparaturzellenkauf | Ausrüstung, verbrauchbare Reparaturzellen und Umrüstungen |

Die Datenbank enthält sämtliche Listenpreise, Modulgrenzen, Voraussetzungen, täglichen und wöchentlichen Aufgaben sowie die Meilensteine. Sie wird mit [build_economy_inventory.py](../tools/build_economy_inventory.py) erzeugt. Die angegebenen Werftpreise sind unrabattierte Listenpreise. Der Pfad `minimum_hull_paths` berücksichtigt die festen Kanonenanforderungen und jeweils eine der zulässigen alternativen Modulanforderungen. Er minimiert die Summe der Modulpreise über die Rumpffolge und berücksichtigt die Rumpfgrenzen. Spielerlevel und Missionsnachweise müssen zusätzlich erreicht werden.

Die zwölf Rümpfe kosten zusammen 1.417.200 Credits und 14 Cores. Die acht Außenmodule besitzen insgesamt 124 kaufbare Stufen. Ihre regulären Käufe kosten keine Cores. Die volle Raumliste einschließlich Hangar kostet 2.103.950 Credits und 475 Cores. Forschung aller elf Technologien kostet 260.500 Credits und 112 Cores, je eine Fertigung weitere 49.300 Credits und 45 Cores. Dies sind Katalogsummen ohne Rabatte oder erneute Fertigungen. Geräte und Ausrüstung sind Bestandsobjekte, keine zusätzliche Währung. Eine Reparaturzelle kostet 320 Credits und einen Core.

Der tatsächliche Killpfad liegt in `pve_system.PvECombat._grant_kill_rewards`. Credits hängen von Gegnerbelohnung, Radar beziehungsweise Logistik und `BAL_CREDITS` ab. Beim Erstabschluss gibt es 30 % Core-Grundchance je Kill, bei normalen Wiederholungen 10 %. Wiederholte Elitebegegnungen haben 25 %,
wiederholte Bosse einen garantierten Core. Die zusätzliche Chance aus dem
Radar kommt getrennt hinzu. Radar fügt pro Kill 2 % je zusätzlicher Radarstufe hinzu. Die vorhandene Logistik kann über L4 begrenzt zusätzliche Cores erzeugen. Die Missions-EXP ergeben sich aus `campaign_xp` und dem Wiederholungsfaktor 0,4. Aufgaben und Meilensteine buchen eigene Belohnungen. Expeditionen verwenden `expedition_system.reward_base` und die Routengefahr für Credits. Ein riskanter Fund vergibt je Sektor einmal einen Core. Die Modellläufe enthalten keine optionalen Expeditionen.

| Außenmodul | Stufen 1 bis Maximum, Credits ohne Rabatt |
| --- | ---: |
| Kanone | 1.046.331 |
| Antrieb | 1.255.711 |
| Schild | 1.744.044 |
| Panzerung | 7.846.165 |
| Reaktor | 1.255.711 |
| Hangar | 1.395.236 |
| Radar | 837.141 |
| Reparatur | 1.116.189 |

Die Panzerung reicht bis 27, die anderen Module bis 15. Die günstigsten kumulierten Pfade benötigen bei R3 mindestens 1.915 Credits einschließlich Module, bei R8 76.376 und bei R10 248.716. Diese theoretischen Mindestkosten lassen optionale Käufe und Rabatte aus. Sie garantieren keine kampftaugliche Ausrüstung.

## Überprüfung der Ausgangsbeobachtungen

Die früheren neun 30-Hz-PvE-Läufe aus [CHM08](CHM08_V2_ABSCHLUSSPRUEFUNG.md) erreichten R8 an Tag 3–4 und R10 an Tag 6–8 bei 60 Minuten pro Tag. Dort blieben nach den tatsächlich getätigten Käufen 3.324–4.254 Cores übrig. Rund 93 % ungenutzt beschreibt die Größenordnung dieses Versuchs ohne Beschwörungen. Es ist kein allgemeiner Wert für alle Kaufstrategien. Die Cores fließen hauptsächlich aus Abschüssen. Räume und Forschung sind bereits bedeutende, optionale Konkurrenten.

Die alte Annahme eines sofortigen Offline-Ertrags trifft auf den aktuellen Code nicht zu. `idle_economy.advance` verwendet zwei Stunden Anlaufzeit, höchstens acht vergütete Stunden und fünf Cores pro gemeinsamem 24-Stunden-Fenster. Nur der Beginn aktiven Spiels setzt die Anlaufzeit zurück. Live-Idle und Offline teilen dieselbe persistente Abrechnung. Die Credit-Auszahlung verwendet 0,20, eine gestaffelte Zeitgewichtung und eine Obergrenze. Mehrfaches Abmelden eröffnet kein neues Budget. Ein 48-Stunden-Zeitraum kann zwei Fenster umfassen.

Die Formel je vergütetem Abschnitt lautet `nominal × 0,22 × power × (1 + idle_pct) × 0,45 × 0,55 × taper_seconds × 0,20 × credit_rate_multiplier`. Die Auszahlung wird auf den verbleibenden Credit-Deckel begrenzt und ganzzahlig gebucht. Der Deckel nutzt `cap_nominal × 18 × 45 × min(3, max(1, power)) × 0,45 × (1 + credit_pct) × 0,20`. Die Zeitgewichtung beträgt 55 % in der ersten Stunde, 30 % in Stunde 2–3 und 15 % in Stunde 4–8. Cores entstehen aus `paid_seconds × 0,22 × power / 200` mit Bruchteilsübertrag und gemeinsamem Limit 5. `power` ist die begrenzte Wurzel des Schadensfaktors. Der nominelle Gegnerwert stammt aus dem zulässigen normalen Sektorpool
und hängt auch von der Schiffsstufe ab. In main.py werden der Fortschritt,
NG+, der Schadensbonus und die ausgerüsteten Championwerte berücksichtigt.
Das Produktionsraum-Ranking erhöht die Reparaturzellen-Kapazität um zwei
je Rang. Forschung und Fertigung eröffnen Ausrüstung und Kostenpfade.
Sie liefern im aktuellen Idle-Pfad keinen pauschalen Produktionsmultiplikator.
Für den Wurzelfaktor gelten Exponent 0,5 und Obergrenze 3,0.

Beispiel für einen durchgehenden Zeitraum bei S1/8, R1 und `power=1` ohne Boni. Zellen zeigen Credits und Cores. Bei 48 Stunden wird ein zweites Fenster abgerechnet.

| Abwesenheit | Heute | Kurzvariante | Langvariante |
| --- | ---: | ---: | ---: |
| 1 h | 0 / 0 | 0 / 0 | 0 / 0 |
| 4 h | 1.033 / 5 | 2.445 / 3 | 501 / 3 |
| 8 h | 1.944 / 5 | 2.764 / 3 | 1.321 / 5 |
| 12 h | 2.309 / 5 | 2.764 / 3 | 1.731 / 5 |
| 24 h | 2.309 / 5 | 2.764 / 3 | 1.731 / 5 |
| 48 h | 4.618 / 10 | 5.528 / 6 | 3.462 / 10 |

Die Kurzvariante testet 1 Stunde Anlauf, 4 vergütete Stunden, 3 Cores und Credit-Faktor 0,35. Die Langvariante testet 3 Stunden Anlauf, 8 vergütete Stunden, 5 Cores und Faktor 0,15. Beide sind eigenständige Alternativen, keine beschlossenen Regeln. Für S1/8 reichen die heutigen 2.309 Credits beispielsweise für sechs unterschiedliche Stufe-2-Module ohne Rabatt für zusammen 2.003 Credits. Voraussetzung sind die jeweiligen Freischaltungen. Das bestätigt die mögliche Zahl günstiger Frühkäufe. Bei S10/8 ergeben 24 Stunden 16.685 Credits und 5 Cores, bei S15/8 38.199 Credits und 5 Cores.

## Varianten

Alle Zahlen sind Listenwerte vor bestehenden Rabatten. Zusätzliche Rumpf-Cores kommen auf die bisherigen Voraussetzungen hinzu. Außenmodule behalten ihre Preise und benötigen weiterhin keine Cores. Die Werte sind ausschließlich im isolierten Prüfwerkzeug aktiv.

| Regel | A Einnahmen | B Ausgaben | C kombiniert |
| --- | --- | --- | --- |
| Kampf-Credits | ×0,60, Wiederholung zusätzlich ×0,80 | unverändert | ×0,85, Wiederholung zusätzlich ×0,80 |
| Aufgaben- und Meilenstein-Credits | ×0,80 | unverändert | unverändert |
| Aktive Core-Drops | ×0,08 | unverändert | ×0,12 |
| Idle-Credit-Faktor | 0,15 | 0,20 | 0,17 |
| Rumpfpreise und Core-Bedarf | unverändert | stärker erhöht | gezielt erhöht |

Das Modell dünnt aktive Core-Einnahmen über einen Bruchteilszähler aus. Für eine spätere Umsetzung wäre eine echte unabhängige Drop-Wahrscheinlichkeit separat zu spezifizieren. Insbesondere würde eine einheitliche Ausdünnung auch garantierte Wiederholungs-Boss-Cores betreffen. Das ist ein erheblicher Nachteil und vor Freigabe gesondert zu entscheiden. Fortschritts- und Quest-Cores bleiben erhalten.

| Zielrumpf | Heute Credits | B Credits | C Credits | Heute Cores | B Cores | C Cores |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R2 | 300 | 300 | 300 | 0 | 0 | 0 |
| R3 | 1.200 | 2.400 | 2.000 | 0 | 0 | 0 |
| R4 | 2.500 | 5.500 | 4.500 | 0 | 1 | 0 |
| R5 | 5.200 | 12.000 | 10.000 | 0 | 2 | 1 |
| R6 | 9.500 | 25.000 | 21.000 | 1 | 4 | 3 |
| R7 | 15.500 | 48.000 | 40.000 | 1 | 5 | 4 |
| R8 | 26.000 | 90.000 | 75.000 | 1 | 7 | 6 |
| R9 | 42.000 | 170.000 | 140.000 | 2 | 11 | 9 |
| R10 | 65.000 | 300.000 | 250.000 | 2 | 14 | 12 |
| R11 | 350.000 | 650.000 | 550.000 | 3 | 21 | 18 |
| R12 | 900.000 | 1.300.000 | 1.100.000 | 4 | 29 | 24 |

Die Katalogsummen der Rümpfe betragen in B 2.603.200 Credits und 94 Cores, in C 2.192.800 Credits und 77 Cores. Der Kostenanstieg entsteht an echten Ausbaukäufen. Es gibt keine zusätzlichen Tageslimits für Beschwörungen und keine Pflicht, einen festen Budgetanteil zu investieren.

## Vergleichsverfahren

Die [30-Hz-PvE-Piloten](ECON_PVE_PILOT.json) verwenden echte Kampfupdates und die vorhandenen Kaufprüfungen in temporären Profilen. Sie vergleichen die vier Modelle mit drei Seeds, ausgewogener Ausrüstung und 60 Minuten Spielzeit. Die zusätzlichen 14-Tage-Piloten vergleichen den Iststand und die Kandidaten C und C2. Die Piloten verwenden die üblichen automatisierten Kampfaktionen des vorhandenen Werkzeugs und bilden kein menschliches Spielverhalten ab.

Das [Langzeitmodell](../tools/economy_progression_model.py) verwendet dieselben echten Kauftransaktionen, Raum- und Forschungsregeln, Aufgaben und Idle-Abrechnung. Die Kämpfe werden aus den archivierten 10-Hz-PvE-Stichproben je Mission angenähert. Zeiten werden anhand von Kanone, Antrieb, Rumpf und NG+ angepasst. Ein erfolgreicher Referenzkampf liefert die Beutevorlage. Ausfallrisiko und Anpassung sind Modellannahmen und keine erneut gemessenen Kampfresultate. Nexus-Ränge bleiben im Langzeitmodell ungekauft, um alle Varianten auf derselben Basis zu vergleichen. Zusätzliche manuelle Systeme, Expeditionen und die Wirkung neuer Championboni auf den Kampf fehlen. Dadurch sind insbesondere spätes Einkommen und Siegzeiten unsicher.

Das Raster umfasst vier Wirtschaftsmodelle, 30/60/120 aktive Minuten, drei Kaufprioritäten für Module, drei Seeds, vier Offline-Muster und drei Investitionsstrategien. `none` ignoriert passive Auszahlung, `short` berücksichtigt vier Stunden pro Tag, `split` teilt die Abwesenheit auf zwei Sitzungen mit erneutem aktivem Start, `daily` rechnet die gesamte Abwesenheit ab. Das Ignorieren von Einnahmen ist eine Vergleichsannahme. Die Kaufstrategien bevorzugen Schiffe, Beschwörungen oder halten beim ausgewogenen Kauf einen kleinen frei gewählten Puffer für den nächsten Rumpf. Diese Regeln sind Spielerentscheidungen und keine Kaufbeschränkungen.

Die Champion-Rechnung verwendet die vorgeschlagene V2-Verteilung B mit 4/36 Cores, 5 % epischen und 1 % legendären Volltreffern, fester legendärer Garantie bei jedem 70. Zug und 30 Shards je Volltreffer. Die Shard-Pakete und einmaligen Meilensteine folgen CHM08. Die aktuell produktive Beschwörung hat andere Regeln. Die V2-Rechnung teilt Missions-EXP durch fünf und nutzt die bisherige vorgeschlagene EXP-Tabelle. Das Team besteht aus Lunara als Kapitän sowie Kuroi, Nova, Lyra und Ingenieur. Der nicht eingesetzte Solaris wird als einzelne Identität mitgeführt. Die zeitliche Auflösung beträgt einen Kalendertag.

## Reproduktion

```powershell
python -B tools/build_economy_inventory.py
python -B tools/economy_progression_review.py --workers 4 --days 1
python -B tools/economy_progression_review.py --modes C --days 14 --workers 3 --out reports/ECON_PVE_C_14D.json
python -B tools/economy_progression_review.py --modes current --days 14 --workers 3 --out reports/ECON_PVE_CURRENT_14D.json
python -B tools/economy_progression_review.py --modes C2 --days 14 --workers 3 --out reports/ECON_PVE_C2_14D.json
python -B tools/economy_progression_model.py --workers 8
python -B tools/economy_progression_model.py --modes C2 --strategies balanced --seeds 1901 1902 1903 --minutes 60 --offline daily --investments balanced --workers 3 --out reports/ECON_C2_MODEL.jsonl
python -B tools/summarize_economy_review.py
python -B tools/economy_champion_mc.py --trials 200
python -B -m unittest discover -s tests -p test_economy_progression_review.py -v
```

Die Langzeitdatei enthält pro Szenario die Prüftage 1, 3, 7, 14, 21, 30, 45 und 60 mit Kontoständen, Quellen, Ausgaben, Modulen, Räumen, Forschung und Championstand. Die Zusammenfassung prüft die Währungsbilanzen jedes Prüfpunkts. Zeitwerte außerhalb des Horizonts werden als größer als 60 Tage ausgewiesen.

## 30-Hz-Piloten und gezielte Nachprüfung

Die folgenden Werte stammen aus automatisierten, isolierten PvE-Kämpfen mit
ausgewogener Modulauswahl und 60 Minuten pro Tag. Tag 1 beginnt bei Zeit 0.
Die Bots verwenden die vorhandene Kaufstrategie und kämpfen nach Verlusten
gegebenenfalls auf bereits abgeschlossenen Missionen. Die Versuche reichen
über den ersten Kampagnenabschluss hinaus in NG+. R10 ist bis Tag 14 in
keinem der C- oder C2-Piloten gekauft worden. Tag 1 ist der erste Spieltag, die Tabellenwerte verwenden den Tag des Kaufs.

| Modell | R8, drei Seeds | R9, drei Seeds | R10 | Erster Kampagnenabschluss |
| --- | --- | --- | --- | --- |
| Heute | Tag 4 / 4 / 3 | Tag 5 / 5 / 5 | Tag 7 / 6 / 7 | Tag 9 / 9 / 9 |
| C | Tag 7 / 7 / 7 | Tag 10 / 10 / 10 | bis Tag 14 nicht erreicht | Tag 14 / 13 / 14 |
| C2 | Tag 7 / 7 / 7 | Tag 10 / 10 / 10 | bis Tag 14 nicht erreicht | Tag 14 / 14 / 14 |

Die Einzelwerte stehen in [Ist-Pilot](ECON_PVE_CURRENT_14D.json), [C](ECON_PVE_C_14D.json) und [C2](ECON_PVE_C2_14D.json).

C2 ändert gegenüber C ausschließlich die Preise für R8 von 75.000 auf
85.000 und R10 von 250.000 auf 175.000 Credits. Die vollständige
C2-Rumpfpreisliste lautet R2–R12 in Reihenfolge
300 / 2.000 / 4.500 / 10.000 / 21.000 / 40.000 / 85.000 / 140.000 /
175.000 / 550.000 / 1.100.000 Credits. Das sind zusammen 2.127.800
Credits und 77 Cores ohne Module und Rabatte. Die Core-Gesamtkosten pro
Kauf entsprechen C. Die Einzelpreise sind nicht produktiv aktiviert.

Das [C2-Langzeitmodell](ECON_C2_MODEL.jsonl) erreicht R8 in allen drei
Seeds an Tag 7 und R10 an Tag 14. Die echten Kämpfe bestätigen bisher nur
R8. Im C2-Pilot waren am Ende 14.647–85.511 Credits und 415–442 Cores
vorhanden, nach 618–672 Siegen und 346–369 Niederlagen je Lauf. Die
Kaufstrategie investierte zuvor 1,52–1,64 Mio. Credits in Module.
Das Langzeitmodell kauft in anderen Abständen und verwendet angenäherte
Kampfzeiten. Die Differenz ist für eine Preisfreigabe relevant.

## Beschwörungen und Empfehlung

Die [Champion-Monte-Carlo-Tabelle](ECON_CHAMPION_MC.csv) verwendet 200
Zufallsläufe je Budgetverlauf, insgesamt 7.800 einschließlich C2. P10/Median/P90 beziehen
sich auf die modellierte Entwicklung, einschließlich Besitz, fünf Sternen
und Level 80. Die Zahl der verfügbaren Beschwörungen folgt den tatsächlichen
Ausgabenregeln der jeweiligen Modellstrategie. Es gibt keine feste
10-Prozent-Zuteilung. Die Zwischenwerte zwischen den Prüftagen werden
interpoliert. Die Verteilung B, die einmaligen Shard-Meilensteine und
gemeinsame EXP stammen aus dem vorgeschlagenen V2-Konzept.

| Modell, ausgewogene Investition | Ingenieur vollständig | Lunara vollständig | Team vollständig |
| --- | --- | --- | --- |
| Heute | 21 / 21 / 22 | 21 / 21 / 22 | 21 / 21 / 22 |
| A | 32 / 33 / 50 | 47 / >60 / >60 | >60 / >60 / >60 |
| B | 22 / 22 / 23 | 22 / 22 / 23 | 22 / 22 / 23 |
| C | 31 / 32 / 32 | 32 / 51 / >60 | 50 / 60 / >60 |
| C2 | 31 / 32 / 32 | 32 / 51 / >60 | 51 / 58 / >60 |

Die Zahlen sind Tage, keine gemessenen Champion-Kämpfe. C liegt für einen
einzelnen legendären Champion näher am Ziel von 45–60 Tagen, hat aber einen
breiten langen Rand. Epische und seltene Champions erreichen unter dieser
Strategie oft schon vor ihrem Ziel. Ein vollständiges Team ist deutlich
aufwendiger. Die Zielzeiten lassen sich ohne weitere Annahmen zur
Shard-Zuteilung und EXP-Vergabe nicht gleichzeitig als Garantie zusagen.

Empfohlen wird C als Grundlage für eine weitere Validierung, mit C2 als
gezieltem R10-Preiskandidaten. B lässt den hohen Core-Zufluss weitgehend
bestehen, A greift stark in Abschussbelohnungen ein. C erhöht echte
Konkurrenz um Cores und lässt die Missions- und Quest-Credits weitgehend
bestehen. Der aktive Kreditfaktor 0,85 und der Wiederholungsfaktor 0,80
ergeben zusammen 0,68. Der Idle-Faktor 0,17 liegt weiterhin deutlich
unter der aktiven Belohnung pro gleich langer Spielzeit. Im 60-Minuten-
Langzeitmodell mit täglicher Abwesenheit und ausgewogener Investition
beträgt der kumulierte Offline-Anteil heute 24,6 %, in A 34,2 %, in B
24,9 % und in C 29,3 %. Die genauen Quellensummen stehen in
[den Modelltabellen](ECON_V3_TABLES.md).

Vor einer Freigabe sollten R10 unter mehreren realen Kaufstrategien und
die garantierten Boss-Core-Drops separat geprüft werden. Die modellierte
Ausdünnung der Core-Drops ist als Erwartungswert mit Bruchteilsübertrag
implementiert und bildet die Streuung einzelner Würfe nicht ab. Sie
verändert im Modell auch garantierte wiederholte Boss-Drops. Eine
produktive Regel muss diese ausdrücklich behandeln. Ebenso können
Forschung, Reparaturen, optionale Expeditionen und Nexus-Ausgaben die
Beschwörungsbudgets verändern. Bestehende Guthaben und Käufe müssten
bei einer späteren Umsetzung unverändert bleiben. Eine neue
Preiskurve sollte ausschließlich zukünftige Käufe betreffen.

## Einfluss von Spielzeit und Offline-Nutzung

Die folgenden Modellwerte für C verwenden ausgewogenen Modul- und
Investitionsausbau. Zeitangaben sind P10/Median/P90 aus drei Seeds. Bei
ausbleibender Erreichung innerhalb von 60 Tagen steht >60. Die vollständige
Matrix einschließlich offensiver und defensiver Strategien steht in
[ECON_SCENARIO_SUMMARY.csv](ECON_SCENARIO_SUMMARY.csv).

| Aktive Minuten/Tag | Offline-Muster | R8 | R10 | Team vollständig |
| ---: | --- | --- | --- | --- |
| 30 | daily | 11/11/11 | 24/24/24 | >60/>60/>60 |
| 60 | none | 8/8/8 | 18/18/18 | 32/32/32 |
| 60 | short | 7/7/7 | 15/15/15 | 32/32/32 |
| 60 | split | 7/7/7 | 14/14/14 | 31/31/32 |
| 60 | daily | 7/7/7 | 14/14/14 | 31/31/32 |
| 120 | daily | 4/4/4 | 8/8/8 | 16/16/16 |

Die 30-Hz-Piloten vergleichen tatsächliche Kämpfe ohne Käufe von
Beschwörungen. Das Langzeitmodell rechnet die Beschwörungsentscheidungen
zusätzlich ein. Die 10-Hz-Archivvorlagen und ihre Zeitkorrekturen bilden
die Niederlagenhäufigkeit nicht verlässlich ab. Beispielsweise erreicht
der Iststand im Modell den ersten Kampagnenabschluss an Tag 3, in den
30-Hz-Piloten an Tag 9. Der Abstand begrenzt die Aussagekraft sämtlicher
Langzeitprognosen.

## Quellen und Umsetzungshinweise

- Aktive Abschüsse werden in
  [pve_system.py](../pve_system.py) in _grant_kill_rewards gebucht. Der
  Grundbetrag wird mit BAL_CREDITS = 0,45 und dem jeweiligen Kreditbonus
  verrechnet. Die Bonus- und Logistikpfade sind getrennt zu berücksichtigen.
  Die vorgeschlagenen Faktoren wirken im Prüfwerkzeug zusätzlich.
- Missions-EXP verwendet
  `(CAMPAIGN_XP_BASE + CAMPAIGN_XP_PER_STAGE × Stufe)` mit den
  Elite-/Bossfaktoren und bei Wiederholungen zusätzlich dem
  Wiederholungsfaktor. Tages- und Wochenaufgaben stehen in
  [rpg_config.py](../rpg_config.py), ihre Abrechnung in
  [quest_system.py](../quest_system.py).
- Die Kaufbedingungen und Preise stammen aus
  [upgrade_unlocks.py](../upgrade_unlocks.py),
  [economy_pricing.py](../economy_pricing.py) und
  [module_system.py](../module_system.py). Raum- und Forschungskataloge
  stehen im Inventarexport. Die Simulation verwendet deren Kaufprüfungen
  und berücksichtigt die Rumpffreigabe der Räume.
- [idle_economy.py](../idle_economy.py) führt die persistente Abrechnung
  aus. Die alternativen Offline-Regeln werden nur im Prüfwerkzeug gesetzt.
- Als nächste Entscheidung empfiehlt sich ein begrenzter Test, der
  garantierte Boss-Cores erhält und die übrigen Abschusschancen getrennt
  reduziert. Das kann das Budget erhöhen. Die hier ausgewiesenen Werte
  gelten für die tatsächlich getestete pauschale Ausdünnung.

65 relevante automatisierte Tests bestanden. Das Langzeitraster enthält
1.296 vollständige Szenarien mit geprüfter Credits-/Core-Bilanz je
Prüfpunkt. Die 30-Hz-Piloten und die Champion-Monte-Carlo-Läufe sind
getrennte Verfahren. Es wurden keine persönlichen Spielstände geladen.

Im 30-Hz-C2-Pilot betrug der Offline-Anteil an sämtlichen Credits
26,5–27,4 %. Die restlichen Credits kamen aus Kämpfen, Aufgaben und
Meilensteinen. Die Piloten sind keine Belege für eine verbindliche
R10-Frist. Die höhere Verlustzahl zeigt außerdem, wie stark die realen
Kampfzeiten und Wiederholungen die Wirtschaft beeinflussen.
