# CORRIDOR SLAYER · Lokale Beta für Windows und Android

**Aktuelles Android-Update** · [Version 0.1.2 und S22-Messungen](TEC_ANDROID_S22.md). [Vorheriger Stand 0.1.1](TEC_ANDROID_011.md). Die nachfolgenden Android-Messungen und Paketdaten beziehen sich auf Version 0.1.0.

**Stand** · Windows x64 als startbarer Ordner, Android als signierte ARM64-Debug-APK 0.1.0. Die Windows-Tests wurden im SDL-Dummy-Modus ausgeführt. Die Android-Prüfung verwendete den Desktop-Interpreter mit simuliertem Android-Speicher und SDL-Ereignissen. Die APK wurde unter Linux gebaut und statisch geprüft. Gerätewerte und manuelle Langzeitabnahme stehen aus.

## Windows starten

Im Projektstamm in PowerShell ausführen. Der Ordner enthält Python und die Laufzeitbibliotheken. Zum Weitergeben den ganzen Ordner kopieren.

```powershell
.\dist\windows\Start.cmd
```

Alternativ im Explorer auf Start.cmd doppelklicken. Das Spiel schreibt ausschließlich in **%LOCALAPPDATA%\Corridor Slayer Beta**. Die persönlichen Slots unter %APPDATA%\Corridor Slayer und alte Dateien im Projekt bleiben getrennt. Beim Neustart bleiben bereits veränderte oder gelöschte Testslots erhalten.

## Drei Testprofile

Beim ersten Start werden drei unabhängige Slots angelegt. Über **Spielstand laden** auswählen. Die Profile sind synthetische Testdaten mit gültigen Ausrüstungsgrenzen und Nexus-Rängen.

| Slot | Ausgangspunkt | Geeignete Prüfungen |
|---|---|---|
| 1 · Earlygame | L1, R1, K1, 0 Credits, 1/1 | Tutorial, erste Mission, erste Käufe, Idle und Quests |
| 2 · Midgame | L24, R8, K8, P11, 8/1, 24 SP Arsenal | Werft, Nexus, Hangar und Kommandozentrale, Boss, Endless |
| 3 · Endgame | L60, R12, K15, P27, NG+10, 90 SP, fünf Champions | Interior, Forschung, Fertigung, Modi, Bruchgalaxie, Nullpunkt Hoch |

Slot 3 enthält vorangegangene Gebietsabschlüsse für den Zugang zu Nullpunkt Hoch. Einzelne Modusrouten und Forschung müssen regulär freigeschaltet werden. Die drei Slots teilen keine Wallet und keine Belohnungsquittungen.

## Diagnose

Im Hauptmenü **System → Diagnose** antippen. Ein zweites Antippen schaltet die Anzeige aus. Die Diagnose ist unabhängig vom Entwickler-Debugmodus. Sie zeigt FPS aus der mittleren Bilddauer, mittlere Framezeit und P95 über maximal 180 Bilder sowie den residenten Prozessspeicher in MiB. Aktualisierung alle 0,5 s, Protokoll im Abstand von fünf Sekunden. Pausen über eine Sekunde gehen nicht in die Statistik ein. Der Speicherwert umfasst den Prozess, keine gesonderte GPU-Messung.

Die Beta schreibt Warnungen, unbehandelte Ausnahmen und Messwerte in **beta.log** im Beta-Datenordner. Die Datei rotiert bei 1 MiB mit zwei Sicherungen. Auf Android liegt der Ordner unter **ANDROID_PRIVATE/corridor-slayer-beta**.

## Reproduzierbare lokale Pakete

Git LFS installieren und alle Laufzeitobjekte beziehen. Der Packager prüft die ausgewählten Dateien auf fehlende Inhalte, LFS-Zeiger und unvollständige Hintergrundindizes. Jeder Build benötigt einen neuen Zielordner. Die Paketlisten stehen jeweils in beta_manifest.json. Die Dateien unter dist sind lokale Ausgaben.

```powershell
git lfs pull
python -B tools/build_beta.py windows dist/windows-neu
python -B tools/check_beta.py windows dist/windows-neu
```

