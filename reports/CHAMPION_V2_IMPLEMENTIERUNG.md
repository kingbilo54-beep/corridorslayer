# Champion V2 – Implementierung und Prüfung

## Umfang

Sechs spielbare Identitäten, ein Kapitän und vier unterschiedliche Kampfplätze. Nur Lunara und Solaris können Kapitän sein. Der Kapitän darf nicht zugleich auf einem Kampfplatz sitzen. Fähigkeiten werden vor dem Kampf gewählt und im aktiven Kampf manuell ausgelöst. Außerhalb einer Aktivierung bleiben Körper unsichtbar. Wirtschaft V3, Bosswerte und Originalgrafiken blieben unverändert.

## Beschwörung

Die Tabelle gilt für normale Züge. Einzeln kosten sie 4, zehn Züge 36 Data Cores. Ein Volltreffer liefert 30 individuelle Shards zur manuellen Fusion oder zum Sternaufstieg. Jeder 70. Zug ersetzt die normale Ziehung durch eine legendäre Belohnung. Volltreffer und 30 Shards sind dabei gleich wahrscheinlich. Jede der drei legendären Identitäten hat je Zweig 1/6 Chance. Der Zähler läuft unabhängig von natürlichen Volltreffern weiter.

| Ergebnis | Gesamtchance | Verteilung je Identität |
| --- | ---: | --- |
| Seltener Volltreffer | 1 % | Ingenieur 1 % |
| Epischer Volltreffer | 5 % | Lyra, Nova je 2,5 % |
| Legendärer Volltreffer | 1 % | Kuroi, Lunara, Solaris je 0,3333… % |
| Seltene Shards | 28 % × 2 | Ingenieur 28 % |
| Epische Shards | 13 % × 2 | Lyra, Nova je 6,5 % |
| Legendäre Shards | 17,5 % × 4 | Kuroi, Lunara, Solaris je 5,8333… % |
| EXP-Item | 34,5 % × 240 EXP | Frei zuweisbar |

Summe 100 %. Gegenüber der Entscheidungsvorlage entfällt das Credit-Paket vollständig. Der garantierte Zug wird bei langfristigen Quoten mit 1/70 berücksichtigt, die normalen Chancen mit 69/70. Die erwarteten Shards je normalem Zug pro Identität betragen 0,86 für Ingenieur, 0,88 für Lyra und Nova sowie 0,3333… für jeden Legendären. Über vollständige 70er-Zyklen sind es rund 0,848, 0,867 und 0,471. Der erste Erwerb folgt im Modell im Median der Seltenheit. Glückliche frühe legendäre Ziehungen bleiben möglich.

## Entwicklung

Fusion und jeder Stern kosten je 30 individuelle Shards. Für Fusion und fünf Sterne sind insgesamt 180 Shards erforderlich. Die Levelgrenzen bei 0 bis 5 Sternen sind 40, 50, 60, 70, 75 und 80. Passive beginnen bei Stern 1, die zweiten und dritten Kapitänsfähigkeiten bei Stern 2 und 4. Alle übrigen Sterne skalieren die vorhandenen Fähigkeiten.

Jede abgeschlossene Kampagnenmission gibt jeder Identität ein Fünftel der Missions-EXP, auch vor der Fusion. Bruchteile werden bis zur nächsten Gutschrift aufbewahrt. Individuelle Items geben 240 EXP. Gespeicherte EXP bleiben an Sterngrenzen erhalten. Die kumulative Kurve interpoliert zwischen Level 1/10/20/30/40/50/60/70/75/80 mit 0/1955/6015/14219/19729/27062/33885/42655/47854/54868 EXP. Die Missionsformel bleibt 60 + 12 × Stufe, auf 5/10 × 1,5, auf 15 × 3, bei Wiederholung × 0,4 mit bestehender Rundung.

Einmalige Meilensteine bei 15/45/75/120/180 erstmals abgeschlossenen Missionen geben nach Auswahl R 10/10/10/10/10, E 2/2/2/2/2 oder L 1/1/1/11/11 Shards. Die Quittung ist profilbezogen und bleibt bei Wiederholung und NG+ erhalten.

## Fähigkeiten und Ereignisse

