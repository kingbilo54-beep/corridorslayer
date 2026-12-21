# Modulare Antriebe · SHP-04

Getrennte Produktionsdaten für fünf Motive. Der produktive Renderer lädt diese Dateien noch nicht.

- `engines/motif_XX/` enthält Gehäuse, Flammen- und Glow-Sheet sowie eine kleinere `mobile/`-Fassung.
- `mounts/hull_XX/` enthält die vordere Aufnahmekante und ihre Position, zusätzlich in `mobile/`.
- `sources/` enthält die erzeugten Bildvorlagen. Sie werden zur Laufzeit nicht benötigt.
- `metadata.json` und `placements.json` beschreiben Motive, Anker, Ebenen, Maßstäbe und alle 180 Platzierungen.
- `previews/` enthält zwölf Schiffsvorschauen und fünf animierte GIFs. `quality_checks/` enthält Prüfblätter und Prüfprotokolle.
- `runtime_budget.json` enthält die Dateigrößen und RGBA8-Schätzungen für SHP-05.

Die Motive decken die Stufen 1–3, 4–6, 7–9, 10–12 und 13–15 ab. Ein Effekt-Sheet hat vier Spalten, zwei Zeilen und acht Frames bei 12 fps. Die Originalanker und die kleinere Rasterfassung stehen in den jeweiligen Metadaten.

## Werkzeuge

Vom Projektstamm aus lassen sich die Produktionsdaten mit `python -B ship_assets/modular_engines_v1/build_assets.py` erzeugen. Das setzt Pillow und die SHP-02/03-Daten voraus. `--previews-only` erneuert die mobilen Aufnahmekanten und die fünf GIFs aus den bestehenden Exporten.

`python -B ship_assets/modular_engines_v1/validate_assets.py` prüft Raster, Transparenz, Frames, Platzierungen und GIF-Zeiten. `python -B ship_assets/modular_engines_v1/render_quality_checks.py` prüft die tatsächliche Überdeckung und erstellt die visuellen Prüfblätter. `python -B ship_assets/modular_engines_v1/prepare_handoff.py` aktualisiert Budget und gemeinsames Altinventar ohne Verschiebungen.

Die Inventarregeneration aus SHP-03 übernimmt die SHP-04-Ergänzungen ebenfalls. Historische Dateien bleiben bis zur Abnahme der produktiven Renderer erhalten. Die Bilder unter `sources/`, `previews/` und `quality_checks/` gehören nicht in ein Veröffentlichungspaket.
