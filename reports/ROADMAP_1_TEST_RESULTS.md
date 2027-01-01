# Regression und Android-Beta

**Endstand 1.057 von 1.057 Spieltests und 10 von 10 PostgreSQL-Integrationstests bestanden.** Die letzte vollständige Spielregression dauerte 291,053 Sekunden.

Die Windows-Prüfung verwendet Python 3.14, pygame-ce 2.5.8, SDL dummy für Grafik und Ton und einen temporären CS_DATA_DIR. Aufruf `python -B -m unittest discover -s tests -v`. Die erste vollständige Ausführung meldete zwei Fehler bei 1.057 Tests. Der GIF-Test gab die temporäre APK frei, während der Hintergrundthread noch einen Dateihandle hielt. Der Menütest konstruierte ein Game-Objekt ohne den benötigten GIF-Pfad. Die Testvorrichtungen warten nun auf das Ende des Workers und setzen den Pfad explizit.

Beim zweiten Lauf fehlte der zu diesem Zeitpunkt noch in Arbeit befindliche Abschlussbericht. Die nachgelagerte Linkprüfung bestand nach seiner Erstellung.

Die separaten PostgreSQL-Integrationstests liefen mit `python -B -m online.dev --pg-bin dist/onl-db/bin` in der lokalen Entwicklungsumgebung. **10 bestanden**. Enthalten sind Migration, Rechte, Sicherung und Wiederherstellung, parallele Buchungen, Schreibrecht, Gerätewechsel, PvP, Gilden und Datenschutz.

## Android 0.1.3

- Lokale Datei `dist/apk/Corridor-Slayer-Beta-0.1.3-arm64-debug.apk` · 1.364.785.194 Byte, rund 62,4 MB kleiner als 0.1.2.
- SHA-256 `3131abd8292b03163a1bac059d971b7e3e791537a7382019159bef8d0c7164bd`.
- Paket `de.corridorslayer.localbeta`, Versionscode 1024103, arm64-v8a, Mindest-API 24, Ziel-API 35. Lokale Linux-VM, vorbereitete Android-Daten, `python -B android/build_debug.py --prepared`.
- Signatur verifiziert. Identischer Zertifikatsfingerabdruck zu 0.1.2. Inhaltsprüfung mit 1.159 Laufzeitdateien, 64 vorberechneten Gegneratlanten und dem Lich-Dragon-Idle im privaten Archiv. Keine Modul- oder Skill-Spielstandsdateien im Paket.
- Aktualisierung per `adb install -r dist/apk/Corridor-Slayer-Beta-0.1.3-arm64-debug.apk` oder über die lokale Android-Paketinstallation. Die APK ist ein Testartefakt außerhalb von Git. Bei der Prüfung war kein Gerät verbunden. [Messwerte und offene Abnahme](ROADMAP_1_PERFORMANCE_FINAL.md).
