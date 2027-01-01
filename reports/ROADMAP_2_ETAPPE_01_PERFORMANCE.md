# Roadmap 2 · Etappe 1 · R2-01, TEC-09 und TEC-10

**Status** · Geräteabnahme ausstehend. Die Optimierungen sind für eine lokale Android-Testversion vorgesehen. Alle Messungen mit neuem Code erfolgen bislang unter Windows. Keine Änderungen an Spielregeln, Ressourcen, Ausrüstung, Animationstiming oder Gegnerwerten.

## Ausgangslage

Projektstand f9c6c08, Arbeitsbranch codex/combat-campaign-revamp. Die APKs 0.1.2 und 0.1.3 wurden gegen die dokumentierten SHA-256-Werte geprüft. Neun lokale S22-Protokolle wurden bytegleich nach dist/r2-01/20270101-205158 gesichert. ADB meldete keine verbundenen Geräte. Die installierte Version, aktuelle Gerätesignatur, Temperatur, CPU, RAM, 1%-Low und P99 auf dem S22 sind unbekannt. Es gab keinen Eingriff in die dortigen Spielstände.

Die [S22-Messung](TEC_ANDROID_S22.md) mit 0.1.2 ergab in S1/1 41,2 FPS im Mittel, P95 bis 39,3 ms und maximal 245 ms. Das Protokoll enthält 43,9 FPS im Menü und 47,5 FPS auf dem Titelbildschirm. Der letzte Abschnitt im Kampf erreichte 32,1 FPS. Die Hintergrunddekodierung benötigte dort im Mittel 31,1 ms pro dekodiertem Bild, die Rotation 2,9 ms pro gezeichnetem Bild. Die Werte stammen aus unterschiedlichen Threads und dürfen nicht addiert werden.

0.1.3 verkleinerte das Paket um rund 62 MB. Es enthält vorgefertigte Gegnerzellen, den Lich-Dragon-Idle, Raumleuchten und erweiterte Diagnosewerte. Die [frühere Desktop-Gegenprobe](ROADMAP_1_PERFORMANCE_FINAL.md) zeigte kürzere Hänger beim ersten Gegnerauftritt und schlechtere Perzentile. Die erneute Prüfung mit tatsächlichen 0.1.3-Daten verwendet die darin gespeicherten mobilen Zellgrößen, damit Boss-Sprites mit den richtigen Ausschnitten geladen werden.

## Prüfmethode

[Messwerkzeug](../tools/r2_performance.py) mit temporären Beta-Slots, Seed 1901, 540 × 1170, SDL dummy, 30-Hz-Simulation ohne Wartezeit, cProfile. Home nutzt das gepackte Android-Menü. S1/1 und Idle verwenden Slot 1. S1/15 verwendet Slot 2, Champion in S14/15, Endless und Boss Rush Slot 3. Die drei Belastungsproben beginnen mit 8/12/16 Gegnern, 40/60/80 Projektilen und 4/6/8 Explosionen. Die Effekte laufen anschließend regulär aus. Es gibt keinen Eingriff in produktive Spawnraten.

Vorher und nachher verwenden dieselbe APK als Assetquelle. Der ursprüngliche Python-Code stammt aus f9c6c08. Die Spalten zeigen Einzelmessungen. Die Stichproben sind kurz, mit wechselnder paralleler Rechnerlast. Die hohen Maxima umfassen kalte Ressourcenstarts. FPS sind ungedrosselter Durchsatz. 1%-Low ist der Kehrwert der mittleren Dauer des langsamsten Prozents der Frames. CPU ist die Prozesszeit in Prozent eines Kerns. RAM ist das höchste RSS der 30-Frame-Stichproben.

