# TEC-09/10 · Android-Beta

Die [Gerätemessung](TEC_ANDROID_S22.md) auf dem S22 stammt aus der vorherigen Abnahme. 0.1.1 lief bei 4,8 FPS, 0.1.2 in S1/1 mit 41,2 FPS, P95 bis 39 ms und maximal 245 ms. Das Gerät ist aktuell nicht über ADB erreichbar. Die erneute Rückmeldung zu Rucklern bleibt offen. Die historischen Protokolle liegen lokal unter dist/s22. Die neue Diagnose erfasst zusätzlich P99 und CPU-Zeit in Prozent eines Kerns.

## Reproduzierbarer Desktop-Vergleich

Je 300 Bilder in S1/1, Seed 1901, frisches isoliertes Profil, SDL dummy, 30-Hz-Update, identische APK-Assets von 0.1.2. Die zweite Probe verwendet vorab gerenderte Gegneratlanten aus dem Android-Staging. Die Messung enthält cProfile und parallele CPU-Last durch die Kampagnensimulation. Die FPS sind ungedrosselte Durchsätze, keine Gerätemessung.

| Variante | FPS | P95 ms | P99 ms | Maximum ms | CPU % | RSS Stichproben MiB |
|---|---:|---:|---:|---:|---:|---:|
| Original | 25,16 | 66,82 | 104,96 | 879,53 | 57,8 | 180–198 |
| Vorberechnete Atlanten | 23,91 | 76,06 | 108,39 | 696,87 | 55,1 | 180–198 |

Bild 59 sank von 880 auf 218 ms, Bild 112 von 401 auf 125 ms. Das erste Bild bleibt teuer. Fünf isolierte Dekodierungen der Lancer-Bewegung ergaben im Median 205 gegen 99 ms, Idle 188 gegen 43 ms. Die Verbesserung betrifft die ersten Auftritte. Der Gesamtdurchsatz und die Perzentile zeigen hier keine Verbesserung. Das verworfene Vorladen ganzer Wellen erhöhte die Speicherlast.

Der Android-Build berechnet die bereits verwendeten RGBA-Zellen einmal in der Paketkopie. Der Laufzeitpfad liest die Zellen ohne wiederholtes Freistellen und Skalieren des Quellmaterials. Die PNGs im Projekt bleiben erhalten. Die Regression vergleicht alle Lancer-Zellen bytegenau. Der Profiling-Lauf erfasst die reale Zeichen- und Simulationsschleife inklusive UI, Kollisionen, Partikeln, Hintergrund und Alpha-Blits. Nach dem Umbau waren Hintergrunddekodierung und Darstellung weiterhin auffällig.

Aufruf `python -B tools/roadmap1_performance.py <APK> [--compiled <Ordner_mit_Gegneratlanten>]`. Die vorberechneten Daten entstehen durch `tools.build_beta.mobile_enemies(game)` im isolierten Android-Staging. Für die Abnahme fehlen wiederholte S22-Läufe mit gleichem Profil und gleicher Ausrichtung, längere Sitzungen und ein später Bosskampf mit Champions. Ziel sind gleichmäßige 16,7 ms oder ein begründetes niedrigeres Limit.
