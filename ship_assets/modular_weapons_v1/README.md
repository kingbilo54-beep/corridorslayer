# Modulare Kanonen · SHP-03

Produktionsdaten für fünf Motive in den Ansichten `standard` und `late`. Der modulare Renderer verwendet die Kanonen und die zugehörigen Effekte im Spiel.

- `weapons/motif_XX/{standard,late}/` enthält Grundbild und Feuersheet.
- `effects/motif_XX/` enthält Projektil, Mündungsfeuer und Einschlag.
- `mounts/hull_XX/` enthält die zusätzlichen Vorderkanten und deren Leinwandursprung.
- `sources/` enthält die unveränderten generierten Bildvorlagen.
- `metadata.json` und `placements.json` beschreiben Frames, Anker und Vorschauplatzierungen.
- `previews/` und `quality_checks/` enthalten Standbilder, GIFs und Prüfblätter.

Aus dem Projektstamm lassen sich die Produktionsdaten mit `python -B ship_assets/modular_weapons_v1/build_assets.py` neu erzeugen. Die technischen Prüfungen starten mit `python -B ship_assets/modular_weapons_v1/validate_assets.py --report`. Die Prüfblätter entstehen mit `python -B ship_assets/modular_weapons_v1/render_quality_checks.py`.

Das Inventar der bisherigen Assets erzeugt `python -B ship_assets/modular_weapons_v1/inventory_legacy.py --write-manifest`. Dieser Befehl verschiebt keine Dateien.

Die Metadaten enthalten für jede Stufe eine optionale Helligkeitsanpassung der Leuchtflächen. Die Vorschau wendet sie bei unveränderten Ankern an.

Die Zuordnung der numerischen Stufen lautet 1–3, 4–6, 7–9, 10–12 und 13–15. Die Ansicht `late` gilt für R11 und R12. Für Altprofile wird die gespeicherte Stufe auch oberhalb der vorgeschlagenen Rumpfgrenze dargestellt.