B ist der Kanonenbasiswert vor weiteren Boni × (1 + 0,006 × (Level−1)) × (1 + 0,08 × Sterne). Bei Level 80 und fünf Sternen beträgt der Skalierungsfaktor 2,0636. Die Zielabwehr wird im zentralen Schadenspfad einmal angewendet. Arsenal-, Krit-, Durchschlag- und Sprengspitzenboni wirken nicht auf Champion-Treffer.

| Champion | Fähigkeit und Grenzen | Abklingzeit nach Cast |
| --- | --- | --- |
| Ingenieur | Feldreparatur nach 2 s, 8 % Maximalhülle × (1 + 0,002 × (Level−1)) × (1 + 0,08 × Sterne), höchstens 16 %. Ab Stern 1 zusätzlich 2 % über 2 s nach erfolgreicher Heilung, interne Sperre 20 s. | 28 s |
| Lyra | Nach 2 s sechs Sekunden +8 bis +18 Krit-Prozentpunkte für die Hauptwaffe. Stern 1 gibt weitere 5 Punkte gegen fokussierte Ziele. | 24 s |
| Nova | Projektil bei 2,5625 s mit 3 B, gegen gewähltes Modul ab Stern 1 × 1,10. Treffer erst bei Kollisionskontakt. Körpersequenz 5 s. | 18 s |
| Kuroi | Drei Kontakte à 0,55 B und Abschluss 1,35 B bei 2,875/3,5/4,25/5,5 s. Bei isoliertem Ziel innerhalb 120 Einheiten Abschluss × 1,65. Ab Stern 1 geben vier Kontakte am selben Ziel +15 % auf die nächste Hauptsalve innerhalb von 3 s. | 18 s nach 8,333 s Sequenz |
| Lunara | Mondsichel: drei Projektile à 0,6 B. Eklipse ab Stern 2: 1,4 B auf höchstens drei Ziele, Radius 90, normale Gegner 20 % langsamer für 1,5 s. Mondfall ab Stern 4: vier Einschläge à 1,15 B, maximal zwei Ziele und zwei Treffer je Ziel, Radius 85. Ab Stern 1 verlangsamt ein eigener Treffer normale Gegner um 10 % für 1 s, Sperre 10 s. | 16 / 22 / 20 s |
| Solaris | Sonnenurteil: 2,8 B auf bis zu drei Ziele im Radius 100, ab Stern 1 × 1,10 bei mindestens zwei unterschiedlichen Zielen. Göttliche Strahlung ab Stern 2: drei Kontakte à 1 B bei freier Strahllinie. Himmelsarsenal ab Stern 4: sechs Speere à 1 B, maximal zwei je Ziel und drei Ziele im Radius 80, Module × 1,60. | 24 / 20 / 24 s |

Lunara erhöht als Kapitän die maximale Hülle um 12 %. Ein direkter Hauptwaffen- oder Drohnentreffer verlangsamt alle 10 s ein normales Ziel um 25 % für 3 s. Der erste positive direkte Boss-HP-Schaden je 20 s wird nach bestehendem Schutz um 20 % reduziert, höchstens um 4 % der Maximalhülle. Kein Schutz gegen kontinuierlichen Schaden. Solaris erhöht direkten Hauptwaffenschaden um × 1,12 und gibt alle 10 s einer Hauptsalve +25 Prozentpunkte. Kuroi und Solaris zusammen geben höchstens +40 Punkte. Keine zusätzlichen Salven bei Feuerpause.

Die Ereigniszeit wird auf der Simulationsuhr verarbeitet. Projektile prüfen die überstrichenen Körperkonturen, auch bei dazwischenstehenden Gegnern. Phasenwechsel, Tod und neue Mission bereinigen offene Effekte und Treffer. Die zentralen Schutz- und Heilpfade bleiben in Verwendung. Kommandant beeinflusst die Abklingzeit ohne die Castdauer zu verkürzen.

## Daten und Bedienung

[Regeln und Migration](../champion_v2.py), [Profilzugriff](../champion_v2_profile.py), [Kampf](../champion_combat_v2.py), [Darstellung](../champion_combat_v2_visuals.py) und [Oberfläche](../champion_ui_v2.py) verwenden bestehende Bildpakete. Sammlung, Details, Fähigkeitsauswahl, Fusion, Sterne, EXP-Items, Teamplätze, Meilensteine und Beschwörungswahrscheinlichkeiten sind erreichbar. Fünf Kampfaktionen liegen in einer eigenen HUD-Reihe.

