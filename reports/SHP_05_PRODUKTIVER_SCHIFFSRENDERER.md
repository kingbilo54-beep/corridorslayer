# SHP-05 – Produktiver mehrschichtiger Schiffsrenderer

## Ergebnis und Umfang

Der gemeinsame Renderer in **modular_ship_renderer.py** wird im laufenden Spiel für Kampf, Bosskampf, Idle, Testarena, Werft, Ausrüstungs- und Upgrade-Vorschau sowie die Schiffsansicht an der Brücke verwendet. Die Festungsansicht nutzt dieselbe Rumpfkomposition. Die bisherigen Lade- und Zeichenwege bleiben als Rückfall erhalten. Kaufregeln, Kampfwerte, Spielstände und Originalgrafiken bleiben unverändert.

Die technische und gerenderte Prüfung ist erfolgt. Eine manuelle Spielabnahme steht aus. SHP-06 für die weitergehenden Waffen- und Effektanimationen bleibt offen.

## Aufbau

- Die Rumpfmetadaten aus SHP-02 liefern Bildgrenzen und Montagepunkte. Kanonenmetadaten aus SHP-03 liefern Achse, Mündung und Feuerframes. SHP-04 liefert Antrieb, Düse und die achtteiligen Effekt-Sheets.
- Zeichnung in gemeinsamen Rumpfkoordinaten. Flamme und Glow liegen hinter dem Rumpf, danach folgen Rumpf, Aufnahmen, Antrieb und Kanone sowie die Vordergrundpanzerung mit den Aufnahmekanten. Die Masken verdecken die Befestigung.
- Der Renderer transformiert Anker und Mündungen gemeinsam mit Rumpfrotation, Zielwinkel und Maßstab. Der bestehende Schussablauf bestimmt den Schusszeitpunkt. Die Mündung folgt dem dargestellten Montagepunkt einschließlich Ausweichen und Rückstoß.
- Die fünf Motive decken jeweils drei numerische Stufen ab. Die Standardansicht gilt für R1–10, die späte Ansicht für R11–12. Die drei Antriebsprofile verwenden dieselben acht Frames mit 12 Bildern pro Simulationssekunde. Die Profilwerte ändern nur die Darstellung.
- Über den neuen Renderer werden vorhandene überhöhte Altprofile mit ihrer erworbenen Modulstufe dargestellt. Die grafische Motivwahl ist auf die vorhandenen fünf Motive begrenzt. Es erfolgt keine Herabstufung oder Änderung der Kaufregeln.
- Fehlende oder beschädigte Produktionsdateien werden protokolliert. Der bisherige Renderer übernimmt bei nicht verfügbaren modularen Kombinationen. Ist nur eine optimierte Laufzeitdatei defekt, wird zunächst das Produktionsoriginal versucht.

## Speicher und Laufzeit

Rohoberflächen und skalierte Oberflächen liegen in getrennten LRU-Caches mit 80 MiB beziehungsweise 96 MiB Obergrenze. Die Grenzen betreffen die erfassten Surface-Daten, nicht den gesamten Prozess. Metadaten und Pfadauflösung werden ebenfalls zwischengespeichert. Beim Kampagnenstart werden nur die ausgerüsteten Komponenten und ihre Animationsprofile vorbereitet. Kleine Ansichten nutzen die mobilen Antriebsexporte. Große Darstellungen können Originalauflösungen verwenden.

