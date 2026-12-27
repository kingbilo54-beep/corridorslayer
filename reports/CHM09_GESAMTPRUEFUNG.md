# CHM-09 – Technische Gesamtprüfung

## Automatisierte Tests

878 Tests aus 90 Modulen bestanden. Die Suite wurde mit isolierten Datenverzeichnissen und Pygame-Dummy-Display ausgeführt. Nach dem ersten Lauf wurden zwei überholte Annahmen zur sofortigen Nova-Wirkung und zur früheren Sammlung sowie ein weiterer alter Sammlungs-Test korrigiert. Die betroffenen Module wurden erneut erfolgreich ausgeführt. Der [Ergebnisindex](../artifacts/CHM09/suite_summary.json) enthält alle Modulzahlen und Laufzeiten.

Wiederholung mit `python -B -m tools.champion_suite`. Einzelne Module lassen sich anschließend mit `--refresh test_name.py` erneut prüfen. Zwei Video-Tests nutzen den vorhandenen Ansatz zur gemeinsamen Dekodierung innerhalb ihres isolierten Prozesses.

Die gezielten Tests prüfen Einzel- und Zehnerbeschwörung samt Überspringen und einmaliger Zahlung, Auswahl und Ausrüsten, Sperre von Vorschau-Champions, Backup bei Slotwechsel und erneutes Laden, gleichzeitige Aktivierungen sowie Novas Kontaktzeitpunkt. Die drei offenen Identitäten werden nur im getrennten Testmodell ausgewertet.

## Grafik und Pygame

72 Laufzeitatlanten mit 1.844 deklarierten Frames wurden auf Raster und Alpha geprüft. [Alpha-Detailbericht](../artifacts/CHM09/asset_alpha_summary.json). Sieben vollständig transparente Endzellen betreffen abklingende Effekte. Vier Porträts berühren den Bildrand. Daraus allein lässt sich kein Bildfehler ableiten. Die Randgestaltung bleibt zur manuellen Sichtprüfung vorgemerkt. Die Original-PNGs bleiben erhalten.

Die folgenden Animationen wurden mit Pygame gerendert. Die Kampfvarianten verwenden den echten Kampfhintergrund mit isoliert eingeblendeter Testchoreografie. Sie sind keine Aufnahmen aus einem bereits freigegebenen Kampf mit diesen drei Champions.

- [Einzelbeschwörung](../artifacts/CHM09/summon_single.gif) und [Mehrfachbeschwörung](../artifacts/CHM09/summon_multi.gif)
- [Kuroi](../artifacts/CHM09/kuroi.gif)
- [Lunar Crescent](../artifacts/CHM09/lunar_crescent.gif), [Eclipse](../artifacts/CHM09/eclipse.gif), [Moonfall](../artifacts/CHM09/moonfall.gif)
- [Solar Judgment](../artifacts/CHM09/solar_judgment.gif), [Divine Radiance](../artifacts/CHM09/divine_radiance.gif), [Heaven's Arsenal](../artifacts/CHM09/heavens_arsenal.gif)
- [Sammlung](../artifacts/CHM07/collection_lyra.png), [Vorschau](../artifacts/CHM07/collection_kuroi.png), [Kampf-HUD](../artifacts/CHM07/combat.png)

Reproduktion mit `python -B -m tools.audit_champion_alpha`, `python -B -m tools.render_champion_ceremony`, `python -B -m tools.render_champion_sandbox` und `python -B -m tools.render_champion_runtime`.

## Lokale Performance

Messung mit `python -B -m tools.benchmark_champion_runtime` bei 960 × 540 und drei gleichzeitig aktiven produktiven Champions. Der erste Zeichenaufruf nach dem Leeren des Champion-Caches dauerte 271 ms. Für 120 weitere Update-/Zeichenaufrufe lagen Median und 95. Perzentil bei 1,64 und 2,66 ms. Der Champion-Cache belegte 5,02 MiB.

Die Beschwörungsdarstellung benötigte im selben Prozess 28,09 ms für den ersten Aufruf, 3,12 ms im Median und 23,52 ms am 95. Perzentil über 60 Aufrufe. Der Cache erreichte 66,69 MiB bei einem Limit von 96 MiB. Der gesamte Prozess arbeitete nach der Probe mit etwa 821 MiB Working Set, Spitze 827 MiB. Das umfasst auch die übrigen geladenen Spielsysteme. Die Werte hängen vom Rechner und vom Cachezustand ab.

## Grenzen

Die prozeduralen Beschwörungseffekte und die Vorschau-Choreografien sind gerendert geprüft. Eine manuelle Spielabnahme steht aus. Kuroi, Lunara und Solaris benötigen eine Freigabe ihrer Fähigkeiten, Werte und Beschwörungsregeln. Die Sandbox prüft Ereignisse über den PvE-Schadenspfad, aber noch keine vollständige räumliche Projektil- oder Modul-Kollision. Ihr Kontrollmarker verändert keine produktive Gegnerbewegung.
