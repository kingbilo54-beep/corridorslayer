# Android · Galaxy S22 · TEC-09 und TEC-10

**Gerät** · Samsung Galaxy S22 SM-S901B, Test per autorisiertem USB-ADB. Die vorhandenen Protokolle von 0.1.1 wurden vor jedem neuen Test über `run-as` gelesen. Die Testläufe verwendeten einen separaten Datenordner im privaten App-Cache, ein frisch angelegtes Profil, S1/1 und Zufallsstart 120. Der temporäre Einstieg wurde nach dem Test bytegleich wiederhergestellt. Persönliche Dateiinhalte und Gerätekennungen sind aus dem Bericht ausgeschlossen.

## Befund am Gerät

Die ursprüngliche Sitzung protokollierte 4.326 ms Android-Bootstrap und 3.342 ms Python bis zum ersten Frame. Die Messpunkte überlappen teilweise. Im Querformat betrug die Fenstergröße 2.340 × 1.080 und die Zeichenfläche 1.170 × 540. Im Titel lagen die acht Fünfsekundenfenster bei median 56 FPS, im Menü bei 15,1 FPS und im Kampf bei 4,8 FPS. Die längste gemessene Unterbrechung betrug 4.057 ms.

| Kampf · 0.1.1 | Median der acht Messfenster |
|---|---:|
| Update | 2,67 ms |
| Zeichnen | 200,94 ms |
| Präsentation | 4,73 ms |
| Animationsdekodierung im Worker | 627,95 ms pro Bild |
| Audiogenerierung im Worker | 77,09 ms pro Block |
| Bildzugriff aus der APK | 1,73 ms pro Zugriff |
| RAM (RSS) | 410 MiB |

Der SDL-Renderer meldete `opengles2` mit Flags 10 (beschleunigt, Renderziele). Die GPU präsentiert die Fläche. Pygame mischt die einzelnen Oberflächen auf der CPU. Der thermische Status betrug bei der Messung 0. In einem Vergleichslauf lag die Prozesslast bei 156–185 % einer CPU, einschließlich Hintergrundthreads. Die CPU-Prozentwerte beziehen sich auf einen Kern.

## Einzelmessungen und Änderungen

| S22-Probe | Bisher | Alternative |
|---|---:|---:|
| Vollbild-Alpha, 1.170 × 540 | 38,6–40,6 ms | SDL2-Alpha 2,5–3,4 ms |
| Nexus-JPEG, 960 × 540 | 55–56 ms | Pillow 7–9 ms |
| Skalierung 960 × 540 auf 1.170 × 658 | 256–257 ms | Pillow bilinear 25 ms |
| Brückenbild, JPEG 640 × 360 | 23–26 ms | Pillow warm ca. 3 ms |
| Lesen eines Brückenframes aus APK | 0,01–1,23 ms | unverändert |

Der reine Vergleich mit nächstem Nachbarn benötigte rund 3 ms. Für die optische Qualität bleibt die bilineare Interpolation erhalten. Die erste Version der Korrektur aktivierte SDL2-Alpha vor dem Pygame-Import und dekodierte und skalierte die Hintergrundbilder in Pillow. Die erste Kampagnenansicht lud zusätzlich ein großes statisches Ersatzbild synchron und kostete 1.492 ms. Bei laufendem Android-Worker entfällt diese Doppelarbeit. Die bestehende Hintergrunddarstellung überbrückt die kurze Wartezeit. Ein echter Dekodierfehler nutzt weiterhin den Fallback.

Die Schiffsaufbereitung dauerte in der ersten Variante 960 ms. Die tatsächliche Zeichenbreite beim Vorbereiten und die schnellere Skalierung großer Flächen reduzierten diese Probe auf 495 ms. Die vorherige Nachberechnung der Rumpfebenen im ersten Frame fiel von 540 ms auf unter eine Millisekunde. Einzelne Gegnerclips benötigen beim ersten Laden weiterhin Zeit. Alle Animationen, Effektarten und Originaldateien bleiben erhalten.

Die Messung ohne Audio verbesserte die ursprüngliche Kampfrate nur von 10,8 auf 11,9 FPS. Ohne Hintergrund waren es 12,5 FPS. Diese aufeinanderfolgenden Proben mit fortschreitender Mission sind eine Eingrenzung, keine isolierte Kausalitätsmessung. Der Ton blieb in der korrigierten Variante aktiv.

## Zeitbasis

