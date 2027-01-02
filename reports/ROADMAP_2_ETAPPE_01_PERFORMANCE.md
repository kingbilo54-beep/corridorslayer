# Roadmap 2 · Etappe 1 · R2-01, TEC-09 und TEC-10

**Status** · Geräteabnahme ausstehend. Der S22-Vergleich ergänzt die Windows-Tests; späte Kampfszenen erreichen noch keine stabile Bildrate. Keine Änderungen an Spielregeln, Ressourcen, Ausrüstung, Animationstiming oder Gegnerwerten.

## Ausgangslage

Projektstand f9c6c08, Arbeitsbranch codex/combat-campaign-revamp. Die APKs 0.1.2 und 0.1.3 wurden gegen die dokumentierten SHA-256-Werte geprüft. Neun lokale S22-Protokolle wurden bytegleich nach dist/r2-01/20270101-205158 gesichert. Zu Beginn meldete ADB keine verbundenen Geräte. Nach USB-Abbrüchen wurde das S22 per WLAN gekoppelt. Die vorhandene Installation 0.1.2 wurde anhand der SHA-256-Prüfsumme identifiziert. Die Geräteprotokolle wurden vor dem Update kopiert. Alle zwölf persönlichen Spielstandsdateien wurden vor und nach jedem Test anhand ihrer Prüfsummen verglichen.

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
- **1.058 von 1.058 Tests bestanden** mit isoliertem CS_DATA_DIR, SDL dummy und `python -B -m unittest discover -s tests -v`. Die Tests schließen Speicherstandkompatibilität und Migration ein. Dieser Testlauf erfolgte vor der WLAN-Kopplung. Der Gerätevergleich ist unten dokumentiert.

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

## Desktop-Langzeitprobe

Der 30-minütige Idle-Test lief mit dem Android-Assetbestand von 0.1.3, dem damaligen optimierten Python-Code und dem regulären 60-FPS-Takt. In 1.800 Sekunden entstanden 46.382 Frames, im Mittel 25,77 FPS. Die 60 Messfenster von je 30 Sekunden erreichten 12,4–55,9 FPS, P95 24–127 ms, P99 33–223 ms und maximal 269 ms. Das RSS lag zwischen 98,8 und 249,4 MiB und endete bei 101,2 MiB. Es gab keinen fortlaufenden Anstieg. Parallel liefen Build, Regression und Vergleichsproben. Die Bildrate schwankte auch nach deren Ende. Die Messung belegt weder ein stabiles 60-FPS-Niveau noch ein Langzeitverhalten auf dem Smartphone.

## Galaxy S22 · WLAN-ADB

Die Kopplung erfolgte mit dem per mDNS bestätigten S22. Die Übertragung über USB war mehrfach abgebrochen. Per WLAN wurden beide APKs vollständig übertragen und vor der Installation auf dem Telefon per SHA-256 verifiziert. Die ursprüngliche Installation 0.1.2 war mit dem erwarteten Signaturschlüssel kompatibel. Die Updates erfolgten ohne Deinstallation. Der temporäre Teststart verwendete ein isoliertes Profil im privaten Cache. Nach jedem Lauf wurden die Original-Einstiegsdatei bytegenau wiederhergestellt und alle zwölf persönlichen Spielstandsdateien erneut verglichen. Alle Prüfsummen stimmten.

Beide Läufe nutzten dasselbe Galaxy S22, denselben Seed 120, dieselbe Startausrüstung, die gleiche Reihenfolge und die gleiche Zeichenfläche (540 × 1170, Android-Fenster 1080 × 2340). Das Testprogramm zeichnete ohne FPS-Limit je acht Sekunden Menü und Idle sowie zehn Sekunden S1/1 mit festem Simulationsschritt 1/30 s. Die Auslastung und die Zahl der Simulationsschritte variieren deshalb mit den FPS. Der thermische Status stieg von 0 bei 0.1.3 auf 1 bei 0.1.4. Die Batterietemperatur lag vor der ersten Übertragung bei etwa 31 °C und am Ende des zweiten Tests bei 36,6 °C. Die Temperatur ist eine Störgröße. Die Differenz lässt sich nicht vollständig dem Code zuschreiben.

