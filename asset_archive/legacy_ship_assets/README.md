# Archiv für bisherige Schiffsgrafiken

Die Archivierung erfolgt nach der Abnahme von SHP-05/06. Derzeit enthält dieses Verzeichnis ausschließlich das Inventar und die Ausschlussvorgabe. Aktive Grafiken, Kataloge und Fallbacks verbleiben an ihren bisherigen Pfaden.

`manifest.json` nennt alle geprüften Pfade mit Prüfsummen, Rollen und dem Feld `action`. `moved_files` hält spätere Verschiebungen mit altem und neuem Pfad fest. Die vorgesehenen Gruppen sind `hulls/`, `weapons/`, `engines/` und `effects/`.

Vor einer Verschiebung sind Laufzeitpfade, Fallbacks, Tests und Produktionswerkzeuge zu prüfen. Nach der Umstellung muss die Ladeprüfung die neuen Pfade bestätigen. Identische Dateien bleiben bis zur Prüfung ihrer jeweiligen Abhängigkeiten erhalten.

Das Spiel darf dieses Archiv nicht laden. Android-Paketierung muss `asset_archive/**` ausschließen. Die Vorgabe steht in `android_release_excludes.txt`. Eine konkrete Android-Buildkonfiguration ist im Projekt derzeit nicht vorhanden.