Für die Laufzeit wurden 56 technische PNG-Ableitungen erstellt, 36 zugeschnittene Rumpfebenen und 20 Kanonenbilder beziehungsweise Feuersheets. Sie liegen unter **ship_assets/runtime_v1/**. Das dortige Manifest enthält Quellpfade, SHA-256, Ausschnitt und Ausgabegröße. Die Produktionsdateien bleiben erhalten. Die Ableitungen reduzieren die Kosten beim Dekodieren und Skalieren, ohne neue Motive einzuführen. Reproduzierbar mit python -B tools/shp05_build_runtime_assets.py.

## Vergleichsmessung

Windows, Python 3.14.6, Pygame 2.5.8, SDL-Dummy, 960 × 540. Der gleiche Messweg zeichnet zwölf Rümpfe in drei Durchläufen. Pro Ansicht und Rumpf werden zwölf Frames gezeichnet. Die leere Kampfansicht isoliert den Renderpfad. Die Messung enthält erste Cache-Misses. Angaben in Millisekunden.

| Messung | Vorher | Nachher |
| --- | ---: | ---: |
| Werft, Median / p95 | 0,981 / 3,329 | 1,104 / 2,384 |
| Kampf, Median / p95 | 0,447 / 2,955 | 0,702 / 1,927 |
| Rumpfwechsel, Median / p95 | 22,623 / 83,485 | 0,666 / 71,169 |
| Rumpfwechsel, Maximum | 103,513 | 78,653 |
| Prozess-Working-Set nach 3 Durchläufen | 891,1 MiB | 806,4 MiB |
| Private Bytes nach 3 Durchläufen | 1.259,0 MiB | 1.164,6 MiB |

Die Median-Zeichenzeit steigt bei beiden Ansichten leicht. Die p95-Werte und der Prozessspeicher liegen im gemessenen Ablauf niedriger. Das Working Set blieb im dritten Durchlauf annähernd konstant. Die Werte sind Prozessmessungen mit weiteren Spielressourcen und keine isolierte Summe der Schiffsdateien. Messdaten stehen in [before.json](../artifacts/SHP05/before.json) und [after.json](../artifacts/SHP05/after.json).

## Visuelle Prüfung

Die Bilder wurden mit dem integrierten Pygame-Zeichenpfad und temporären Profildaten erstellt. Die Vergleichsbilder zeigen dieselben Rumpfstufen vor und nach der Umstellung.

- [Werftvergleich](../artifacts/SHP05/visual/vergleich_werft.png) und [Kampfvergleich](../artifacts/SHP05/visual/vergleich_kampf.png)
- [Alle zwölf Rumpfstufen](../artifacts/SHP05/visual/alle_rumpfstaende.png)
- [Werft R8](../artifacts/SHP05/visual/werft_R08.png), [Bosskampf R12](../artifacts/SHP05/visual/kampf_R12_boss.png), [Feuern](../artifacts/SHP05/visual/kampf_R12_feuer.png)
- [Ausweichen](../artifacts/SHP05/visual/kampf_ausweichen.png), [Idle](../artifacts/SHP05/visual/idle_kampf.png), [Testarena](../artifacts/SHP05/visual/testarena.png)
- [Antriebsanimation aus dem Kampfrenderer](../artifacts/SHP05/visual/kampf_antrieb_12fps.gif)

Geprüft wurden Rumpfsilhouetten, Montage, Überdeckung, Feuerposition und Antriebsdarstellung. Die GIF-Vorschau verwendet die nächstmöglichen GIF-Zeitstufen. Die Laufzeit selbst verwendet Simulationszeit. Eine interaktive Sichtprüfung im laufenden Spiel bleibt offen.

## Dateien

- **modular_ship_renderer.py** für Komposition, Transformation, Cache und Rückfall.
- **main.py** für produktive Zeichenpfade, Montage- und Mündungspositionen sowie Werftvorschauen.
- **fortress_2d.py** für die gemeinsame Rumpfvorschau.
- **tests/test_modular_ship_renderer.py** und **tests/test_ship_hardpoints.py** für Regressionen.
- **tools/shp05_build_runtime_assets.py**, **tools/shp05_benchmark.py**, **tools/shp05_combat_benchmark.py**, **tools/shp05_visual_review.py**, **tools/shp05_validate_placements.py** und **tools/shp05_run_tests.py** für reproduzierbare Verarbeitung und Prüfung.
- **ship_assets/runtime_v1/** für Laufzeitableitungen und Manifest.
- **artifacts/SHP05/** für Messdaten, Testprotokolle und Vorschauen.
- **MASTER_ROADMAP.md** für den Bearbeitungsstand von SHP-05.

## Prüfung und offene Punkte

Die automatisierten Tests prüfen alle 2.700 Rumpf-, Kanonen- und Antriebsstufenkombinationen auf vorhandene Dateien, jeweils für Desktop und mobile Antriebe. Hinzu kommen gerenderte Stichproben, Schichtreihenfolge, Ankerrotation, Animation, Cache-Grenzen, beschädigte Dateien, Altprofile und unveränderte Kampf- und Kaufwerte.

Der separate Platzierungsabgleich rendert alle 2.700 Kombinationen in Kampfgröße mit mobilen Antrieben und prüft auf fehlende oder abgeschnittene Kompositionen. Er vergleicht 180 Rumpf-Kanonen-Paare und 180 Rumpf-Antriebs-Paare einschließlich mobiler Antriebe mit den SHP-03/04-Vorschauen. Die größte Abweichung beträgt 1,038 Vorschaupixel für Kanonen und 1,289 Rumpfpixel für mobile Antriebe. Von den 2.700 Kombinationen liegen 973 innerhalb beider Modulgrenzen. Die übrigen 1.727 werden für Altprofile ebenfalls gerendert. Die Toleranz beträgt 2 Pixel. Die Ergebnisse stehen in [placement_validation.json](../artifacts/SHP05/placement_validation.json).

Die vollständige Suite wurde mit zwei nach Testmodulen getrennten Prozessen ausgeführt. Ergebnis 688 von 688 Tests bestanden, keine Fehler, Auslassungen oder erwarteten Fehlschläge. Die Protokolle stehen in [worker_0.log](../artifacts/SHP05/worker_0.log) und [worker_1.log](../artifacts/SHP05/worker_1.log). Die Zusammenfassung steht in [suite_summary.json](../artifacts/SHP05/suite_summary.json). Beim ersten aufgeteilten Lauf fehlte ein klassenübergreifendes Testfixture. Die Aufteilung wurde korrigiert und die gesamte Suite wiederholt.

## Kampf-Messung

Je 240 simulierte Frames bei 60 Simulationsschritten pro Sekunde, Seed 1901, Rumpf 12. Die Gruppe erreicht zehn Gegner und vier Projektile, der Bossfall einen Boss und fünf Projektile. Gemessen wurden Update und tatsächliches Zeichnen im SDL-Dummy-Modus. Die warmen Werte beginnen nach 30 Frames. Die Hintergrund- und Schiffszeiten sind separat erfasste Teile der Zeichenzeit.

| Auflösung und Fall | Frame warm, Median / p95 | Schiff, Median / p95 | Hintergrund, Median / p95 | Working Set |
| --- | ---: | ---: | ---: | ---: |
| 960 × 540, Gruppe | 7,566 / 12,136 ms | 0,897 / 2,095 ms | 1,018 / 1,371 ms | 770,8 MiB |
| 960 × 540, Boss | 6,438 / 11,358 ms | 0,524 / 1,079 ms | 0,818 / 1,125 ms | 786,4 MiB |
| 1280 × 720, Gruppe | 5,548 / 8,699 ms | 0,592 / 1,357 ms | 1,101 / 1,688 ms | 1.430,6 MiB |
| 1280 × 720, Boss | 10,655 / 27,388 ms | 0,660 / 1,714 ms | 1,730 / 3,672 ms | 1.440,4 MiB |

Die Auflösungen liefen nacheinander im selben Prozess. Der Working-Set-Vergleich zwischen Auflösungen enthält deshalb weitere Spielressourcen. Die ersten Frames benötigten bis zu 443,294 ms. Ein separater Kaltstart mit Profiling zeigte vor allem das Laden von Gegnergrafiken, Schrift- und Soundinitialisierung. Der Schiffsrenderer wurde vor dem Kampf vorbereitet. Die Messung belegt noch keine durchgehend ruckelfreie Darstellung auf realer Hardware. Rohdaten stehen in [combat_benchmark.json](../artifacts/SHP05/combat_benchmark.json).
