# CHM-05 – Asset-Integration

72 Quellgrafiken aus sechs individuellen Metadatensätzen wurden in zellgenaue Laufzeitatlanten abgeleitet. Originale bleiben unverändert. [Manifest](../champions/runtime_v1/manifest.json) ordnet die Dateien zu. Die ursprünglichen Raster und Anker bleiben in den jeweiligen Metadaten dokumentiert.

Master, Porträts, Idle und sämtliche individuellen Clips sind über denselben begrenzten Renderer abrufbar. Die produktive Sammlung nutzt neue Master und Porträts für die drei freigegebenen Champions. Die drei weiteren Pakete sind für die isolierte Vorschau verfügbar.

Prüfung: `python -B -m unittest discover -s tests -p test_champion_runtime.py`. Alle 72 Atlanten auf Raster und Alpha geprüft. Reproduktion mit `python -B -m tools.build_champion_runtime`.