| Szene | Frames | FPS | 1%-Low | P95 ms | P99 ms | Max ms | CPU % | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| home | 180 | 73.6 → 77.6 | 12.6 → 12.2 | 18.7 → 18.0 | 22.2 → 28.0 | 137.0 → 136.1 | 141.2 → 148.3 | 198 → 189 |
| idle | 180 | 103.1 → 108.6 | 8.7 → 10.0 | 11.8 → 11.4 | 89.2 → 75.4 | 141.0 → 124.1 | 100.2 → 104.7 | 179 → 179 |
| campaign | 180 | 70.9 → 75.5 | 7.6 → 9.3 | 19.6 → 18.0 | 79.9 → 85.2 | 182.9 → 129.0 | 126.8 → 127.2 | 230 → 230 |
| endless | 180 | 53.5 → 54.5 | 6.0 → 6.2 | 25.4 → 27.7 | 33.2 → 47.7 | 298.1 → 274.0 | 126.3 → 119.8 | 225 → 226 |
| boss | 476 | 63.1 → 47.5 | 4.8 → 3.5 | 26.3 → 33.3 | 87.9 → 191.7 | 291.8 → 379.9 | 121.4 → 130.3 | 298 → 295 |
| champion | 405 | 42.8 → 43.6 | 3.3 → 3.0 | 28.4 → 26.7 | 247.1 → 259.8 | 458.5 → 559.8 | 126.6 → 128.6 | 240 → 241 |
| boss_rush | 292 | 43.9 → 47.3 | 3.4 → 3.1 | 32.6 → 34.9 | 170.8 → 174.7 | 527.5 → 510.7 | 124.0 → 125.4 | 215 → 223 |
| campaign-1 | 180 | 40.6 → 39.5 | 6.1 → 5.8 | 38.5 → 43.6 | 68.1 → 68.1 | 258.8 → 276.9 | 123.6 → 127.8 | 226 → 225 |
| campaign-1.5 | 180 | 31.6 → 33.6 | 5.1 → 5.4 | 46.4 → 41.5 | 73.7 → 83.8 | 315.5 → 283.7 | 120.9 → 124.9 | 223 → 222 |
| campaign-2 | 180 | 30.6 → 27.2 | 5.1 → 4.3 | 41.0 → 58.8 | 51.4 → 100.9 | 338.1 → 359.9 | 119.3 → 130.3 | 227 → 225 |

Bei Boss Rush und Champion wurden beide Formen erreicht. Die Champion-Probe löste fünf Fähigkeiten aus. Die normale Bossprobe endete in Form 1. Die Spitzenwerte der drei Belastungsproben lagen bei 8/40/64, 12/60/108 und 16/80/168 Gegnern, Projektilen und Partikeln. Die längeren Bossproben endeten nach dem regulären Zustandswechsel. Die aufeinanderfolgenden Vergleichsläufe unterscheiden sich in der Systemlast. Einzelne Verbesserungen sind deshalb keine belastbaren Aussagen über die langfristige Bildrate.

## Profil und Änderungen

In der 2,0-fachen Probe kostete das Update durchschnittlich 2,35 ms, das Zeichnen 34,44 ms. Das Profil der geänderten Version ergab folgende exklusive Zeiten je Frame. Der erste Eintrag umfasst sowohl Alpha-Blits als auch undurchsichtige Kopien. Die Werte schließen Hintergrundthreads nicht vollständig ein.

| Aufruf | ms |
|---|---:|
| Surface.blit | 16,49 |
| Pillow resize | 1,84 |
| pygame.transform.rotate | 1,78 |
| pygame.image.tobytes | 1,10 |
| _draw_world, eigener Anteil | 1,02 |
| Pillow encode | 1,02 |
| Bilddekodierung | 0,73 |
| draw, eigener Anteil | 0,55 |

Die 2,0-fache Probe erreicht schon mit den Blits beinahe das gesamte 60-FPS-Budget von 16,67 ms. Vier GC-Läufe traten in 180 Frames auf. Das Profil liefert keinen Nachweis eines dominanten GC-, KI- oder Kollisionsproblems. Gegner-KI, Projektile, Treffer und Championlogik sind im Update enthalten. Einzeldaten für diese Funktionen und getrennte Alpha-Kosten fehlen auf dem Gerät. Die in den Messungen sichtbaren Spitzen beim Laden von Bossen bleiben ein eigener Prüfpunkt.

- **campaign_backgrounds.py, animated_gif.py, main.py** · Android nutzt den vorhandenen RGB-Puffer direkt. Die Größenanpassung entfällt bei gleichen Abmessungen. Die Abdunklung gepackter Menübilder erfolgt beim Dekodieren im Worker. Ein Pixelvergleich prüft die SDL-Farben mit vier Alpha-Werten. Die framegenaue Wiedergabe und das bestehende Cachelimit bleiben erhalten.
- **ui_kit.py** · 128 wiederverwendbare Glyphen für einfache und leuchtende Texte, getrennt nach Schrift, Inhalt, Farbe und Deckkraft. Auflösungswechsel leeren den Cache.
- **beta_diagnostics.py, main.py** · 1%-Low, P95/P99, CPU, RSS, GC und maximale Objektzahlen je Messfenster. **tools/r2_android_capture.py** liest ausschließlich Diagnoseprotokolle, Modell, Versionsnummer, Thermostatus und Batterietemperatur. Es benötigt ein autorisiertes S22. Fehlende Werte werden als null ausgegeben.
- **android/build_debug.py, tests/test_beta.py, tools/r2_performance.py** · Versionierung, Pixelregression und reproduzierbare Vergleichsläufe. Spielgeschwindigkeit, Frame-Takt und Schadensberechnung wurden beibehalten.