| Szene | FPS | 1%-Low | P95 ms | P99 ms | Max ms | CPU % | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| menu | 62.28 → 44.15 | 12.08 → 10.43 | 32.23 → 29.37 | 39.48 → 35.55 | 233.09 → 272.71 | 167.52 → 167.55 | 364.14 → 350.92 |
| idle | 49.86 → 39.07 | 5.23 → 4.17 | 69.16 → 89.32 | 76.18 → 93.67 | 358.28 → 447.91 | 105.06 → 104.81 | 380.64 → 423.28 |
| S1/1 | 34.25 → 27.19 | 8.29 → 7.04 | 85.22 → 113.14 | 110.42 → 125.15 | 141.68 → 165.34 | 170.84 → 180.82 | 440.31 → 431.88 |
| menu-profile | 45.19 → 33.25 | 25.28 → 18.49 | 29.62 → 42.25 | 37.79 → 53.16 | 41.75 → 55.03 | 166.99 → 170.57 | 445.61 → 432.12 |
| S1/1-profile | 41.25 → 33.31 | 27.17 → 23.29 | 30.70 → 38.23 | 33.98 → 42.94 | 40.05 → 42.94 | 162.80 → 169.25 | 441.82 → 413.88 |

Das Menü erreichte in 0.1.4 niedrigere P95/P99-Werte, aber weniger Durchsatz. Idle und Kampf fielen bei den wesentlichen Kennzahlen zurück. In S1/1 benötigte das Update im Mittel 1,25 → 1,57 ms, die Darstellung einschließlich Präsentation 27,91 → 35,16 ms. Davon entfielen 2,05 → 2,33 ms auf die Präsentation. Es waren bis zu drei Gegner und ein Projektil aktiv. Die Effektspitze betrug 11 → 0 Partikel. Die Profilfenster sind separate, durch Instrumentierung belastete Messungen.

### Profil und gezielte Korrekturen

Der erste S1/1-Profillauf in 0.1.4 zeigte für Blits 11,01 ms pro Frame, Rotation 3,95 ms, Füllen 2,62 ms und Schrift-Rendering 1,56 ms. Eine erneute Probe mit 240 identischen Simulationsschritten und aktiviertem Textcache lokalisierte die folgenden Kosten.

| Aufruf | ms pro Frame |
|---|---:|
| Skalierung neuer Gegnerframes in normal_enemy_assets._scaled_frame | 19,59 |
| Hintergrundbild auf die Zeichenfläche kopieren | 6,54 |
| Virtuelle Zeichenfläche um 90° drehen | 4,56 |
| Display-Flip | 3,01 |
| Füllen | 2,68 |
| Neon-Text blitten | 2,62 |
| Gedrehtes Bild auf die Display-Surface kopieren | 0,85 |

Die Skalierung fällt auf Cache-Fehlgriffen an. Sie ist nicht dauerhaft pro Frame zu erwarten. Die per Aufruf gemessenen Kosten waren auf dem S22 beim Lancer 37,5 ms mit SDL und 7,5 ms mit Pillow, beim Interceptor 35,3 und 7,1 ms. Die beiden Wege lieferten identische Zielabmessungen. Die kleine Skitter-Zelle blieb bei 1,8 ms. Eine Probe mit der schnelleren Skalierung, aktiviertem Textcache und 240 Schritten erreichte 33,2 FPS, P95 46,0 ms, P99 47,8 ms und maximal 52,0 ms. Der isolierte Test ersetzt keine vollständige Abnahme.

Die Textcache-Löschung war versehentlich bei jedem Frame aktiv. Die korrigierte Variante hält die Labels bis zum Auflösungswechsel. In zwei 120-Frame-Fenstern mit Korrektur gab es 1.920 Wiederverwendungen und acht Cache-Fehlgriffe. Die Schriftkosten sanken von rund 1,5–1,7 auf 0,5 ms. Die nachfolgenden Änderungen an ui_kit.py und normal_enemy_assets.py sowie zusätzliche Regressionstests betreffen diese beiden nachgewiesenen Engpässe. Die bestehende Grafikqualität, Positionsberechnung und Trefferlogik bleiben erhalten.