Der alte Hauptloop begrenzte jedes Frameintervall auf 50 ms. Bei 5 FPS liefen damit rund 250 ms Spielzeit pro realer Sekunde ab. Das betraf auch den Gegneranflug, Projektilbewegung, Cooldowns und Animationsuhren. Die Android-Schleife arbeitet jetzt in Teilschritten von höchstens 1/30 s und verarbeitet bis zu 250 ms pro Frame. Das schützt vor unbeschränktem Nachholen nach langen Unterbrechungen. Bei längeren Blockaden kann weiterhin Spielzeit verloren gehen. Desktop-Timing und Kampfformeln bleiben erhalten.

## Prüfung

Die erste kontrollierte S22-Probe mit 0.1.1 lief im Hochformat mit gedrehter Zeichenfläche. In 5,40 s vergingen 2,00 s Simulation. Im zweiten Kampffenster ergaben sich 12,1 FPS. Die korrigierte Laufzeit erreichte im gleichen Szenario 42,9 und 43,5 FPS über je sechs Sekunden. Die Simulation lief jeweils 5,98 s. Die P95-Zeit von 35–36 ms zeigt verbleibende Einbrüche. 115 gezielte Regressionstests bestanden. Die signierte Version wurde anschließend per ADB als Update installiert.

## Signierte Beta 0.1.2 · S22 nach dem Update

Paket `de.corridorslayer.localbeta`, Versionscode 1024102, unverändertes Debug-Zertifikat. APK lokal unter `dist/apk/Corridor-Slayer-Beta-0.1.2-arm64-debug.apk` (1.427.174.826 Byte). SHA-256 `546b58c00352211a2f1e0b6e5afbf2536c26644af239bbdf93680a3218264749`. Der APK-Inhalt und die Signatur wurden geprüft. Die 12 Dateien im persönlichen Speicherbereich waren vor und nach den Tests bytegleich. Die Testdaten lagen ausschließlich im separaten Cache.

Der Erststart nach dem Update protokollierte 4.054 ms für den Android-Bootstrap und 2.834 ms Python bis zum ersten Bild. Im Titel wurden in zwei Fünfsekundenfenstern 49,5 und 48,4 FPS gemessen. Die aktive Hintergrundanimation dekodierte dabei 92 und 83 Bilder. Die Paketversion wurde auf dem Gerät geprüft. Für die automatisierte Mission diente ein temporärer Einstieg mit den installierten Modulen ohne Quellcode-Overrides. Er wurde danach zurückgetauscht.

| Abschnitt | FPS | P95 in ms | Maximum in ms | Simulation / Realzeit in s |
|---|---:|---:|---:|---:|
| Menü | 43,9 | 33,78 | 258,01 | 4,99 / 5,03 |
| S1/1, erstes Fenster | 43,3 | 32,95 | 245,13 | 5,98 / 6,01 |
| S1/1, zweites Fenster | 39,9 | 39,27 | 161,65 | 10,00 / 10,02 |
| S1/1, drittes Fenster bis Stufenabschluss | 41,1 | 38,76 | 205,43 | 9,99 / 10,02 |
| Abschlussanzeige | 32,1 | 35,46 | 41,16 | 9,99 / 10,03 |

Im mittleren Kampffenster brauchte die Dekodierung im Mittel 21,95 ms pro Bild für 201 Bilder. Das Lesen der Bilddaten beanspruchte ca. 0,54 ms je Zugriff. Der Prozess nutzte 161 % eines CPU-Kerns. Die eigentliche Mission endete nach 25,11 s. Die drei Kampffenster umfassen 1.072 Frames und im Mittel 41,2 FPS. Die Messung schließt auch die kurze Zeit nach dem Sieg im dritten Fenster ein.

**Framerateprüfung** · Der echte PvE-Updatepfad auf dem Gerät erhielt jeweils eine Sekunde in Schritten mit 5, 10, 30 und 60 FPS. In allen vier Fällen legte der Eye-Gegner 42,289 Welteinheiten zurück, das Projektil 550, der Schild-Cooldown sank von 5 auf 4 s und die Kampfuhr zeigte 1 s. Die Animation arbeitet mit der fortgeschriebenen Zeit und den ursprünglichen Framezeiten. Die Bildwiedergabe hängt weiterhin von der verfügbaren Dekodierleistung ab.

**Offene Abnahme** · Das Ziel von 30 FPS im Mittel ist für diesen frühen Test erfüllt. Die P95-Zeit überschritt 33,3 ms in zwei Kampffenstern. Die Stabilität bei späteren Bossen, mehreren gleichzeitigen Effekten und längeren Sitzungen ist offen. TEC-09 und TEC-10 bleiben daher offen. Als nächster begrenzter technischer Schritt sollten erstmals benötigte Gegnerclips vor dem Auftreten vorbereitet und große, häufig wiederkehrende Oberflächen als SDL-Texturen zwischengespeichert werden. Die Messungen rechtfertigen keinen vollständigen Engine-Wechsel.
