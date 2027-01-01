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

### Gegenprobe mit beiden fertigen APKs

Die gleiche Desktop-Simulation wurde in der Reihenfolge 0.1.2, 0.1.3, 0.1.3, 0.1.2 während der vollständigen Regression wiederholt. Beide APKs enthalten identische Hintergrundpakete. Angegeben sind die Einzelmessungen. Die RSS-Spalte zeigt das höchste von zehn Stichproben. CPU-Werte über 100 % umfassen Hintergrundthreads.

| Version | FPS | P95 ms | P99 ms | Maximum ms | CPU % | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|
| 0.1.2 | 70.00 | 17.98 | 23.96 | 289.85 | 117.40 | 197.7 |
| 0.1.2 | 63.52 | 20.52 | 34.55 | 286.29 | 119.43 | 195.9 |
| 0.1.3 | 51.56 | 30.87 | 41.61 | 292.64 | 114.67 | 234.3 |
| 0.1.3 | 50.37 | 26.76 | 32.63 | 316.75 | 122.51 | 233.5 |

Die neuen Atlanten verringern den Aufwand beim ersten Gegnerauftritt und das Paketvolumen. In diesen Desktop-Proben verschlechtern sich Durchsatz, Perzentile und Speicher. Die Hintergrunddekodierung beansprucht mehr Zeit. Ein eindeutiger Kausalnachweis fehlt, weil die Proben parallel zur Regression liefen. Die Version bleibt eine instrumentierte Testversion. Für die Freigabe müssen auf dem S22 das Frame-Pacing und die Speicherentwicklung bei gleicher Steuerung direkt verglichen werden. Bei anhaltenden Einbrüchen zuerst die Hintergrunddekodierung und das Zusammenspiel mit den Renderthreads prüfen.