Die mobilen Boss-, Champion-, Endless- und Boss-Rush-Szenarien, die höheren Dichten und der 30-Minuten-Lauf auf dem S22 stehen weiterhin aus. Die eigene Geräteabnahme bleibt offen. Der nächste Prüfpunkt ist der direkte Querformatpfad, weil die aktuelle Hochformatdarstellung jeden Frame rotiert und erneut kopiert.

### Bildkopien auf dem S22

Ein weiterer isolierter Vergleich verwendete zehn echte Hintergrundbilder mit 1170 × 540 Pixeln und je vier Blits. Das RGB-Format aus 0.1.4 kostete 3,02–3,32 ms je Blit, nach einmaliger Konvertierung ins 32-Bit-Zielformat 0,10–0,13 ms. Die Herstellung der konvertierten Oberfläche kostete 5,03–5,29 ms gegenüber rund 2,2 ms für die RGB-Fläche. Im Gesamtvergleich mit 150 Schritten pro Fenster sank die Blit-Zeit von 9,09 und 7,65 ms auf 5,57 und 5,58 ms. Die Bildschirm- und Decoderlast schwankten während der Probe. Die Konvertierung ist als nächste gezielte Optimierung vorgesehen. Sie benötigt rund ein Drittel mehr Pixelpuffer und muss mit dem begrenzten Hintergrundcache zusammen geprüft werden.

### Testbuild 0.1.5

Die beiden gezielt gemessenen Korrekturen für Gegner-Resampling und Textcache sind im signierten Testbuild 0.1.5 enthalten. Das Hintergrundformat entspricht 0.1.4. Der Android-Build enthält 1.159 geprüfte Laufzeitdateien und dasselbe Zertifikat wie 0.1.4. Versionscode 1024105, Paket de.corridorslayer.localbeta, arm64-v8a. Die vollständige Regression bestand mit 1.060 Tests. Die lokalen Testdaten wurden getrennt von persönlichen Profilen erzeugt.

APK `dist/apk/Corridor-Slayer-Beta-0.1.5-arm64-debug.apk` · 1.364.786.462 Byte · SHA-256 `ab30489337d8f0739f1380934a93c1dea37c989220767667b40a47f9b6dc9106`.

### S22 · 0.1.5

Auch diese APK wurde vor dem Update per SHA-256 auf dem Telefon verifiziert. Die zwölf Spielstandsdateien und der App-Einstieg blieben bytegleich. Die normalen Messfenster waren dieselben wie bei 0.1.3 und 0.1.4. Der thermische Status wechselte von 0 vor dem Start auf 1 im Test.

| Szene | FPS | 1%-Low | P95 ms | P99 ms | Max ms | CPU % | RSS MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| menu | 42.93 | 10.15 | 29.73 | 36.73 | 280.08 | 168.60 | 358.38 |
| idle | 60.48 | 6.35 | 27.55 | 29.14 | 444.65 | 105.49 | 387.43 |
| S1/1 | 42.18 | 13.18 | 46.94 | 60.44 | 106.06 | 177.81 | 441.30 |
| menu-profile | 29.90 | 18.86 | 45.40 | 52.18 | 53.86 | 169.00 | 456.35 |
| S1/1-profile | 33.77 | 24.71 | 37.22 | 40.37 | 40.57 | 167.27 | 440.20 |
| champion | 9.65 | 5.18 | 175.95 | 193.13 | 193.13 | 181.99 | 404.00 |
| endless | 8.81 | 4.66 | 181.63 | 214.44 | 214.44 | 186.04 | 424.16 |
| boss-rush | 10.04 | 1.37 | 157.37 | 729.16 | 729.16 | 182.94 | 428.15 |

