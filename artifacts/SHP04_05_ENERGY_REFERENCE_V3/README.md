# SHP-04/05 · Energieeffekte zur visuellen Zwischenabnahme

Nur die drei vorgegebenen Referenzpaarungen wurden als Vorschau ausgearbeitet. Die übrigen zwölf Stufen sind offen. Der produktive Renderer und die ursprünglichen Grafikdateien wurden nicht umgestellt.

| Paarung | Kampfgröße | Werftvorschau |
| --- | --- | --- |
| A05 auf R04 | [GIF](visual/R04_A05_kampf.gif) | [GIF](visual/R04_A05_werft.gif) |
| A11 auf R10 | [GIF](visual/R10_A11_kampf.gif) | [GIF](visual/R10_A11_werft.gif) |
| A15 auf R12 | [GIF](visual/R12_A15_kampf.gif) | [GIF](visual/R12_A15_werft.gif) |

Die Spalten zeigen Normalbetrieb, Bewegung und Ausweichen. Die Zeilen vergleichen V2, die bisherige prozedurale Fassung und die neuen ImageGen-Flammen. Die Kampfansicht verwendet 160 Pixel Rumpfbreite bei Maßstab 1. Die Werftansicht verwendet eine beispielhafte Breite von 420 Pixeln. Beide sind montierte Vorschauen mit dem bisherigen Vorschaukompositor.

## Produktionsdaten

- `sources/` enthält neun unveränderte ImageGen-Quellbilder mit je vier gezeichneten Schlüsselposen. Referenz waren die V2-Quellbilder unter `../SHP04_05_REVISION_V2/sources/`.
- `sheets/A05`, `A11` und `A15` enthalten jeweils drei transparente RGBA-Sheets, drei halb so große Mobile-Sheets und Metadaten.
- Jedes Sheet enthält 16 Frames im 4×4-Raster für 24 FPS. Die Zwischenbilder entstehen durch optische Interpolation der vier gemalten Schlüsselposen. Sie sind nicht einzeln neu gezeichnet.
- Normalbetrieb und Bewegung sind zyklisch. Beim Ausweichen stimmen erster und letzter Frame mit dem jeweiligen Normalframe überein. Das Vorschau-GIF zeigt den Impuls einmal je Durchlauf.
- Die Düsenanker und Achsen stammen aus der V2-Referenz. Die vorhandenen Vorschaumasken für die Gehäuse werden unverändert verwendet. Die neuen Sheets enthalten nur den Ausstoß.
- [Einzelbildübersichten A05](visual/A05_frames.png), [A11](visual/A11_frames.png), [A15](visual/A15_frames.png)
- [Promptvorgaben](GENERATION_PROMPTS.md)

## Prüfung

[Prüfdaten](validation.json) bestätigen 16 unterschiedliche Frames je Sheet, transparente Ränder mit maximal 1/255 Alpha und übereinstimmende Ausweich-Endpunkte. Für A15 liegt die sichtbare horizontale Ausdehnung bei Alpha ≥ 64 im Normalbetrieb im Median bei 24,7 % der R12-Rumpfbreite. Bewegung und Ausweichen verwenden längeren Ausstoß.

Ein Desktop-Sheet benötigt je nach Stufe 6,90–9,89 MiB dekodiert, ein Mobile-Sheet 1,73–2,47 MiB. Bei einer späteren Integration nur benötigte Sheets über die bestehenden begrenzten Caches laden. Es erfolgte keine produktive Einbindung oder Laufzeitmessung.

Die montierten Vergleichsbilder und ausgewählte Einzelbilder wurden visuell geprüft. Die Abnahme der Bewegung und der Wirkung im Spiel bleibt offen.

## Reproduktion

Vom Projektstamm mit Pillow, NumPy, SciPy, OpenCV und Pygame ausführen. Die Skripte schreiben ausschließlich in diesen Vorschauordner.

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:SDL_VIDEODRIVER = 'dummy'
python -B artifacts/SHP04_05_ENERGY_REFERENCE_V3/build_references.py
python -B artifacts/SHP04_05_ENERGY_REFERENCE_V3/make_contacts.py
python -B artifacts/SHP04_05_ENERGY_REFERENCE_V3/validate_references.py
```
