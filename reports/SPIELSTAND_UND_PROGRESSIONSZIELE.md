# Spielstandvergleich und Progressionsziele

> Die Aussagen zu früheren Laufzeitpfaden und Migrationen sind historisch. Den aktuellen Stand dokumentiert die [Versionsbereinigung](SPIELSTAND_VERSIONSBEREINIGUNG.md).

Entscheidungsvorlage für NG+0. Produktive Preise, Spielstände und Migrationen bleiben unverändert. Die frühere [Bestandsaufnahme](SPIELSTANDVERSIONEN_UND_UPGRADE_OEKONOMIE.md) bleibt als historischer Vergleich erhalten.

## Tatsächliche Slots

Die beiden vorhandenen Slot-Verzeichnisse wurden nur gelesen und für jede Ausführung in ein neues temporäres Datenverzeichnis kopiert. Vor und nach der Prüfung waren sämtliche Quelldateien bytegleich. Die Prüfung umfasst die Reihenfolgen 1→2→1 und 2→1→2 sowie jeweils einen neuen Python-Prozess für Slot 1 und 2. Ein weiterer Kontrolllauf verwendet identische Moduldaten bei unterschiedlichen Legacy-Skilldateien.

| Merkmal | Slot 1 | Slot 2 |
|---|---|---|
| Anzeige / aktiver Code | LANDSCAPE EDITION v8.7 / Nexus v2 | LANDSCAPE EDITION v8.7 / Nexus v2 |
| Schema / Herkunft / RPG | 2 / legacy / 2 | 2 / legacy / 2 |
| Spielerlevel / Rumpf / NG+ | 50 / 12 / 13 | 21 / 5 / 0 |
| Kampagnenstand | Sektor 16 als Abschlussmarker, 225 Missionen, 15 Sektoren abgeschlossen | Sektor 4, 45 Missionen, 3 Sektoren abgeschlossen |
| Credits / Cores / Quantum | 94.243 / 1.140 / 65 | 9.052 / 177 / 27 |
| Kanone / Antrieb / Schild / Panzerung | 15 / 13 / 13 / 8 | 6 / 6 / 5 / 2 |
| Reaktor / Hangar / Radar / Reparatur | 10 / 11 / 9 / 12 | 1 / 5 / 1 / 1 |
| Nexus | A1:3, A2:3, A3:3, A4:2, A5:2, A6:2, A7:1, A8:1, A10:1; L1:3, L2:3, L3:3, L4:2, L5:2, L6:2, L7–L10:1 | A1:3, A2:2, A4:2 |
| Freie SP | 10 | 26 |
| Räume | Kommando 3, Labor 3, Produktion 3; übrige Raumränge 0 | Raumränge 0, Interior noch gesperrt |
| Aktive Ausrüstung | Standardwaffe, keine Munition/Extras, keine Kampfchampions | Standardwaffe, keine Munition/Extras, keine Kampfchampions |
| Schiffsgrafik | Kanonenmotiv 5, späte Ansicht; A13 | Kanonenmotiv 2, Standardansicht; A06 |

Slot 1 hat zusätzlich alte Ränge `waffen_dmg:5`, `waffen_salve:2`, `waffen_rate:5`, `spez_adrenalin:3`, `vert_nano:1` in der Legacy-Datei. Slot 2 hat dort keine Ränge. Beide aktiven Profile verwenden ausschließlich ihre v2-Ränge. Die Herkunft `legacy` ist kein Laufzeitumschalter.

Die aktive Auswahl erfolgt in [`Game._activate_slot_locked`](../main.py) über `skilltree_state`. Ein gültiger Zustand aktiviert v2, ein fehlender Schlüssel führt noch zum Legacy-Pfad. `_sync_modules_to_combat` baut die wirksamen Boni aus Profil, Rumpf, Modulen und Champions auf. Die Legacy-Datei wird beim v2-Pfad auf Lesbarkeit geprüft, ihre Werte fließen nicht in die Kampfstatistik ein. `schema_version` und `progression_version` beschreiben Datenformate. Die sichtbare Versionszeichenfolge ist eine Konstante des laufenden Programms. Es gibt keinen gespeicherten zweiten Programmstand oder `feature_flags`-Block in diesen beiden Dateien.