Das Menü blieb bei 42,9 FPS. Idle und S1/1 verbesserten sich gegenüber 0.1.4. In S1/1 sank P99 von 125,1 auf 60,4 ms. Die späten Szenen nutzten den dritten isolierten Betaslot. Zwei Champion-Aktionen wurden ausgelöst. Die Stichprobe erreichte nur die erste Bossform. Die drei späten Szenen waren mit rund 9–10 FPS praktisch unspielbar.

Das Profil zeigte im Champion-Kampf 54,6 ms pro Frame für das Schildbild, in Endless 58,7 ms und in Boss Rush 50,4 ms. Die pulsierende Grafik benötigte 14 Durchmesser. Die bisherige gemeinsame Bildablage wurde bei mehr als zwölf Einträgen geleert. Dadurch wurden die Größen ständig neu berechnet. Ein isolierter Versuch mit einem eigenen 16er-Cache und dem schnelleren Resize-Pfad erreichte 419 Cache-Treffer bei 14 Fehlgriffen. Die instrumentierten Proben stiegen von 8,6 auf 14,1 FPS, von 8,0 auf 18,7 FPS und von 8,3 auf 17,9 FPS. Die Maxima blieben hoch. Die Messung belegt den Engpass, aber noch keine ausreichende Leistung.

### 0.1.6 · Nachgewiesene Renderkosten

Der Schild besitzt nun einen eigenen begrenzten Cache. Puls, Durchmesser, Deckkraft und Zeichenreihenfolge bleiben erhalten. Die Hintergrundframes werden im Android-Decoder einmal auf 32 Bit konvertiert. Die Cachegrenze berücksichtigt bereits vier Bytes pro Pixel. Die Regression prüft die Wiederverwendung der 14 Größen trotz anderer Cache-Leerungen sowie die Farbgleichheit des Hintergrunds.

**Build und Tests** · 1.061 von 1.061 Regressionstests bestanden. 35 gezielte Tests für die Änderungen an Bildpfaden, UI und APK. Der signierte Build enthält 1.159 geprüfte Laufzeitdateien. APK `dist/apk/Corridor-Slayer-Beta-0.1.6-arm64-debug.apk` · 1.364.786.950 Byte · SHA-256 `64ae788131682a6adfad19ee5c6d3cb1ae29be81ea7b72727d3304bab7ccaff1`. Paket und Signatur entsprechen dem bisherigen Beta-Kanal.

**Installationsstand** · Das S22 hat 0.1.6 über WLAN als Update erhalten. Die SHA-256-Prüfsumme der tatsächlich installierten APK stimmt mit dem lokalen Build überein. Das Entpacken ist abgeschlossen. Die zwölf Spielstandsdateien sind bytegleich. Das Gerät wechselte beim Start in den Ruhezustand. Für weitere Messungen muss es entsperrt und aktiv bleiben. Die Live-Messungen von 0.1.6 sind unten dokumentiert; die Abnahme bleibt offen.

### S22 · 0.1.6 und isolierte Renderproben

Die installierte 0.1.6 wurde per Paketversion und APK-Prüfsumme identifiziert. Alle Proben liefen auf dem SM-S901B mit SDL-Logikauflösung 540 × 1170 im Hochformat, Bildschirm 1080 × 2340. Der thermische Status lag zu Beginn bei 0 und stieg zeitweise auf 1. Die zwölf persönlichen Spielstandsdateien stimmten nach jedem Lauf bytegenau mit den zuvor gesicherten Prüfsummen überein. Sämtliche unten genannten Kämpfe verwendeten **isolierte temporäre Beta-Profile**; die Messschleife lief ohne FPS-Begrenzung und ist kein manueller 60-FPS-Spieltest.

| Szene | 0.1.5 FPS / P95 ms | 0.1.6 FPS / P95 ms | 0.1.6 P99 / Maximum ms |
|---|---:|---:|---:|
| Menü | 42,9 / 29,7 | 87,6 / 17,3 | 22,6 / 247,9 |
| Idle | 60,5 / 27,6 | 102,6 / 16,3 | 18,7 / 280,6 |
| S1/1 | 42,2 / 46,9 | 75,7 / 28,1 | 68,5 / 115,9 |
| Champion-Kampf | 9,6 / 175,9 | 22,9 / 74,4 | 401,4 / 507,8 |
| Endless | 8,8 / 181,6 | 36,9 / 41,1 | 56,2 / 137,2 |
| Boss Rush | 10,0 / 157,4 | 31,3 / 46,4 | 398,3 / 463,4 |

