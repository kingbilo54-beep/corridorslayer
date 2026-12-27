# CHM-04 – Sichere Champion-Spielstandkompatibilität

Vor der ersten möglichen Änderung eines alten Championblocks wird der vollständige Slot mit Prüfsummen gesichert. Schlägt die Sicherung fehl, wird der Slot nicht aktiviert. Die Sicherung liegt außerhalb des Slots im lokalen Datenverzeichnis unter `saves/.champion_backups/` und wird nicht versioniert.

Unbekannte IDs und zugehörige Rohdaten bleiben als unveränderte historische Momentaufnahme erhalten. Bekannte Besitzerstände, Level, XP, Ausrüstung, Pity und bisherige Sammlungsboni bleiben erhalten. Es erfolgt keine automatische Umwandlung oder Gutschrift. Ein Schema-Kennzeichen verhindert wiederholte Migrationen.

Zwei gezielte Migrationstests und 20 Progressionstests bestanden mit temporären Daten. Historische unbekannte IDs benötigen vor einer späteren Umwandlung eine gesonderte Entscheidung.