### Reproduzierbarer Kampf und Zustandswechsel

Der reguläre Startpfad wurde auf Kopien für S12/15 mit Seed 1901, 30 Hz, gleichem stationären Schiffszentrum und gleicher Feuerführung bis zum Ende oder 15 Sekunden ausgeführt. Es wurden keine aktiven Fähigkeiten ausgelöst. Die Tabellenwerte sind automatisierte Messungen. Der Grafikpfad wurde auf vorhandene Dateien geprüft, die aufwendige Bildvorbereitung und Intro-Videos wurden für diese Diagnose übersprungen.

| Messung | Slot 1 | Slot 2 |
|---|---:|---:|
| Maximale Hülle | 49.496,736 | 2.191,24 |
| Hauptkanone vor Gegnerabwehr | 98.266,35 | 202,07 |
| Schussintervall | 0,3123 s | 0,4571 s |
| Theoretischer Gesamt-DPS | 698.098,87 | 844,86 |
| Gegner-HP S12/15 bei NG+0 | 71.524,7 | 71.524,7 |
| Tatsächlicher Schaden im Test bei NG+0 | 88.439 Kanone | 614 Kanone, 104 Drohnen |
| Ergebnis bei NG+0 | Sieg nach 14,1 s | nach 15 s offen |
| Natives NG+ | 13, Gegner-HP 117.720,1 | 0, Gegner-HP 71.524,7 |

Beide Gegnerwerte stammen aus derselben Begegnung. Der Gegner hat im Test 10 % Panzerung. Die angegebene Schadenssumme umfasst alle getroffenen Gegner der Mission. Slot 1 gewann auch auf NG+13 in 14,1 s. Bei gleicher NG+-Stufe bleiben die Unterschiede durch Rumpf, Kanone und Nexus bestehen. Die Gegenprobe mit identischen Moduldaten und abweichender Legacy-Datei sowie alle Wechsel- und Neustartvergleiche ergaben keine Abweichung der erfassten Laufzeitwerte. Beim Aktivieren werden Kampfobjekte, RPG, Skillprofil und Idle-Cache neu gebunden.

### Zusätzlicher Ladefehler

Vor der Korrektur konnte eine beschädigte, für v2 ungenutzte Legacy-Skilldatei das Laden eines ansonsten gültigen v2-Slots verhindern. Das war mit einer künstlich beschädigten Kopie reproduzierbar. Die Prüfung der Legacy-Datei erfolgt jetzt nur noch für Legacy-Profile. Beschädigte aktive Moduldaten und erforderliche Legacy-Daten werden weiterhin abgewiesen. Die beiden tatsächlichen Slots hatten diesen Defekt nicht. Es wurden keine vorhandenen Profile umgeschrieben.

In Slot 1 sind Interior und Beschwörungskammer erreichbar, in Slot 2 bleibt der bisherige Menüzugang erhalten. Slot 1 verwendet eine gemischte Hangarflotte und die gespeicherten Befehle Scheinziel/Fokusfeuer, Slot 2 die Standardflotte. Beide verwenden Standardbewaffnung, keine Forschungsausrüstung und keine Kampfchampions. Es werden dieselben Programmregeln und jeweils die zum Profil passenden Grafiken geladen. Die Unterschiede bei Raumzugang und Modulfunktionen folgen Rumpf und erworbenen Rängen.

### Ursache und Migrationsvorschlag