Champion-Aktionen wurden ausgelöst; der kurze Lauf erreichte nur die erste Bossform. Die späten Szenen zeigen noch lange Einzelbilder und liegen deutlich unter dem angestrebten stabilen 60-FPS-Niveau. Die 1%-Lows in Champion/Endless/Boss Rush betrugen 2,2/11,3/2,3 FPS. Eine höhere Dichte von 1,0/1,5/2,0 ergab 28,0/33,6/31,9 FPS; die nicht monotone Folge zeigt Warm-up- und Szeneneffekte, keine Leistungssteigerung durch mehr Gegner.

Das Funktionsprofil der späten Szenen erfasste allein für **Surface.blit** bis 16,2 ms je Frame im Championfenster, für wiederholtes **Font.render** rund 1,7–2,1 ms und für die Bildschirmrotation rund 1,2–1,6 ms. Der Kampfhintergrund wurde im Worker dekodiert. Ein direkter Vergleich von 16 echten Frames auf dem S22 ergab für Pillow mit passender Skalierung im Mittel 24,5 ms und für SDL_image plus Smoothscale 218,6 ms pro Frame. Ein Wechsel zu SDL wäre damit ein massiver Rückschritt. Die Decoderkosten fallen im Worker an und dürfen nicht als zusätzliche Main-Thread-Framezeit zur Renderzeit addiert werden.

Ein temporärer Querformat-Gegenversuch zeigte eine direkte Zeichenfläche von 1170 × 540 ohne Frame-Rotation, aber keinen verlässlichen Gesamtgewinn: S1/1 62,5 FPS und P95 35,0 ms. Die originalen Systemwerte für automatische Rotation (1) und Benutzerausrichtung (0) wurden direkt danach wiederhergestellt.

Eine **isolierte Laufzeitprobe, noch keine neue APK**, nutzte den gemeinsamen Textcache für statische zweizeilige HUD-Buttons. Bei identischem Probeaufbau sanken die mittleren Renderzeiten von 42,4 auf 38,3 ms (Champion), 25,8 auf 21,2 ms (Endless) und 30,7 auf 27,3 ms (Boss Rush). Die Ergebnisse sind durch thermischen Zustand und Kampfverlauf beeinflusst; die direkte Kostenursache wurde durch 3.000 Cache-Treffer bei 1.000 wiederholten Beschriftungen belegt. Der Spielcode verwendet den Cache nun auch in diesem Buttonpfad. Ein Pixelvergleich der alten und neuen Ausgabe war bei 960 × 540, 1280 × 720 und 540 × 960 bitgleich.

**Noch offen:** länger zusammenhängender S22-Lauf mit schweren Kampfszenen, durchgehender Temperaturmessung, Bossphasenwechsel und manueller Kontrolle von Animation und Frame-Pacing. R2-01, TEC-09 und TEC-10 bleiben bis zur erfolgreichen Geräteabnahme offen.

### Testbuild 0.1.7

Die gemessene Wiederverwendung der zweizeiligen HUD-Glyphen ist im signierten ARM64-Testbuild 0.1.7 enthalten. Die APK enthält 1.159 geprüfte Laufzeitdateien; Paket-ID und Debug-Zertifikat sind unverändert. `dist/apk/Corridor-Slayer-Beta-0.1.7-arm64-debug.apk` hat 1.364.786.578 Byte und SHA-256 `f1b3fb40482ca946cac2a143ca41ede662f7dbfbf7d5df33a382c2c040b841f3`. Auf dem S22 wurde genau diese APK mit `pm install -r` erfolgreich als Update installiert; Version 0.1.7 und die Prüfsumme der installierten `base.apk` stimmen überein. Alle zwölf persönlichen Spielstandsdateien sind danach unverändert.

