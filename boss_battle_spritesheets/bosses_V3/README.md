# Boss-Design V3

Die V3 enthält neue Originalentwürfe für die zwölf im Kampagnenbestand gefundenen Bosstypen. Die bisherige Grafik und der Spielcode bleiben unverändert. Für Interceptor, Brute und Dragon ist die zweite Form ein visueller Vorschlag, da der bisherige Kampagnenpfad keine zweite Form vorsieht.

## Dateien

- `manifest.json` verzeichnet die Boss-Manifeste.
- `design_review.png` zeigt die beiden Idle-Entwürfe je Boss.
- `generation_brief.json` hält die gemeinsame Bildsprache und die Charaktervorgaben fest.
- `production_plan.json` und `atlas_layout.json` beschreiben die vorgesehenen Angriffe und die Quellraster.
- Jeder Bossordner enthält Quellatlanten, `sheets/` mit transparenten RGBA-PNGs, `previews/` mit GIFs und ein eigenes `manifest.json`.

## Technische Verwendung

PNG-Frames stehen von links nach rechts in einer Reihe. `frame_size`, `frame_count`, `anchor_px`, `anchor_normalized`, `loop` und `preview_frame_ms` stehen je Clip im Boss-Manifest. `source_timing` enthält, soweit vorhanden, die ursprünglichen Zeit- und Ereignisreferenzen. `render_scale_to_idle` und die Anker sind Vorschläge zur Abstimmung im Renderer. Die PNGs behalten die Pixelgröße ihrer Quellzellen. Die Zellgrößen unterscheiden sich je Atlas. GIFs verwenden eine indizierte Palette mit binärer Transparenz. Für die Darstellung die RGBA-PNGs verwenden.

Die meisten Sequenzen bestehen aus vier gezeichneten Schlüsselbildern, Transformationen aus acht. Bei einigen Sequenzen markiert `edge_flags` sichtbare Pixel nahe am Zellrand. Die Markierungen helfen bei der späteren Prüfung von Ausschnitt und Anker. Ereigniszeiten und Übergänge müssen bei einer späteren Renderer-Integration mit den Kampfereignissen abgestimmt werden. Die V3 ist noch nicht im laufenden Spiel aktiviert.

Die exportierten Sheets und GIFs lassen sich aus den Quellatlanten mit Pillow neu erstellen. Im Projektstamm ausführen

```powershell
python -B boss_battle_spritesheets/bosses_V3/build_assets.py
```

Optional kann ein Bossname angehängt werden, etwa `dreadmaw_behemoth`.