Die nachgewiesenen Unterschiede entstehen hier durch den tatsächlichen Ausbau, NG+-Skalierung, Skillränge und die daraus folgenden Rabatte und Raumzugänge. Beispielsweise kostet das nächste Kanonenupgrade von Slot 2 10.371 Credits und benötigt R6, während bei Slot 1 die Kanone ausgebaut ist. Der nächste Rumpf von Slot 2 kostet 9.500 Credits und einen Core. Rumpf 12 besitzt keinen weiteren Rumpfkauf. Slot 1 hat durch L7 einen Modulrabatt und einen passiven Einkommensfaktor von 1,12. Die alte Skilldatei verursacht in diesen zwei Profilen keine zusätzlichen Kampfboni. Ein genereller Wechsel zwischen Legacy und v2 bleibt für andere Altprofile möglich. Ein konkreter Wechsel- oder Cachefehler wurde in den getesteten Kopien nicht nachgewiesen.

Für eine spätere Vereinheitlichung empfiehlt sich eine Vorschau je Slot mit vollständiger Sicherung, Prüfung von Profilidentität und Erstattungsbelegen sowie expliziter Freigabe. Bereits gültige v2-Profile bleiben unverändert. Alte Profile werden in einer atomaren Transaktion umgestellt, mit einmaliger Quittung und Rückrollmöglichkeit. Fortschritt, Wallet, Ausrüstung, Raumzustände, offene Berichte und Idle-Budget müssen erhalten bleiben. Unklare Preise oder Zuordnungen bleiben zur Entscheidung offen. Nach erfolgreicher Übernahme darf nur das aktuelle Regelwerk wirken. Diese Migration wurde hier nicht ausgeführt.

## Preis- und Einkommensvorschlag

Die vorgeschlagenen Rumpfpreise sind einmalige Listenpreise je Zielstufe. Die Freischaltbedingungen bleiben unverändert. [Alle Modulpreise](UPGRADE_PREISE_PROGRESSIONSVORSCHLAG.csv) enthalten Einzel- und kumulierte Preise ohne Rabatte. Die Rumpfpreise für R11 und R12 bleiben gleich.

| Ziel | Heute | Vorschlag | Mindestkosten heute¹ | Mindestkosten Vorschlag¹ |
|---|---:|---:|---:|---:|
| R2 | 300 | 300 | 526 | 481 |
| R3 | 1.200 | 16.000 | 1.915 | 16.632 |
| R4 | 2.500 | 26.000 | 5.335 | 43.368 |
| R5 | 5.200 | 39.000 | 11.912 | 83.470 |
| R6 | 9.500 | 56.000 | 23.724 | 141.319 |
| R7 | 15.500 | 82.000 | 41.197 | 224.897 |
| R8 | 26.000 | 125.000 | 76.376 | 357.240 |
| R9 | 42.000 | 230.000 | 142.576 | 606.600 |
| R10 | 65.000 | 340.000 | 248.716 | 979.512 |
| R11 | 350.000 | 350.000 | 787.549 | 1.480.578 |
| R12 | 900.000 | 900.000 | 2.158.465 | 2.757.311 |

¹ Summe aller vorangehenden Rümpfe und billigster zulässiger Modulwahl, ohne Rabatte und optionale Käufe. Pflichtmodule werden nur einmal gezählt. Spielerlevel, Missionen, Sektoren und Cores müssen zusätzlich erreicht werden. Berechnung in `minimum_cost` berücksichtigt die Rumpfgrenzen und die Wahlbedingungen jeder vorherigen Stufe.

Die kumulierten Rumpfkosten in Cores betragen für R2–R12 der Reihe nach 0, 0, 0, 0, 1, 2, 3, 5, 7, 10 und 14. Diese Werte und die Voraussetzungen bleiben im Vorschlag gleich.

