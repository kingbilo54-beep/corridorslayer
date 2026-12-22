# SHP-07 – Werftdarstellung

## Bestand und Änderungen

Die Werft verfügte bereits über die gemeinsame modulare Schiffskomposition und zentrale Kaufangebote. Der frühere Detailbereich zeigte die Bildvergleiche klein und ohne klare Kennzeichnung. Eine Vorschau konnte zudem bei aktivem Skilltree v2 gemeinsam genutzte Kampfzustände verändern. Für die Vergleichswerte wurde die vollständige Kampfsynchronisation bei jedem Zeichnen erneut ausgeführt.

- Die Außenansicht zeigt die ausgerüsteten Rumpf-, Kanonen- und Antriebsstufen. Für Rumpf, Kanone und Antrieb stehen beschriftete Bilder des aktuellen und nächsten Ausbaus mit gleichem Rumpfmaßstab bereit.
- Die Detailansicht zeigt die tatsächlichen Kampfwerte nebeneinander, ihre Änderung, Kosten, Guthaben und alle Kaufvoraussetzungen. Erfüllte und fehlende Voraussetzungen sind farblich unterscheidbar. Nicht sichtbare Module erhalten den Hinweis, dass die Außenansicht unverändert bleibt.
- Die Vorschau synchronisiert isolierte Kopien ohne grafische Vorbereitung und bewahrt die laufenden Kampfzustände. Vergleichswerte werden bis zur nächsten relevanten Ausrüstungs-, Level-, Skill- oder Championänderung wiederverwendet.
- Die vorhandene Navigation, Kaufprüfung und modulare Darstellung bleiben bestehen. Kampfwerte, Preise, Kaufregeln und Spielstände wurden nicht verändert.

## Sichtprüfung

Die Aufnahmen stammen aus `Game.draw` mit SDL-Dummy und temporären Profildaten. Die Vergleichsbilder verwenden vorbereitete Beispielausrüstung und belegen keine erreichbare Kaufprogression.

- [Rumpf 1](../artifacts/SHP07_FINAL/visual/werft_frueh_R01.png)
- [Rumpf 6 mit Kanonenvergleich](../artifacts/SHP07_FINAL/visual/werft_mitte_R06.png)
- [Rumpf 12 mit Antriebsvergleich](../artifacts/SHP07_FINAL/visual/werft_spaet_R12.png)
- [Alle zwölf Rumpfstufen](../artifacts/SHP07_FINAL/visual/werft_alle_12_rumpfstufen.png)
- [Gesperrtes Upgrade](../artifacts/SHP07_FINAL/visual/werft_gesperrt.png) und [Maximalstufe](../artifacts/SHP07_FINAL/visual/werft_maximum.png)
- [Physische Hochformat-Ausgabe](../artifacts/SHP07_FINAL/visual/werft_hochformat_physisch.png)

Die Aufnahmen wurden bei 960 × 540 erstellt, die Hochformat-Ausgabe bei 540 × 960 über die vorhandene Rotation. Der automatisierte Layouttest prüft zusätzlich 1280 × 720. Eine manuelle Bedienprüfung auf einem Touchgerät steht aus.

Die Unterschiede innerhalb einer visuellen Motivgruppe bleiben in kleinen Vergleichsbildern dezent. Die bereits zurückgestellten optischen Arbeiten an Lichtwirkung und Ebenenübergängen aus SHP-04/05 bleiben offen. Es wurden keine Schiffsgrafiken neu produziert.

## Prüfung

Die gezielten Tests prüfen alle zwölf Rümpfe, nicht überlappende Detailzeilen bei drei Auflösungen, Vorschau-Isolation mit Skilltree v2, Cache-Invalidierung, Intervallanzeige und gesperrte beziehungsweise maximale Stufen. Die vorhandenen Schiffssysteme sind zusätzlich durch die vollständige Testsuite abgedeckt.

**Ergebnis** 707 von 707 Tests bestanden, verteilt auf 70 Module. Keine Fehler oder übersprungenen Tests. Die sechs neuen Werfttests bestanden ebenfalls.

Die Prüfung umfasst die Konstruktions- und Assetdaten aus SHP-01 bis SHP-04, die gemeinsame Komposition und Anker aus SHP-05, die Waffeneffekte aus SHP-06 sowie Werftdarstellung und Kaufvorschau aus SHP-07. Aktive Spielstände und Originalgrafiken blieben unverändert.

Reproduktion mit `python -B tools/shp07_visual_review.py` und `python -B tools/shp07_run_suite.py`. Die vollständige Suite verwendet pro Testmodul einen eigenen Prozess und temporäre Spieldaten. Einzelprotokolle und Gesamtergebnis liegen unter [SHP07_FINAL/suite](../artifacts/SHP07_FINAL/suite/suite_summary.json).