Windows verwendet CPython 3.14.6 x64 mit geprüfter SHA-256-Summe und festgelegten Windows-Wheels. Für den Paketbau werden Python mit pip, pygame-ce und Pillow benötigt. Die Laufzeit bringt pygame-ce, NumPy, Pillow, openpyxl, et-xmlfile sowie ImageIO mit FFmpeg mit. Der normale Quellstart bleibt über main.py verfügbar.

### Android · Linux x86-64

Voraussetzungen sind ein Linux-Checkout mit echten LFS-Dateien, Python 3.12 mit venv, JDK 17, Android Command-line Tools sowie die nativen Buildwerkzeuge für python-for-android. Verwende ein Linux-Dateisystem. Die Anleitung setzt voraus, dass ANDROIDSDK auf das SDK und JAVA_HOME auf das JDK zeigen. [Python-for-Android](https://python-for-android.readthedocs.io/en/latest/quickstart.html) · [Android SDK und NDK](https://developer.android.com/studio/projects/install-ndk)

```bash
# Ubuntu 24.04
sudo apt install git git-lfs zip unzip openjdk-17-jdk-headless python3-venv python3-dev \
  build-essential autoconf automake libtool pkg-config libffi-dev libssl-dev zlib1g-dev \
  libncurses-dev cmake ninja-build ccache libltdl-dev libsqlite3-dev libbz2-dev liblzma-dev \
  gettext patch file libxml2-dev libxslt1-dev libtinfo6
git lfs pull
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r android/requirements-build.txt
"$ANDROIDSDK/cmdline-tools/latest/bin/sdkmanager" --licenses
"$ANDROIDSDK/cmdline-tools/latest/bin/sdkmanager" 'platform-tools' 'platforms;android-35' 'build-tools;35.0.0' 'ndk;28.2.13676358'
python -m pip check
python -B android/build_debug.py
# Alternativ bei bereits vorbereitetem dist/android
# python -B android/build_debug.py --prepared
python -B android/build_debug.py --verify dist/apk/corridorslayer_beta-debug-0.1.2.apk
```

Das Skript erzeugt in einem frischen Checkout dist/android, prüft den Paketinhalt, ruft python-for-android 2026.5.9 mit SDL2 und arm64-v8a auf und prüft das Ergebnis unter dist/apk mit apksigner. Mindest-API 24, Ziel-API 35. Ein lokales Rezept verwendet die SDL2-Bauregeln mit der überprüften pygame-ce-Quelle 2.5.8. Die App hat eine eigene ID und deaktivierte Android-Backups. Reproduzierbar sind die Eingaben und Bauschritte. Der Build lief in einer lokalen Ubuntu-24.04-VM mit JDK 17.0.21, Gradle 8.14.3, Android Gradle Plugin 8.11.0, NDK r28c und Build Tools 35.0.0. Die Android-Version enthält CPython 3.14.2. NumPy 2.3.0 und Pillow 11.3.0 wurden für ARM64 aus den Quellen kompiliert. Das pygame-ce-Rezept installiert Cython im separaten Host-Python, deaktiviert den x86-spezifischen Compiler-Hook und verwendet beim Packen den gleichen SDL2-Build über setuptools wie beim Kompilieren. Damit entfällt der Meson-Test, der ein ARM64-Programm auf x86 auszuführen versuchte.

Das Buildskript legt die APK unter `dist/apk/corridorslayer_beta-debug-0.1.0.apk` ab. Die hier ausgelieferte APK liegt lokal unter `dist/apk/Corridor-Slayer-Beta-arm64-debug.apk`. Für die Erstinstallation auf einem ARM64-Gerät mit Android 7.0 oder neuer die Datei übertragen, im Dateimanager öffnen und die Installation aus dieser Quelle erlauben. Für Installation und ersten Start rund 4 GB freien Speicher einplanen. Der erste Start entpackt die Spieldaten in den privaten App-Speicher. Alternativ per ADB installieren.

Für ADB die USB-Fehlersuche am Testgerät aktivieren und den Rechner autorisieren. Für Updates denselben Debug-Schlüssel im Linux-Buildprofil behalten. APK, VM und Schlüssel bleiben lokale Dateien. Die App anschließend über das Symbol Corridor Slayer Beta starten.

```bash
adb devices
adb install -r dist/apk/Corridor-Slayer-Beta-0.1.2-arm64-debug.apk
adb shell am start -n de.corridorslayer.localbeta/org.kivy.android.PythonActivity
adb logcat -d -s python AndroidRuntime
```

Nur den Android-Projektordner ohne APK erzeugen und unter Desktop-SDL prüfen

```powershell
python -B tools/build_beta.py android dist/android-neu
python -B tools/check_beta.py android dist/android-neu
```

### Geprüfte Debug-APK

- Datei 1.257.697.530 Byte (1,17 GiB). SHA-256 `481b6cf4197c91f549429f979d01a52123063b99155c4c17acae884d5de90b7d`.
- `de.corridorslayer.localbeta`, Version 0.1.0, Code 1024100, ARM64, Startaktivität `org.kivy.android.PythonActivity`. Debugmodus aktiv, Android-Backup deaktiviert.
- Gradle `assembleDebug` erfolgreich. `apksigner verify` bestätigt eine Android-Debug-Signatur nach Schema v2. `zipalign -c -P 16 4` erfolgreich.
- Das signierte Paket enthält 15 Einträge unter `lib/arm64-v8a` und 1.160 Dateien in `assets/private.tar`. Alle 1.157 Manifest-Einträge einschließlich 45 Hintergrundpaketen wurden geprüft. Python-Quellen liegen als Bytecode vor. Der Abgleich prüft die Dateinamen und für Datenassets die Größe.
- In der Build-Ausgabe wurden 139 ELF-Bibliotheken einschließlich der Python-Erweiterungen auf AArch64 und 16-KiB-Segmentausrichtung geprüft. Die Android-App enthält die fünf benötigten Python-Pakete und die SDL-Bibliotheken.
- 28 gezielte Regressionstests für Beta, Technik und Bossanimationen bestanden. Linux-SDL mit simulierten Eingaben hat die drei isolierten Testprofile gestartet. Installation, Erststart, Touch und Performance auf einem Android-Gerät stehen zur manuellen Abnahme aus.

## Android-Paketoptimierung

Für Android werden 83 von 84 großen Boss-Bewegungssheets im Staging verkleinert. Einzelbilder mit einer längsten Seite über 680 Pixeln werden separat mit Lanczos auf 640 Pixel an der längsten Seite gebracht. Anker und logische Breite erhalten denselben Faktor. Die Einzelverarbeitung verhindert Farbüberträge zwischen benachbarten Frames. Die Originaldateien bleiben erhalten.

| Daten | Vorher | Nachher |
|---|---:|---:|
| Bewegungs-Sheets | 326.217.432 Byte | 172.554.576 Byte |
| Gesamtprojekt | 1.402.925.298 Byte | 1.249.265.121 Byte |

Die Ersparnis beträgt 153.662.856 Byte (10,95 %). Die zurückgerechneten Anker blieben auf Rundungsgenauigkeit konstant. Bei zehn Stichproben auf 480 Pixel Breite betrug die mittlere absolute RGBA-Abweichung 0,524 von 255, maximal 0,860 im Mittel eines Einzelbilds. Das ist eine Bildprüfung am Desktop.

Die verbleibenden PNGs belegen 655,9 MB, die 45 Hintergrundpakete 297,2 MB, GIFs 158,2 MB und JPEGs 133,1 MB. Identische Dateien bieten zusammen nur 116.842 Byte Einsparung. Die meisten davon sind zeitlich aufeinanderfolgende Niederlagenbilder. Sieben Nexus-GIFs belegen zusammen rund 152 MB. Hier wäre eine mobile Konvertierung mit eigener Sichtprüfung der Beschriftungen und Übergänge der nächste sinnvolle Ansatz. Die Animationen bleiben in dieser Beta erhalten.

## Automatisierte Prüfung

| Prüfung | Windows x64 | Android-Projekt vor Optimierung unter Desktop-SDL |
|---|---:|---:|
| Laufzeitdateien im Spielordner | 1.220 | 1.157 |
| Gesamtgröße der lokalen Ausgabe | 3.003.495.458 Byte | 1.402.925.298 Byte |
| 45 animierte Hintergrundpakete | 1.628.434.155 Byte | 297.188.244 Byte |
| Prozess-RAM nach Missionsstart, Slot 1 / 2 / 3 | 251 / 277 / 287 MiB | 260 / 286 / 294 MiB |
| Laden der drei Testslots, Diagnose-Touch und erste Gegner | bestanden | bestanden |
| Simulierter Hintergrundwechsel mit Kampfpausierung | – | bestanden |

Die Tabelle zeigt den ursprünglichen Stand vor der Optimierung der Boss-Sheets. Die Einzelmessungen umfassen den jeweiligen Desktop-Prozess. Die Windows-Beta wurde zusätzlich über ihren Launcher mit temporären Daten gestartet und beendet. 45 gezielte Tests bestanden. Das Paketwerkzeug prüfte die Verfügbarkeit aller 2.700 Rumpf/Kanonen/Antrieb-Kombinationen je Plattform, die Normalgegner, Boss-Idle-Sheets, Champion-Idle-Sheets, Waffeneffekte und die Anfangs- und Endframes der 45 Hintergrundpakete.

Die mobile Variante erzeugt aus den vorhandenen 1.280 × 720-Paketen 640 × 360 mit erhaltenen Zeitindizes. Für Android entfallen die drei Desktop-Videos und ihre Decoder. Das Spiel verwendet den Titelbildschirm, die Niederlagen-Bildfolge und die integrierte Siegesdarstellung. Die Windows-Version nutzt den mitgelieferten Video-Decoder. In beiden Paketen bleiben alte Bossserien, nicht ausgewählte Produktionsgrafiken, Quell-GIFs der Kampagne, Vorschauen, Archive, Berichte, Testwerkzeuge, persönliche Konfigurationen und Spielstände außerhalb der Laufzeit.

## Manuelle Checkliste · alle Punkte offen

Pro Gerät Modell, Betriebssystem, Auflösung, Testdatum, Slot und Commit notieren. Bei Fehlern den letzten Eingabeschritt, Bildschirmfoto und beta.log beilegen. Die folgenden Punkte auf Windows und einem physischen Android-Gerät getrennt abhaken.

- [ ] Start, Laden, Wechsel aller drei Slots, Neustart, Autosave, Abbruch des Überschreibdialogs und Rückkehr ins Hauptmenü. Kontrollieren, dass die beiden anderen Slots unverändert bleiben.
- [ ] Hoch- und Querformat, Randberührungen, Scrollen, Zurück, zweite Berührung und Fokuswechsel. Android sperren und wieder öffnen. Kampf bleibt pausiert. Ton und Eingabe kehren kontrolliert zurück.
- [ ] Slot 1 spielen. Tutorial, Hauptwaffenpause, Treffer, Schild, erste Belohnung, Werftkauf, Daily/Weekly und Meilensteinabholung prüfen. Nach Neustart keine zweite Prämie.
- [ ] Slot 2 prüfen. Werftvorschau, Sperren, Nexus-Entwurf, Astwechsel, Übernahme und Reset. Korrekte Schussposition, Drohnen, Bossphasen und Abwehrfenster beobachten.
- [ ] Slot 3 prüfen. Schiffsmap und Rücknavigation, Hangar, Kommando, Forschung, Fertigung, Reaktor, Verteidigung, Navigation und Quartiere. Champions beschwören, Fähigkeiten ausrüsten, Kapitän und Offiziere wechseln.
- [ ] Beide Galaxiekarten, Übergang zwischen Sektoren, Brute, Astralkentaur NG+ und Bruchgalaxie Hoch. Rissstoß und Sturm getrennt abwehren. Heilung bei 90 SP, Präzisionsfenster und Flottenrollen prüfen.
- [ ] Expeditionen, Endless, Boss Rush, Fortress Defense und Anomalien. An Prüfpunkten beenden und fortsetzen. Hülle, Cooldowns, Verbrauch, Rekorde, einmalige Prämien und sichere Ausfahrt abgleichen.
- [ ] FM-Sender, Mixer, Effekte, Moderation, Menüwechsel und Stummschaltung. Android-Fallbacks für Intro, Sieg und Niederlage überprüfen.
- [ ] Langzeitlauf mit mindestens 60 Minuten aktiver Spielzeit und wiederholten Szenenwechseln. FPS, P95 und RAM zu Beginn, nach 15, 30 und 60 Minuten aufzeichnen. Hohe Last, Erwärmung, Tonfehler, Ladepausen und Abstürze protokollieren.
- [ ] Idle nach kurzer Pause und nach mehr als zwei Stunden prüfen. Offline-Bericht einmalig beanspruchen. Zeitbudget und Guthaben nach dem Wechsel auf einen anderen Slot kontrollieren.