Der Vorschlag setzt die Modullistenpreise auf `max(1, round(0,80 × bisheriger Listenpreis))`. Dadurch bleibt früher Modulaufbau finanzierbar, während für Rumpfkäufe länger gespart wird. R11 und R12 behalten ihre Rumpflistenpreise. Aktive Beute, Erstabschlüsse, Wiederholungen, Quests, Meilensteine, XP und Cores bleiben unverändert. Ebenso bleiben Idle-Faktoren, Zeitbudget und Obergrenzen unverändert. Die Einkommensfaktoren sind jeweils 1,0 relativ zum aktuellen System. `idle_economy.CREDIT_SCALE` bleibt 0,20. Damit bleibt die Finanzierung von Interior und Forschung erhalten. Rabatte werden nach den Listenpreisen durch die Werft berechnet.

### Simulationsaufbau

[`audit_progression_targets.py`](../tools/audit_progression_targets.py) nutzt den vorhandenen PvE-Messpfad mit 30 Hz, Seeds 1901–1903 und 60 aktiven Minuten pro Tag. Der gleiche Zeitplan, dieselben Begegnungsseeds und die gleiche automatische Abwehr gelten für beide Preisvarianten. Zwischen Kämpfen sind 12 Sekunden Bedienzeit angesetzt. Die fünf Kaufstrategien bevorzugen Kanone/Antrieb, Hangar/Reaktor, Schutz/Reparatur, ausgewogene Module oder zuerst den Rumpf mit anschließendem Mindestkampfausbau. Freischaltungen und Modulwahl werden über die echten Werftabfragen geprüft. Idle läuft über das persistente Budgetmodell, Quests und Meilensteine werden beansprucht. Nach einem verlorenen Kampf versucht das Werkzeug eine bereits abgeschlossene normale Mission zur Finanzierung. 600 Sekunden sind die technische Obergrenze eines Simulationskampfs. Ein Timeout zählt in den Zahlen als Niederlage.

Der Standardlauf investiert optional in Außenmodule. Ein gesonderter Innenraumlauf prüft zusätzlich ausgewählte Raumkäufe. Aktive Innenraum- und Championfähigkeiten werden im automatisierten Steuerungsmodell nicht bedient. Die Zeitwerte sind Simulationen und keine gemessenen menschlichen Spielzeiten. Die täglichen Grenzen sind Buchungszeitpunkte, keine neuen Spielregeln.

Reproduktion im Projektstamm mit `python -B tools/audit_save_runtime.py --save-root "$env:APPDATA\Corridor Slayer\saves"` für die Slotprüfung. Die Wirtschaftsläufe werden mit `python -B tools/audit_progression_targets.py --workers 8 --parallel-policies --modes current --strategies balanced offense drones defense hull --output artifacts/progression_targets` für den Iststand und mit `python -B tools/audit_progression_targets.py --workers 8 --parallel-policies --modes targets --strategies balanced offense drones defense hull --output artifacts/progression_final` für den Vorschlag erzeugt. `python -B tools/summarize_progression_targets.py --runs-csv reports/PROGRESSION_STRATEGIEN.csv --prices-csv reports/UPGRADE_PREISE_PROGRESSIONSVORSCHLAG.csv` fasst die Daten zusammen. Bei `--resume` dürfen nur Ergebnisse derselben Parameter weiterverwendet werden.

Die gezielten Tests für Slots, Vorschlag, Freischaltungen, Idle und Migration bestanden mit 42/42. Ein zusätzlicher Gesamttest wurde wegen hoher Speichernutzung vor Abschluss gestoppt. Drei separat geprüfte Champion-Asset-Tests schlagen wegen der lokal fehlenden Datei `champions/ingenieur/new_asset/metadata.json` fehl. Die bereits vorhandenen lokalen Asset-Löschungen wurden nicht verändert.

### Ergebnisse der 30-Hz-Vergleiche

Je Variante wurden fünf Strategien mit jeweils drei Seeds ausgeführt. Die Tabelle zeigt den Median bis zum ersten Kampagnenabschluss. Alle 30 Läufe erreichten den Abschluss. Die Wiederholungen und Niederlagen entstehen im automatisierten Modell durch erneute Versuche nach einem Farmgefecht. Diese Steuerung bildet gezielte manuelle Innenraum- und Championaktionen nicht ab.

