# SHP-04/05 – Erweiterte Energieanimationen

## Abnahmevorschau

Für A01–A15 liegen jeweils 16 RGBA-Frames bei 24 FPS für Normalbetrieb, Bewegung und Ausweichen vor. Normalbetrieb und Bewegung laufen in einer Schleife. Ausweichen enthält einen einmaligen Impuls mit Aufbau, Spitze und Abklingen über dem normalen Ausstoß. Danach kehrt die Darstellung zum normalen Zyklus zurück.

Die Gehäuse der bisherigen V2 bleiben als Originale erhalten. Für die Vorschaubilder wird der statische Ausstoß aus den V2-Kopien ausgeblendet. Die Matten sind eine angenäherte Freistellung an den Düsenkanten und sollten dort mitgeprüft werden. Die neuen Effekt-Sheets enthalten ausschließlich Ausstoß. Die perspektivischen Düsenpositionen und die Achse bleiben innerhalb einer Sequenz fest.

- [Vorschau aller Stufen](../visual/energy_extended/) enthält 15 GIFs mit den drei Betriebsarten nebeneinander.
- Die fünf Kampfgrößen-Vorschauen heißen `kampf_Rxx_Axx.gif`. Die Rumpfbreite beträgt 160 Pixel wie in `Fortress.target_width` bei Maßstab 1.
- [A11 Einzelbilder](../visual/energy_extended/pruef_frames_A11.png) und [A15 Einzelbilder](../visual/energy_extended/pruef_frames_A15.png) zeigen ausgewählte Frames.

Die Vorschau-GIFs wiederholen die gesamte Demonstration. In jedem Durchlauf startet der Ausweichimpuls einmal bei Bild 8 der 48 Bilder. Außerhalb dieses Intervalls zeigt die rechte Spalte Normalbetrieb. Die PNG-Sheets sind für die spätere Integration maßgeblich.

## Format und Wiedergabe

Unter `sheets/Axx/` liegen drei Desktop-Sheets, drei halb so große Mobile-Sheets und die Metadaten. Alle Frames sind 384 × 352 Pixel groß, im Raster 4 × 4 angeordnet und enthalten gerades RGBA. Mobile verwendet 192 × 176 Pixel je Frame. `origin_in_v2_px` und `nozzles_in_frame_px` beziehen sich auf das volle V2-Koordinatensystem beziehungsweise das Desktop-Effektfeld. Bei Mobile sind die lokalen Koordinaten zu halbieren. Die Richtung steht in `exhaust_unit`.

`preview_loader.py` ist ein isolierter Pygame-Adapter. Er lädt nur das gewählte Sheet und begrenzt dekodierte und skalierte Oberflächen mit dem vorhandenen `SurfaceCache`. Für eine spätere Integration können die bestehenden Raw- und Render-Caches übergeben werden. Einmalige Wiedergabe liefert nach 16/24 Sekunden `None`; der Aufrufer setzt den Normalzyklus fort und richtet dessen Phase aus. Die aktive Renderer-Konfiguration wurde nicht umgestellt.

Ein Desktop-Sheet belegt dekodiert 8,25 MiB, ein Mobile-Sheet 2,06 MiB bei 32 Bit je Pixel. Drei gleichzeitig geladene Desktop-Sheets benötigen rund 24,75 MiB. Der eigenständige Vorschau-Adapter begrenzt Raw- und Frame-Cache auf je 24 MiB. Bei einer produktiven Integration sollen die vorhandenen gemeinsamen Budgets verwendet werden.

## Herstellung und Prüfung

Die Effekte entstehen aus gerichteten, zeitabhängigen Lichtfeldern, mehrskaliger Turbulenz, wandernden Filamenten, Kernimpulsen und einzeln auslaufenden Partikeln. Die fünf Familien haben unterschiedliche Breiten, Farben, Strukturen und Düsenanzahlen. Die kontinuierlichen Felder sind periodisch. Beim Ausweichen wandert die zusätzliche Energie zeitversetzt von der Düse zum Ende.

Vom Projektstamm aus lassen sich die Dateien mit der vorhandenen Python-Umgebung erzeugen und prüfen.

~~~powershell
$env:PYTHONPATH = (Get-Location).Path
python -B artifacts/SHP04_05_REVISION_V2/energy_extended/generate_energy.py
python -B artifacts/SHP04_05_REVISION_V2/energy_extended/isolate_housing.py
python -B artifacts/SHP04_05_REVISION_V2/energy_extended/make_previews.py
python -B artifacts/SHP04_05_REVISION_V2/energy_extended/inspect_frames.py
python -B artifacts/SHP04_05_REVISION_V2/energy_extended/validate_energy.py
~~~

Die Erstellung benötigt Pillow, NumPy und SciPy; Vorschau und Cache-Prüfung verwenden zusätzlich Pygame. Die [Prüfergebnisse](validation.json) werden bei der Validierung geschrieben. SHP-04 bleibt bis zur visuellen Freigabe in Bearbeitung, SHP-05 wartet auf die Abnahme der neuen Grafiken. Spielcode, Kaufregeln, Werte und Spielstände bleiben unverändert.
## Direkte Vorschauen

| Stufe | Drei Betriebsarten |
| --- | --- |
| A01 | [A01](../visual/energy_extended/A01_betriebsarten.gif) |
| A02 | [A02](../visual/energy_extended/A02_betriebsarten.gif) |
| A03 | [A03](../visual/energy_extended/A03_betriebsarten.gif) |
| A04 | [A04](../visual/energy_extended/A04_betriebsarten.gif) |
| A05 | [A05](../visual/energy_extended/A05_betriebsarten.gif) |
| A06 | [A06](../visual/energy_extended/A06_betriebsarten.gif) |
| A07 | [A07](../visual/energy_extended/A07_betriebsarten.gif) |
| A08 | [A08](../visual/energy_extended/A08_betriebsarten.gif) |
| A09 | [A09](../visual/energy_extended/A09_betriebsarten.gif) |
| A10 | [A10](../visual/energy_extended/A10_betriebsarten.gif) |
| A11 | [A11](../visual/energy_extended/A11_betriebsarten.gif) |
| A12 | [A12](../visual/energy_extended/A12_betriebsarten.gif) |
| A13 | [A13](../visual/energy_extended/A13_betriebsarten.gif) |
| A14 | [A14](../visual/energy_extended/A14_betriebsarten.gif) |
| A15 | [A15](../visual/energy_extended/A15_betriebsarten.gif) |

Kampfgröße mit montiertem Antrieb

- [R01_A02](../visual/energy_extended/kampf_R01_A02.gif)
- [R04_A05](../visual/energy_extended/kampf_R04_A05.gif)
- [R08_A08](../visual/energy_extended/kampf_R08_A08.gif)
- [R10_A11](../visual/energy_extended/kampf_R10_A11.gif)
- [R12_A15](../visual/energy_extended/kampf_R12_A15.gif)

## Ergebnis der Prüfung

90 PNG-Sheets, 20 GIFs mit jeweils 48 Bildern in 2 Sekunden, keine Prüffehler. Alle Sheets enthalten 16 unterschiedliche Frames. Die Randalpha-Prüfung ergab 0; die geprüften periodischen Feldgrenzen waren pixelgleich. Der Cache-Test bestätigte Wiederverwendung und Verdrängung innerhalb des Budgets. Die PNG-Sheets belegen zusammen rund 20,9 MiB auf Datenträger.

[Kampfgrößen im direkten Vergleich](../visual/energy_extended/pruef_kampf.png) · [Prüfdaten](validation.json)
