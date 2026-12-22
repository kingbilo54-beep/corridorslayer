# A15 auf R12 – statische Dimensionsprüfung

## Ursache

Die vorherige Vorschau verwendete `ModularShipRenderer.draw()` und damit `ship_assets/modular_engines_v1/engines/motif_05/body.png`. Dieses Laufzeitgehäuse besitzt die drei V2-Kammern nicht. Das Ausblenden der beiden FX-Sheets entfernte das Gehäuse nicht. Die V2-Referenz verwendet dagegen `artifacts/SHP04_05_REVISION_V2/layers/A15/body.png` im separaten V2-Kompositor mit eigenem Maßstab und Überdeckungsmaske.

Für diese Prüfung wurde das V2-Gehäuse aus der Referenz freigestellt. Eine Konturmaske entfernt den alten Ausstoß vor der Düse. Die Vorschau verwendet die V2-Achse, den V2-Montagepunkt, die R12-Rumpfebenen und die V2-Nahseitenüberdeckung. Die drei Kammern bleiben sichtbar. Die Gehäuse wachsen um ihren vorderen Einsetzpunkt.

## Vergleich

- [160 px](visual/R12_A15_vergleich_160px.png) und [420 px](visual/R12_A15_vergleich_420px.png) zeigen 100 %, 125 % und 150 % mit ausgeschaltetem, normalem und verstärktem Ausstoß.
- [Kampfhintergrund](visual/R12_A15_kampfhintergrund_420px.png) zeigt dieselben neun Varianten vor einem vorhandenen Hintergrund. Einzelbilder liegen im Ordner `visual/` als 960 × 540 px große Szenen.
- `measurements.json` enthält die Messwerte aller Größen und Zustände. Die Breite wird senkrecht zur projizierten Antriebsachse gemessen. Die sichtbare Gehäusehöhe berücksichtigt die Überdeckung durch Rumpf und Vordergrundpanzerung.

Im Normalbetrieb ergeben sich rund 34 % projizierte Ausstoßlänge, 88–89 % Gehäusehöhe nahe der Düse und 113–114 % maximale Breite. Verstärkt ergeben sich rund 41 % Länge und 126–127 % maximale Breite. Die Messung erfolgt auf der hochaufgelösten Vorschau vor der Verkleinerung.

Die Plasmabilder wurden mit dem integrierten Bildgenerator erstellt. Die Montage richtet die Bilder an der Düse aus, passt ihren Querschnitt an und ergänzt wenige auslaufende Funken. Es wurden ausschließlich statische Ansichten erstellt. Die Originalvorlagen, Eingabegrafiken und das Spiel bleiben unverändert.

## Reproduktion

Vom Projektstamm `python -B artifacts/SHP04_05_A15_DIMENSION_REVIEW/build_review.py` ausführen. Benötigt werden Pygame, Pillow, NumPy, OpenCV und SciPy. Das Skript schreibt nur in diesen Prüfungsordner. Die Animation und die produktive Integration bleiben bis zur visuellen Freigabe offen.

[Bildgenerator-Prompts](GENERATION_PROMPTS.md)