Die Migration sichert den gesamten Slot vor dem Schreiben und prüft die Sicherung per SHA-256. Alte Besitzdaten bleiben als Snapshot erhalten. Belegte alte Level werden durch die kleinste nötige Sternzahl erhalten. Der relative Fortschritt zum nächsten Level wird auf die neue Kurve übertragen. Früher vergütete Duplikate erzeugen keine zweite Entschädigung. Unbekannte IDs, unklare alte EXP und unbekannte V2-Felder stoppen die Migration. Wiederholtes Laden eines V2-Profils gewährt nichts zusätzlich. Persönliche Spielstände wurden für die Tests nicht verwendet.

## Validierung

Das [Monte-Carlo-Modell](CHM_V2_IMPLEMENTATION_MODEL.json) verwendet neun vorhandene V3-Profile mit je 300 Läufen, insgesamt 2.700. Es projiziert das frei verfügbare Core-Budget, verwendet freiwillig 50 % für Zehnerpakete und schreibt nach Tag 60 die letzten sieben Tage fort. Die Einzelrechnung verwendet alle Meilensteine für die jeweilige Identität. Im Fünferteam zählt jeder Meilenstein nur einmal. Das sind Modellwerte, keine neuen Kampagnenläufe.

| Champion | Erhalt P10 / Median / P90 | Vollausbau P10 / Median / P90, Tage |
| --- | --- | --- |
| Ingenieur | 2 / 3 / 4 | 29 / 31 / 39 |
| Lyra | 4 / 7 / 18 | 30 / 35 / 55 |
| Nova | 4 / 7 / 17 | 30 / 35 / 55 |
| Kuroi | 5 / 8 / 12 | 40 / 60 / 84 |
| Lunara | 5 / 8 / 12 | 40 / 60 / 84 |
| Solaris | 5 / 8 / 12 | 39 / 60 / 84 |

Fünferteam P10/Median/P90 69/83/105 Tage. Epische und legendäre Medianwerte liegen an den Grenzen der vereinbarten Bereiche. Die Einzelwerte lassen sich mit einem gemeinsamen Budget nicht gleichzeitig erreichen. Reproduktion mit `python -B tools/champion_v2_implementation_model.py --trials 300`.

Der [PvE-Probelauf](CHM_V2_PVE_PROBE.json) verwendet den tatsächlichen Updatepfad mit deaktiviertem Hauptfeuer und deaktivierten Gegneraktionen zur isolierten Messung. Zehn Sekunden Simulationszeit, ein Ziel, Level 80 und fünf Sterne, 30 Hz. Ingenieur heilte rund 497 HP, Lyra setzte den Krit-Buff. Nova verursachte 148 Schaden, Kuroi 191, Lunara 87/69/112 und Solaris 138/147/98 in Reihenfolge ihrer Fähigkeiten. Ein Fünferteam traf ein ausgewähltes Spire-Walker-Modul achtmal für 350 Schaden. Bei 30/60/144 Hz waren Trefferzahl und Schaden gleich. Der erzwungene Phasenwechsel bereinigte offene Aktionen und erreichte Phase 2.

Die gemessene Python-Allokationsspitze lag bei rund 1,8 MiB. Native Pygame-Oberflächen sind darin nicht enthalten. Die Bildcache-Grenze beträgt 96 MiB. Die Messung erfolgte mit Tracing und parallel zur Testsuite. Sie ist keine Geräteleistungsprognose. Reproduktion mit `python -B tools/champion_v2_pve_probe.py`.

[Laufzeitaufnahmen](../artifacts/CHM_V2/) zeigen Sammlung, Details, Beschwörung, Kampf-HUD und Sequenzen aller sechs Champions. Reproduktion mit `python -B tools/render_champion_v2.py`. Die Posen und Kontakte wurden anhand der vorhandenen Clips und der Aufnahmen geprüft. Die abschließende manuelle Sichtabnahme im bewegten Spiel und auf Mobilgeräten bleibt offen.

## Regression

Die vollständige Testsuite lief mit isoliertem Datenverzeichnis und SDL-Dummy-Treibern. Ergebnis `947/947` bestanden in 412,640 Sekunden. Erwartete Fehlermeldungen aus Negativtests betreffen absichtlich ungültige Spielstände.