| Strategie | Heute Minuten / Rumpf / Niederlagen | Vorschlag Minuten / Rumpf / Niederlagen |
|---|---:|---:|
| Offensiv | 269,4 / R9 / 74 | 458,9 / R9 / 195 |
| Drohnen | 302,8 / R9 / 94 | 498,4 / R9 / 210 |
| Defensiv | 313,9 / R9 / 87 | 533,0 / R9 / 210 |
| Ausgewogen | 289,2 / R9 / 81 | 541,1 / R9 / 220 |
| Rumpf zuerst | 230,4 / R10 / 47 | 601,8 / R10 / 230 |

| Rumpf | Zieltag | Heute Median | Vorschlag Median | Vorschlag Spannweite |
|---|---:|---:|---:|---:|
| R2 | 1 | 1 | 1 | 1–1 |
| R3 | 2 | 1 | 2 | 2–2 |
| R4 | 3 | 1 | 3 | 2–4 |
| R5 | 4 | 2 | 4 | 3–5 |
| R6 | 5 | 2 | 5 | 4–6 |
| R7 | 6 | 3 | 5 | 5–7 |
| R8 | 7 | 3 | 7 | 6–8 |
| R9 | 10 | 5 | 9 | 8–10 |
| R10 | 14 | 7 | 12 | 10–13 |

Die Mediane sind über alle 15 Strategieläufe gebildet. Bei ausgewogenem Ausbau lag R9 an Tag 9–10 und R10 an Tag 13. Rumpfpriorisierung erreicht R10 bereits an Tag 10. Das ist eine Folge der freien Investition und zeigt zugleich die Grenze eines einzelnen Preissatzes für alle Spielweisen. Die Werte für R7, R9 und R10 treffen die Zieltage im Median noch nicht genau.

| Strategie | Einnahmen heute / davon offline | Einnahmen Vorschlag / davon offline |
|---|---:|---:|
| Offensiv | 845.895 / 150.373 | 1.211.572 / 249.900 |
| Drohnen | 965.531 / 197.700 | 1.265.249 / 268.161 |
| Defensiv | 908.281 / 192.373 | 1.335.231 / 282.077 |
| Ausgewogen | 833.622 / 150.687 | 1.453.724 / 340.123 |
| Rumpf zuerst | 581.213 / 80.827 | 1.244.187 / 238.509 |

Die Beträge sind getrennte Mediane der bis zum ersten Kampagnenabschluss verbuchten Credits. [Einzelläufe](PROGRESSION_STRATEGIEN.csv) enthalten je Seed die Modulstände, Zieltage, Einnahmequellen, Ausgaben, Wiederholungen und Endguthaben. Die vollständigen Ereignisse liegen unter [Iststand](../artifacts/progression_targets/) und [Vorschlag](../artifacts/progression_final/). Ein gesonderter Innenraumlauf mit Seed 1901 kaufte ausgewogen zusätzlich Räume für 28.050 Credits und 14 Cores. Er erreichte R10 an Tag 14, der erste Abschluss erfolgte mit R9 nach 540,88 Minuten.

### Einordnung zur Freigabe

Die vorgeschlagenen Preise bremsen die frühe Kaufserie, alle untersuchten Strategien schließen mit R9 oder R10 ab. Der Abstand zu Tag 14 bleibt beim Median zwei Tage. Gleichzeitig steigen die simulierten Niederlagen und Wiederholungen deutlich. Die Simulation versucht nach jeder Niederlage eine bereits abgeschlossene normale Mission und danach erneut den Fortschritt. Die hohe Zahl ist ein Warnsignal für die aktuelle Steuerungs- und Kaufstrategie. Sie belegt keine notwendige Zahl menschlicher Wiederholungen. Die Kurve ist deshalb eine Entscheidungsvorlage und noch keine belastbare Freigabe für eine grindarme Progression. Vor Übernahme sollten die wiederholt scheiternden Begegnungen mit gezielterem Ausbau und aktiven Raumfähigkeiten geprüft werden.

