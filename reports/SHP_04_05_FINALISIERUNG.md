# SHP-04/05 – Finalisierung

## Stand

Die V2-Antriebsgehäuse sind im gemeinsamen Schiffsrenderer aktiv. Für A15 wurde die freigegebene Dimensionierung mit 125 % der V2-Gehäusegröße gewählt. Die fünf Familien behalten ihre jeweilige Gehäuseform und Düsenanordnung. Die Energieebenen verwenden die vorhandenen künstlerischen Plasmaquellen mit separat vorbereiteten Bewegungsprofilen. Originale bleiben erhalten.

Normalbetrieb und Bewegung laufen mit 16 Frames bei 24 FPS in einer Schleife. Ausweichen verwendet eine einmalige Sequenz mit Aufbau und Abklingen. Die Dateien unter [modular_engines_v2](../ship_assets/modular_engines_v2/) enthalten pro Stufe Gehäuse, drei Spritesheets und mobile Varianten. Die Metadaten definieren Montage-, Düsen- und Bildanker.

## Renderer und Ansichten

`modular_ship_renderer.py` zeichnet Rumpf, Aufnahmen, Antrieb, nahe Heckpanzerung, Kanone und Vorderkanten aus gemeinsamen Koordinaten. Die Werft und die Upgrade-Vorschau passen die vollständige Komposition in ihre Fläche ein. Der Kampfausschnitt lässt Platz für die Abgasfahne. Simulation, Kaufregeln und Spielstanddaten bleiben unverändert. Die Caches sind nach Oberflächenspeicher begrenzt. Vor Kampfbeginn wird nur die ausgerüstete Kombination vorbereitet.

Die reguläre Kampagne, Bosskämpfe, Idle, Testarena und Werft nutzen denselben Zeichenpfad. Die separate Übersicht zeigt die Kompositionen direkt aus dem Pygame-Renderer.

## Sichtprüfung

- [Alle Rumpfstände](../artifacts/SHP04_05_FINAL/visual/alle_rumpfstaende.png)
- [Werft R12](../artifacts/SHP04_05_FINAL/visual/werft_R12.png)
- [Upgrade-Vorschau](../artifacts/SHP04_05_FINAL/visual/upgrade_vorschau.png)
- [Bosskampf R12](../artifacts/SHP04_05_FINAL/visual/kampagne_boss_R12.png)
- [Bewegung](../artifacts/SHP04_05_FINAL/visual/kampf_bewegung.gif)
- [Ausweichen](../artifacts/SHP04_05_FINAL/visual/kampf_ausweichen.png)
- [Kanonenschuss](../artifacts/SHP04_05_FINAL/visual/kampf_kanone_feuert.png)
- [Idle](../artifacts/SHP04_05_FINAL/visual/idle.png) und [Testarena](../artifacts/SHP04_05_FINAL/visual/testarena.png)

Die Sichtprüfung erfolgte mit dem Pygame-Renderer im Headless-Modus. Die endgültige manuelle Spielabnahme steht aus. Die Lichtwirkung bei kleinen Darstellungen bleibt eine mögliche spätere optische Verbesserung.

## Prüfung

Die [Platzierungsprüfung](../artifacts/SHP04_05_FINAL/placement_validation.json) rendert 2.700 Kombinationen einschließlich 1.727 Altprofil-Kombinationen oberhalb der vorgeschlagenen Grenzen. 973 Kombinationen liegen innerhalb der Matrix. 972 Düsen- und 324 Mündungsprüfungen ergaben keine Fehler. Kaufbeschränkungen wurden nicht eingeführt.

Die [Testsuite](../artifacts/SHP04_05_FINAL/suite_isolated/suite_summary.json) bestand vollständig mit 694 von 694 Tests in 68 Modulen. Für die speicherintensiven UI-Module teilen die isolierten Testprozesse die tatsächlich dekodierten, lesend verwendeten Videoframes. Die Spieltests laufen mit temporären Datenverzeichnissen.

## Laufzeit und Speicher

Windows, Python 3.14.6, Pygame 2.5.8, SDL-Dummy und Software-Rendering. Die [Vorher-Messung](../artifacts/SHP04_05_FINAL/before.json) und [Nachher-Messung](../artifacts/SHP04_05_FINAL/after.json) verwenden jeweils 432 Zeichenaufrufe pro Ansicht bei 960 × 540, zwölf Rumpfstufen und drei Durchläufen. Der Kampf ist dabei leer. Werte in Millisekunden.

| Zeichenpfad | Vorher Median / p95 | Nachher Median / p95 |
| --- | ---: | ---: |
| Werft | 2,448 / 6,197 | 2,624 / 5,464 |
| Kampf | 1,341 / 4,125 | 1,249 / 2,904 |

Der Prozess-Arbeitsspeicher lag am Ende bei rund 806 MiB vorher und 830 MiB nachher. Die Roh- und Rendercaches sind auf 80 beziehungsweise 96 MiB begrenzt. Weitere Spielressourcen und Videoframes liegen außerhalb dieser Grenzen. Die Arbeitsmenge blieb über die drei Nachher-Durchläufe bei rund 830 MiB.

Die [Kampfmessung](../artifacts/SHP04_05_FINAL/combat_benchmark.json) enthält je 120 echte Update- und Zeichenzyklen mit Seed 1901. Die Tabelle zeigt Median und p95 nach den ersten 30 Frames, einschließlich Update und Darstellung.

| Auflösung | Kampf | Median / p95 |
| --- | --- | ---: |
| 960 × 540 | Zehn Gegner | 9,893 / 12,857 ms |
| 960 × 540 | Boss | 10,966 / 26,070 ms |
| 1280 × 720 | Zehn Gegner | 14,705 / 20,739 ms |
| 1280 × 720 | Boss | 16,045 / 48,040 ms |

Die Schiffszeichnung selbst lag in diesen Läufen im Median bei 1,15–1,97 ms. Beim ersten Durchlauf wurden bis zu 233 ms für die Vorbereitung der ausgerüsteten Komposition gemessen. Die Gesamtbildzeiten zeigen bei 1280 × 720 einzelne deutliche Spitzen. Die Messung liefert keine Hardware- oder Android-Abnahme. SHP-04/05 bleiben für den manuellen Spieltest offen.

## Reproduktion

```powershell
python -B tools/shp05_validate_placements.py
python -B tools/shp04_run_suite.py
python -B tools/shp04_runtime_review.py
python -B tools/shp05_benchmark.py --label final_v2 --output artifacts/SHP04_05_FINAL/after.json --frames 12 --cycles 3
python -B tools/shp05_combat_benchmark.py --frames 120 --output artifacts/SHP04_05_FINAL/combat_benchmark.json
```
