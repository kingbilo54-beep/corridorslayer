# A15 auf R12 – visuelle Zwischenabnahme

Diese Vorschau enthält ausschließlich den Energieausstoß von A15 am unveränderten R12. Rumpf, Kanone und Antriebsgehäuse stammen aus dem vorhandenen modularen Renderer. Die Montage erfolgt auf separaten Vorschauflächen. Die Spielintegration bleibt unverändert.

## Vorschauen

- `visual/R12_A15_vergleich_160px.gif` – drei Ausstoßlängen und drei Betriebsarten bei 160 px Rumpfbreite.
- `visual/R12_A15_vergleich_420px.gif` – derselbe Vergleich bei 420 px.
- `visual/R12_A15_kampfhintergrund.gif` – A15 bei 35 % vor einem vorhandenen animierten Kampagnenhintergrund. Die drei Betriebsarten werden nacheinander gezeigt.
- `visual/A15_35_keyframe_kontaktbogen.png` – alle gezeichneten Schlüsselbilder für die drei Betriebsarten.

Die GIFs dienen der Abnahme. Für Normalbetrieb und Bewegung ist später eine Schleife vorgesehen. Ausweichen ist als einmalige Sequenz vorgesehen; in der Vergleichsansicht wird sie zur Betrachtung wiederholt.

## Grafiken und technische Daten

`sheets/` enthält neun transparente PNG-Sheets für Normalbetrieb, Bewegung und Ausweichen mit jeweils 25 %, 35 % und 45 % projizierter Rumpfbreite. Jedes Sheet hat vier Spalten und drei Zeilen mit 448 × 192 px pro Frame. Elf Felder sind belegt, das letzte ist frei. Die Reihenfolge läuft zeilenweise von links nach rechts. Der Düsenanker liegt bei (420, 96) px im Frame. `sheets/metadata.json` enthält zusätzlich Richtung, Zeitabstände und die Registrierung der Quellen.

Die Flammen stammen aus einzeln erzeugten, künstlerischen Schlüsselbildern in `sources/`. Die sichtbare Wellenfront wandert in den ersten zehn Bildern von der Düse zum Ende. Im elften Bild verlässt sie den Strahl. Die Montage richtet die Bilder technisch am Düsenanker aus und passt ihre Ausdehnung an. Es wurden keine Zwischenbilder interpoliert.

## Prüfung

`validation.json` dokumentiert die geprüften Bildabmessungen, elf unterschiedliche belegte Frames je Sheet, die gemessenen Ausstoßlängen und die Wellenpositionen. Die Vorschauen verwenden den vorhandenen R12-Renderer mit ausgeblendeten bisherigen Flammeneffekten auf einer separaten Fläche. Der Hintergrund stammt aus dem vorhandenen Kampagnen-GIF für Sektor 12, Mission 1.

Die Vorschauen sind eine visuelle Montage. Eine Prüfung im interaktiv laufenden Spiel und die produktive Einbindung stehen bis zur Freigabe aus. Es wurden keine anderen Antriebsstufen produziert.

Zum erneuten Erstellen aus dem Projektstamm `python -B artifacts/SHP04_05_A15_HIGH_ENERGY_REVIEW/build_review.py` und anschließend `python -B artifacts/SHP04_05_A15_HIGH_ENERGY_REVIEW/validate_review.py` ausführen. Die Skripte benötigen Pygame, Pillow, NumPy, OpenCV und SciPy.