Eine Vorvariante mit unveränderten Modulpreisen und niedrigeren Rumpfpreisen erreichte ausgewogen R10 an Tag 14, verursachte dabei im Median 234 Niederlagen. Die vorgeschlagene Variante senkt diesen Wert auf 220 und hält die Modulwahl günstiger. Die Vorvariante ist in [den Messdaten](../artifacts/progression_proposal/) dokumentiert.

### Unveränderte Freischaltungen

| Modul-Ziel | Spielerlevel | Missionen | Sektoren |
|---|---:|---:|---:|
| 2 | 1 | 1 | 0 |
| 3 | 2 | 4 | 0 |
| 4 | 3 | 6 | 0 |
| 5 | 4 | 7 | 0 |
| 6 | 5 | 9 | 0 |
| 7 | 7 | 12 | 0 |
| 8 | 9 | 20 | 1 |
| 9 | 11 | 35 | 2 |
| 10 | 13 | 50 | 3 |
| 11 | 16 | 65 | 4 |
| 12 | 19 | 90 | 6 |
| 13 | 23 | 110 | 7 |
| 14 | 27 | 135 | 9 |
| 15 | 32 | 160 | 10 |

Panzerung oberhalb 15 verwendet die Freischaltung von 15. Zusätzlich gilt die jeweilige Rumpfgrenze aus `HULL_MODULE_LIMITS`.

| Rumpf | Level / Missionen / Sektoren / Cores | Feste Module | Wahlmodule, mindestens eines |
|---|---|---|---|
| R2 | 2 / 3 / 0 / 0 | – | antrieb 2 / schild 2 / huelle 2 / reaktor 2 / hangar 2 / radar 2 / reparatur 2 |
| R3 | 4 / 6 / 0 / 0 | kanonen 2 | antrieb 2 / schild 2 / huelle 3 / reaktor 2 / hangar 2 / radar 2 / reparatur 2 |
| R4 | 6 / 9 / 0 / 0 | kanonen 3 | antrieb 3 / schild 3 / huelle 4 / reaktor 3 / hangar 3 / radar 3 / reparatur 3 |
| R5 | 9 / 17 / 1 / 0 | kanonen 4 | antrieb 4 / schild 4 / huelle 5 / reaktor 4 / hangar 4 / radar 4 / reparatur 4 |
| R6 | 12 / 45 / 3 / 1 | kanonen 5 | antrieb 5 / schild 5 / huelle 6 / reaktor 5 / hangar 4 / radar 5 / reparatur 5 |
| R7 | 15 / 60 / 4 / 1 | kanonen 5 | antrieb 6 / schild 6 / huelle 7 / reaktor 6 / hangar 5 / radar 6 / reparatur 6 |
| R8 | 18 / 75 / 5 / 1 | kanonen 6 | antrieb 7 / schild 7 / huelle 8 / reaktor 7 / hangar 6 / radar 7 / reparatur 7 |
| R9 | 21 / 90 / 6 / 2 | kanonen 7 | antrieb 8 / schild 8 / huelle 9 / reaktor 8 / hangar 7 / radar 8 / reparatur 8 |
| R10 | 24 / 110 / 7 / 2 | kanonen 8 | antrieb 9 / schild 9 / huelle 10 / reaktor 9 / hangar 8 / radar 9 / reparatur 9 |
| R11 | 27 / 130 / 8 / 3 | kanonen 10 | antrieb 11 / schild 11 / huelle 13 / reaktor 11 / hangar 10 / radar 11 / reparatur 11 |
| R12 | 30 / 150 / 10 / 4 | kanonen 12 | antrieb 13 / schild 13 / huelle 16 / reaktor 13 / hangar 12 / radar 13 / reparatur 13 |
