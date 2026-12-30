# CORRIDOR SLAYER · Lokale Beta für Windows und Android

**Stand** · Windows x64 als startbarer Ordner, Android als vorbereitetes SDL2-Projekt. Die Windows-Tests wurden im SDL-Dummy-Modus ausgeführt. Die Android-Prüfung verwendete den Desktop-Interpreter mit simuliertem Android-Speicher und SDL-Ereignissen. Kein Android-Binary, keine Gerätewerte und keine manuelle Langzeitabnahme liegen vor.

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
git lfs pull
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r android/requirements-build.txt
"$ANDROIDSDK/cmdline-tools/latest/bin/sdkmanager" --licenses
"$ANDROIDSDK/cmdline-tools/latest/bin/sdkmanager" 'platform-tools' 'platforms;android-35' 'build-tools;35.0.0' 'ndk;28.2.13676358'
python -B android/build_debug.py
```

Das Skript erzeugt in einem frischen Checkout dist/android, prüft den Paketinhalt, ruft python-for-android 2026.5.9 mit SDL2 und arm64-v8a auf und prüft das Ergebnis unter dist/apk mit apksigner. Mindest-API 24, Ziel-API 35. Ein lokales Rezept verwendet die SDL2-Bauregeln mit der überprüften pygame-ce-Quelle 2.5.8. Die App hat eine eigene ID und deaktivierte Android-Backups. Reproduzierbar sind die Eingaben und Bauschritte. Die lokale Debug-Signatur und das erzeugte APK wurden auf diesem Rechner nicht geprüft.

Erst nach erfolgreichem Build auf dem autorisierten Testgerät mit aktivierter USB-Fehlersuche ausführen. Für Updates denselben Debug-Schlüssel behalten. Die App anschließend über das Symbol Corridor Slayer Beta starten.

```bash
adb devices
adb install -r dist/apk/*.apk
adb logcat -d -s python AndroidRuntime
```

Nur den Android-Projektordner ohne APK erzeugen und unter Desktop-SDL prüfen

```powershell
python -B tools/build_beta.py android dist/android-neu
python -B tools/check_beta.py android dist/android-neu
```

## Automatisierte Prüfung

| Prüfung | Windows x64 | Android-Projekt unter Desktop-SDL |
|---|---:|---:|
| Laufzeitdateien im Spielordner | 1.220 | 1.157 |
| Gesamtgröße der lokalen Ausgabe | 3.003.495.458 Byte | 1.402.925.298 Byte |
| 45 animierte Hintergrundpakete | 1.628.434.155 Byte | 297.188.244 Byte |
| Prozess-RAM nach Missionsstart, Slot 1 / 2 / 3 | 251 / 277 / 287 MiB | 260 / 286 / 294 MiB |
| Laden der drei Testslots, Diagnose-Touch und erste Gegner | bestanden | bestanden |
| Simulierter Hintergrundwechsel mit Kampfpausierung | – | bestanden |

Die Einzelmessungen umfassen den jeweiligen Desktop-Prozess. Android-Größe und RAM sind weder APK-Messungen noch Hardwarewerte. Die Windows-Beta wurde zusätzlich über ihren Launcher mit temporären Daten gestartet und beendet. 45 gezielte Tests bestanden. Das Paketwerkzeug prüfte die Verfügbarkeit aller 2.700 Rumpf/Kanonen/Antrieb-Kombinationen je Plattform, die Normalgegner, Boss-Idle-Sheets, Champion-Idle-Sheets, Waffeneffekte und die Anfangs- und Endframes der 45 Hintergrundpakete.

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