Das Menü und die normale Kampagne zeigten in der kurzen Probe einen höheren Durchsatz. Bei doppelter Belastung verschlechterten sich P95 und P99 erheblich. Die 60-FPS-Grenze ist bei dieser Last auch auf dem Desktop nicht erreicht. Die Daten rechtfertigen weder eine engineweite Migration noch die Festlegung einer dauerhaft stabilen S22-Bildrate. Für weitere Optimierungen zuerst Blit-Flächen und Pixelkopien auf dem Gerät messen, danach Kaltstartkosten der Bossbilder untersuchen.

## Reproduktion

```powershell
python -B tools/r2_performance.py dist/apk/Corridor-Slayer-Beta-0.1.3-arm64-debug.apk campaign --frames 180 --factor 2 --baseline
python -B tools/r2_performance.py dist/apk/Corridor-Slayer-Beta-0.1.3-arm64-debug.apk campaign --frames 180 --factor 2
python -B tools/r2_performance.py dist/apk/Corridor-Slayer-Beta-0.1.3-arm64-debug.apk idle --soak 1800
python -B tools/r2_android_capture.py --seconds 1800
```

Auf dem S22 zuerst den bisherigen Beta-Stand und die Protokolle sichern. Nach Signaturvergleich das Update mit `adb install -r` aufspielen. Dieselben Slots, Ausrichtung, Steuerung und Energiespareinstellungen verwenden. Anschließend Menü, Idle, Kampagne, volle Wellen, Transformation, Champion-Aktionen, Endless und Boss Rush abspielen. Die Temperatur ist der Batteriewert, keine CPU-Temperatur. Den thermischen Status gesondert bewerten.

## APK und Regression

- **0.1.4** · dist/apk/Corridor-Slayer-Beta-0.1.4-arm64-debug.apk · 1.364.786.554 Byte. SHA-256 `3168eef47eac8d18b5252198d9a06a029aa0974049fb1e4b1de34ac11922b8ae`.
- Paket `de.corridorslayer.localbeta`, Versionscode 1024104, arm64-v8a. APK-Signatur v2 geprüft, Zertifikat identisch mit 0.1.3. 1.159 Laufzeitdateien geprüft. Die fünf geänderten Laufzeitmodule sind im privaten Archiv enthalten. Keine Modul- oder Skill-Spielstandsdateien im Paket.
- **1.058 von 1.058 Tests bestanden** mit isoliertem CS_DATA_DIR, SDL dummy und `python -B -m unittest discover -s tests -v`. Die Tests schließen Speicherstandkompatibilität und Migration ein. Das Gerät war nicht verbunden. Ein reales Update und die Überprüfung persönlicher Slots stehen aus.

### Wiederholung direkt mit beiden APKs

Die zweite Serie verwendet die jeweilige APK mit ihrem zugehörigen Quellstand. Sie lief während der Desktop-Langzeitprobe. Die Windows-Rechnerlast war deutlich höher als in der ersten Serie. Diese Zahlen sind deshalb nur innerhalb der jeweiligen Vergleichspaare sinnvoll.

| Szene | FPS 0.1.3 → 0.1.4 | 1%-Low | P95 ms | P99 ms | Max ms | CPU % | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| home | 19.3 → 35.1 | 4.2 → 5.4 | 120.7 → 38.9 | 176.9 → 54.8 | 297.5 → 315.9 | 95.1 → 131.9 | 197 → 192 |
| Dichte ×2 | 9.4 → 13.1 | 1.8 → 2.5 | 153.5 → 90.5 | 177.6 → 118.7 | 950.1 → 668.4 | 121.0 → 125.9 | 228 → 229 |
| boss | 21.4 → 25.2 | 1.8 → 2.0 | 83.6 → 67.8 | 313.8 → 249.6 | 867.7 → 824.4 | 129.3 → 130.1 | 303 → 304 |
| champion | 16.7 → 18.9 | 1.3 → 1.6 | 83.9 → 66.0 | 502.6 → 512.8 | 1036.8 → 863.0 | 129.8 → 135.9 | 247 → 241 |
| boss_rush | 17.6 → 19.4 | 1.7 → 1.6 | 79.1 → 66.5 | 411.9 → 392.4 | 866.1 → 984.8 | 126.0 → 137.1 | 225 → 222 |

Das Menü und die doppelte Gegnerdichte profitierten in dieser Wiederholung. Die unterschiedlichen Resultate der beiden Serien erlauben keine Aussage über eine dauerhaft stabile Leistung. Insbesondere das Laden einzelner Bossanimationen führt weiterhin zu langen Einzelbildern.
