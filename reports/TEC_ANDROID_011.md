# CORRIDOR SLAYER · Android-Beta 0.1.1

**Gerätestatus** · Der erste Galaxy-S22-Test mit 0.1.0 ergab laut Spieler 30–60 Sekunden Startzeit und nur ein Animationsbild alle 10–20 Sekunden. Kein Gerät wurde über ADB erkannt. Die nachfolgenden Messungen belegen den Desktop-Pfad. Ob die Zielwerte auf dem S22 erreicht werden, ist offen.

## Update

- Lokal unter `dist/apk/Corridor-Slayer-Beta-0.1.1-arm64-debug.apk` mit 1.427.173.790 Byte. SHA-256 `03d5c3f12788431b3b028319fdbbf7047a697f31f131727cda485fc5123e480f`.
- `de.corridorslayer.localbeta`, Versionscode 1024101 statt 1024100, ARM64, mindestens Android 7.0. Beide APKs mit identischem Debug-Zertifikat geprüft. Die v2-Signatur, ZIP-Ausrichtung und alle 1.158 Laufzeitdateien wurden geprüft. Der Windows-Transfer stimmt mit dem Linux-Build überein.
- **Über die vorhandene App installieren.** Die App-Daten erhalten. Das Android-Privatverzeichnis `files/corridor-slayer-beta` liegt außerhalb des bei einem Update neu entpackten `files/app`. Der Updatepfad wurde statisch geprüft. Das tatsächliche Update auf dem S22 steht aus.

## Ursache und Korrekturen

Der p4a-Start entpackte das gesamte private Archiv. Die neue APK legt 662 große Assets direkt unter `assets/cs` ab. Der SDL2-Bootstrap übergibt den APK-Pfad an Python. Kleine leere Dateieinträge erhalten die bestehende Pfadsuche. Die Bildloader lesen das benötigte Asset direkt. Das Startarchiv schrumpfte von 1.230.701.036 auf 208.795.305 Byte (−83 %). Die gesamte APK ist durch die vorberechneten Einzelbilder größer.

Die Brücke und sieben Nexus-Animationen werden beim Build in zeitindizierte JPEG-Pakete umgewandelt. Die ursprünglichen GIFs bleiben erhalten. Die Wiedergabe nutzt einen Hintergrundthread mit bis zu acht vorbereiteten Bildern und maximal 32 MiB pro aktiver Wiedergabe. Die Dekodierung eines langen GIFs und die Rekonstruktion seiner Deltas entfallen zur Laufzeit. 45 Kampagnenpakete nutzen denselben Decoder. Das SDL-Rendering verwendet auf Android eine begrenzte logische Auflösung mit erhaltenem Seitenverhältnis. Der Audiogenerator läuft weiter im Worker. Die vorhandenen Caches bleiben aktiv.

Das alte Paket enthielt keine persönlichen Spielstände. Der Beta-Launcher erzeugte lokal drei Testslots mit R1, R8 und R12 und markierte sie in `beta_initialized.json`. Das Titelmenü bietet den letzten Slot zum Fortsetzen an. Welcher Slot auf dem S22 tatsächlich aktiv war, bleibt ungeklärt. Neue Android-Installationen starten leer. Bestehende Slots werden nicht gelöscht oder zurückgesetzt. Beide APKs wurden auf Slotdateien geprüft. 0.1.1 enthält keine Online-Module und keine Internetberechtigung. Die App arbeitet offline.

## Automatisierte Desktop-Messung

Linux-VM, SDL-Dummy, leeres temporäres Profil, simuliertes Querformat 2.340 × 1.080. Gemessen wurden der Python-Start bis zum ersten Bild und 80 Menüframes nach 10 Aufwärmbildern. Die Zeit für Installation, Android-Bootstrap und die physische Anzeige ist hier nicht enthalten. Die VM-Zeiten schwanken mit der Systemlast.

| Messwert | 0.1.0 | 0.1.1 |
|---|---:|---:|
| Logische Fläche | 2.340 × 1.080 | 1.170 × 540 |
| Python-Start bis erstes Bild | 2.214 ms | 1.600 ms |
| Update je Frame, Mittel | 0,02 ms | 0,02 ms |
| Zeichnen und Präsentation, Mittel | 16,56 ms | 3,06 ms |
| Zeichnen und Präsentation, P95 | 59,89 ms | 5,94 ms |

74 gezielte Regressionstests bestanden. Ein zusätzlicher Desktop-Test las die signierten APK-Assets für Brücke, alle sieben Nexus-Ansichten, 45 Kampagnenpakete und die Idle-Grafiken von Bossen, Gegnern und Champions. Die Python-Quellen liefen dabei mit dem Desktop-Interpreter.

## Nächster S22-Test

1. Update installieren. Erststart und zweiten Start getrennt stoppen. Titel, Spielstandauswahl und aktiven Slot prüfen.
2. Im Flugmodus Menü, Nexus und eine Mission jeweils mindestens 30 Sekunden laufen lassen. Diagnoseanzeige in den Einstellungen aktivieren. Drehung, Touch und Rückkehr nach Hintergrundpause prüfen.
3. Das private `beta.log` enthält alle fünf Sekunden FPS, P95, Maximalzeit und RAM. Update, Rendering, Präsentation, Animationsdekodierung, Bildzugriffe und Audioerzeugung werden bei Aktivität getrennt als Mittelwert/Maximum in Millisekunden protokolliert. Der Start protokolliert Bootstrap, Python-Import, Initialisierung und erstes Bild. Für eine Auswertung per autorisiertem ADB den folgenden Befehl verwenden.

```powershell
adb shell run-as de.corridorslayer.localbeta cat files/corridor-slayer-beta/beta.log
```

Ziele für das S22 bleiben ein Start möglichst unter zehn Sekunden, mindestens 30 FPS und keine regelmäßigen mehrsekündigen Blockaden. Der Desktop-Test ersetzt diese Abnahme nicht.