Der erste vollständige Windows-Testlauf fand drei **vorbestehende** Lizenz-Prüfsummenabweichungen: zwei durch CRLF im Checkout und eine abweichende Bangers-Lizenzdatei. Die Dateien wurden bytegenau auf die bereits in `ui_fonts/sources.json` dokumentierten Originalquellen gebracht; Git-Attribute erhalten diese Bytes künftig plattformübergreifend. Der gezielte UI-Test bestand mit 5/5, der danach wiederholte vollständige Regressionstest mit **1.061/1.061**.

### S22 · 0.1.7-Kurzproben

Alle Werte stammen aus automatisierten, ungebremsten Proben mit isolierten Profilen. Paketversion und APK-Prüfsumme wurden auf dem S22 bestätigt; der reguläre App-Einstieg und die zwölf persönlichen Slot-Dateien blieben unverändert.

| Szene | 0.1.6 FPS / P95 ms | 0.1.7 FPS / P95 ms | 0.1.7 P99 / Maximum ms |
|---|---:|---:|---:|
| Menü | 87,6 / 17,3 | 92,7 / 16,5 | 20,3 / 239,8 |
| Idle | 102,6 / 16,3 | 104,3 / 16,0 | 20,2 / 269,3 |
| S1/1 | 75,7 / 28,1 | 78,0 / 25,1 | 69,5 / 112,7 |
| Champion-Kampf | 22,9 / 74,4 | 27,3 / 57,2 | 336,5 / 427,8 |
| Endless | 36,9 / 41,1 | 47,9 / 33,3 | 42,7 / 110,5 |
| Boss Rush | 31,3 / 46,4 | 35,7 / 45,2 | 304,1 / 416,6 |

Das HUD-Caching verbessert insbesondere Endless; die langen Frames in Bosskämpfen bleiben ein offener Mangel.

### S22 · 30 Minuten Idle-Kampf mit 0.1.7

Der automatisierte Lauf verwendete ein **isoliertes Testprofil**, einen auf 60 FPS begrenzten Renderpfad und den tatsächlichen Idle-Kampf. Das vollständige Geräteprotokoll enthält 60 aufeinanderfolgende 30-Sekunden-Fenster und endet nach 1.800,6 Sekunden regulär mit `done: true`. Die zwölf persönlichen Spielstandsdateien wurden nach dem Lauf erneut gehasht und sind bytegleich. Die vom Spieler gemeldeten rund 30 Minuten ohne Absturz sind eine **separate manuelle Beobachtung**; dafür liegt kein entsprechender durchgehender FPS-Trace vor.

| Kennzahl | Ergebnis auf dem S22 |
|---|---:|
| Durchschnitt über 30 Minuten | 60,1 FPS |
| Erste / letzte fünf Minuten | 61,3 / 53,8 FPS |
| Schwächstes 30-Sekunden-Fenster | 51,0 FPS |
| Fenster mit weniger als 60 FPS | 15 von 60 |
| Höchste P95- / P99-Framezeit je Fenster | 21 / 23 ms |
| Längstes Einzelbild | 295 ms, im ersten Fenster |
| RAM zu Beginn / Spitze / Ende | 388 / 402 / 122 MiB |
| CPU im ersten / letzten Fenster | 81,8 / 106,7 % eines Kerns |
| Spitzenlast im Idle | 13 Gegner, 1 Projektil, 12 Partikel |

Der Rückgang der Bildrate gegen Ende ist messbar; seine Ursache ist durch diesen Trace noch nicht belegt. Ein fortlaufender RAM-Anstieg liegt nicht vor. Temperaturwerte wurden nur bis Minute 3 gesichert (zuletzt 33,4 °C Batterietemperatur, Thermostatus 0) und erlauben keine Aussage über thermische Drosselung am Ende. Der Lauf bestätigt Stabilität für diesen Idle-Ablauf, nicht für volle Bosskämpfe, große Wellen oder sämtliche manuellen Spielsituationen. Insbesondere die kurzen Champion- und Boss-Rush-Proben mit P99-Werten über 300 ms verhindern weiterhin die Abnahme von R2-01, TEC-09 und TEC-10.
