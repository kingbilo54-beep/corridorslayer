# SHP-04/05 – Visuelle Revision V2

**Stand** — Fünf Familien und 15 Antriebsstufen als getrennte Vorschau. SHP-04 bleibt bis zur visuellen Freigabe in Bearbeitung. SHP-05 ist technisch implementiert; die Abnahme der neuen Grafiken steht aus. Die produktive Renderer-Konfiguration wurde für V2 nicht umgestellt.

## Sichtprüfung

| Ansicht | Dateien |
| --- | --- |
| Referenzkompositionen | [R01 / K01 / A02](visual/referenz_R01.png), [R08 / K09 / A10](visual/referenz_R08.png), [R12 / K15 / A15](visual/referenz_R12.png) |
| Perspektivdebug | [R01](visual/debug_R01.png), [R08](visual/debug_R08.png), [R12](visual/debug_R12.png) |
| Historisch / V1 / V2 | [Gesamtvergleich](visual/07_historisch_v1_v2.png) |
| Familien und Stufen | [Fünf Familien](visual/01_familien.png), [A01–A15](visual/02_antriebe.png), [K01–K15](visual/03_kanonen.png) |
| Montage | [Zwölf Rümpfe](visual/04_rumpfmontage.png), [Gleicher Rumpf](visual/05_gleicher_rumpf.png), [Min/Max](visual/06_min_max.png), [Altprofile](visual/09_altprofile.png) |
| Größenvergleich | [Werft und Kampf](visual/08_werft_kampf.png) |
| Bewegung | [Ionen](visual/familie_01.gif), [Doppel](visual/familie_02.gif), [Plasma](visual/familie_03.gif), [Hochleistung](visual/familie_04.gif), [Hochenergie](visual/familie_05.gif) |
| Einzelbilder | [A11](visual/detail_frames_A11.png), [A15](visual/detail_frames_A15.png) |

Die GIFs zeigen je Familie Normalbetrieb, Bewegung und Ausweichen nebeneinander. Die direkten Vergleiche verwenden dieselbe Rumpfbreite und denselben Ausschnitt. Die Übersicht für Kampf und Werft zeigt zusätzlich beide bei gleicher Pixelgröße.

## Perspektive und Montage

Die historischen Referenzen stammen aus `fortress/ship_lvl_8.png`, `fortress/ship_lvl_11.png` und `fortress/ship_lvl_12.png`. Ihre Laufzeitreferenzen und die Prüfsummen stehen im [SHP-01-Standard](../../reports/SHP_01_SCHIFFSKONSTRUKTION.md) und im [Archivmanifest](../../asset_archive/legacy_ship_assets/manifest.json).

Die Perspektivvorlagen wurden mit dem integrierten Bildgenerator unter Bezug auf SHP-02-Rümpfe, historische Schiffe und die bisherigen Antriebsentwürfe erstellt. Die räumliche Drehung von etwa 15–25° ist eine Gestaltungsvorgabe. Die sichtbare Neigung auf dem Bildschirm folgt der jeweiligen projizierten Rumpfachse. Sie ist keine Messung der 3D-Drehung.

Die Vorschau verwendet die vorhandenen Rumpf-, Aufnahme-, Vordergrund- und Kanonenhilfen. Individuelle Montagepunkte und Maßstäbe orientieren sich an der Rumpfgeometrie. Vorhandene Rumpfpixel werden zur Verdeckung der Montagekanten wieder aufgelegt. Das Heckgehäuse stammt aus der räumlich gezeichneten Vorlage. Die Ausstoßtextur wird entlang der Gehäuseachse ausgerichtet; wandernde Filamente, Impulse und Partikel unterscheiden die Betriebsarten. Die Düsenpositionen und Achsen in den Metadaten sind visuelle Näherungen.

Die Vorschau legt keine neuen Kaufregeln oder Spielwerte fest. Historische Bilder und frühere Entwürfe bleiben erhalten.

## Dateien

- `sources/A01.png` bis `A15.png` — ausgewählte transparente Bildvorlagen, 1536 × 1024 Pixel. Zwischenstände sind separat mit `_initial` oder `_refined` gekennzeichnet.
- `layers/Axx/body.png` — Gehäuseebene. `normal.png`, `movement.png` und `dodge.png` enthalten jeweils acht Effektframes in vier Spalten und zwei Zeilen. `metadata.json` enthält Ausschnitt, Raster, Düsenpunkte und Achsen.
- `geometry.json` enthält die Bezugspunkte der Bildvorlagen. Das interne Vorschaukoordinatensystem umfasst 928 × 672 Pixel.
- [Promptdokumentation](GENERATION_PROMPTS.md) und `work_checks/` bewahren Produktionshinweise und Zwischenprüfungen.
- [Technische Prüfung](validation.json) enthält die Ergebnisse der Vorschauprüfung.

## Prüfung und Grenzen

Die technische Prüfung umfasst 144 Renderproben für zwölf Rümpfe, minimale und maximale zulässige Ausstattung, drei Betriebsarten und zwei Größen. 45 Effekt-Sheets enthalten zusammen 360 nichtleere, innerhalb ihres Sheets unterschiedliche Frames. Alle fünf GIFs enthalten acht Frames. Die Prüfung meldet keine Fehler.

Die Referenzbilder, Debug-Achsen, Montageübersichten und Effektfolgen wurden visuell betrachtet. Die Prüfung verwendet einen separaten Vorschaukompositor mit den vorhandenen Rumpf- und Kanonenhilfen. Sie ersetzt keine Freigabe im laufenden Spiel. Insbesondere Perspektive, Heckübergänge und Lesbarkeit bei Kampfgröße bleiben Gegenstand der visuellen Zwischenabnahme.

## Reproduktion

Vom Projektstamm mit der vorhandenen Python-Umgebung ausführen. Die Skripte schreiben ausschließlich in diesen Vorschauordner. Die Bildvorlagen werden dabei nicht neu generiert.

~~~powershell
python -B artifacts/SHP04_05_REVISION_V2/build_fx.py
python -B artifacts/SHP04_05_REVISION_V2/compose.py
python -B artifacts/SHP04_05_REVISION_V2/gallery.py
python -B artifacts/SHP04_05_REVISION_V2/comparisons.py
python -B artifacts/SHP04_05_REVISION_V2/validate.py
~~~

Die Skripte benötigen Pillow, Pygame, NumPy und SciPy. Die Vorschau verwendet lokal verfügbare Arial-Schriften für Beschriftungen.
## Erweiterte Energieanimationen

Die 16-Frame-Sequenzen und Kampfgrößen-Vorschauen stehen im [Energiebericht](energy_extended/README.md).
