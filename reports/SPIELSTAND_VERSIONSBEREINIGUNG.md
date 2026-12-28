# Spielstand-Versionsbereinigung

## Befund

Die beiden lokal vorhandenen aktiven Slots verwendeten bereits Nexus V2. Das angezeigte Programm und die geladene Regelimplementierung waren gleich. Unterschiede bei Kampfstärke, Preisen und Menüs folgten aus Ausbau, Nexus-Rängen, NG+ und Raumfortschritt. Ein abweichender Slotwechsel oder ein Cache-Übertrag wurde nicht festgestellt.

Der tatsächliche Versionszweig war dennoch vorhanden. Vor der Bereinigung wählte `Game._activate_slot_locked` bei fehlendem `skilltree_state` den Legacy-Nexus. `_sync_modules_to_combat` und die Preis- und Idle-Pfade werteten dessen Boni aus. Eine konstruierte Gegenprobe mit identischer Ausrüstung und abweichenden Legacy-Rängen ergab 19,2 gegenüber 23,04 Kanonenschaden sowie 0,704 gegenüber 0,6221 Sekunden Schussintervall. Die Gegenprobe ist ein Testfall und kein Befund für die beiden realen Slots.

## Laufzeit und Schema

Spielanzeige, Datenformat und Fortschritt sind getrennt. Neue und ausdrücklich migrierte Profile verwenden das äußere Speicherschema 3 und das enthaltene Nexus-Schema 2. Bestehende gültige V2-Profile ohne äußere Versionsnummer bleiben bis zu einer ausdrücklichen Formatmigration in ihrem bisherigen Format. Die Spielregeln sind unabhängig vom Erstellungsdatum. Neue Profile starten mit Nexus V2. Ein Altprofil ohne V2 wird vor der Spielbindung zur Prüfung und ausdrücklichen Übernahme angeboten. Es gibt keinen spielbaren Legacy-Bonuspfad mehr. Eine vorhandene alte Skilldatei beeinflusst einen gültigen V2-Slot nicht.

## Migration und Wiederherstellung

Die Vorschau liest beide Dateien ohne Schreibzugriff. Vor der bestätigten Übernahme wird unter der Slot-Sperre der gesamte Slot mit SHA-256-Manifest gesichert. Die Vorschau bindet die Eingabedateien bytegenau. Nach der Sicherung wird der Stand erneut geprüft. Wallet, V2-Profil und Quittung werden gemeinsam durch atomaren Austausch der Moduldatei geschrieben. Die alte Skilldatei bleibt für die Wiederherstellung erhalten. Ein bereits migrierter Slot wird nicht erneut vergütet.

Eine Erstattung für gehaltene Altränge verlangt ein passendes profilgebundenes Kaufjournal mit eindeutigen Einzelbelegen und belegtem Tarif. Ein Listenpreis allein gilt nicht als Beleg. Bei fehlenden Dateien, widersprüchlicher Identität, unbekannten IDs, ungültigen Rängen oder ungeklärten Kaufpreisen wird die Übernahme gesperrt. Ohne gehaltene Ränge entsteht keine Erstattung. Fortschritt und daraus ableitbare SP werden aus den gespeicherten Nachweisen übernommen. Bei Konflikten bleibt der Originalslot unverändert.

Sicherungen liegen außerhalb des Slots unter `.migration_backups/<slot>/<hash>/`. Die Wiederherstellung erfolgt bei geschlossenem Spiel anhand des Manifests aus dem Unterordner `slot`. Vor einer Rücksicherung den aktuellen Slot separat sichern. Persönliche Dateien und Sicherungen gehören nicht ins Repository.

## Prüfung

Der Laufzeitvergleich verwendet isolierte Kopien, S12/15, Seed 1901 und 30 Hz. Beide vorhandenen Slots wurden in den Reihenfolgen 1→2→1 und 2→1→2 sowie jeweils in einem neuen Prozess geprüft. Die erfassten Werte waren vor und nach der Bereinigung gleich. Eine Gegenprobe mit identischen Moduldaten und unterschiedlicher Legacy-Datei ergab keine Unterschiede in den aktiven Regeln. Die Quelldateien blieben bytegleich. Die Prüfung umfasst Angebote, Freischaltungen, Ressourcen, Räume, Menüzugänge, Assetauswahl, Kampfbasiswerte und gemessene Kampfergebnisse. Die aufwendige Bild- und Videoaufbereitung wurde für diese Diagnose übersprungen.

Die automatisierten Migrationstests verwenden konstruierte Daten. Sie prüfen Vorschau, Sicherung, Abbruch beim Schreiben, erneuten Versuch, unveränderte Altdateien, Quittung und wiederholtes Laden. Es wurde kein persönlicher Slot migriert. Die endgültige Übernahme persönlicher Altprofile bleibt der ausdrücklichen Entscheidung vorbehalten.

Die vollständige Regression bestand mit **900/900 Tests** in drei nach Modulen getrennten Prozessen (300, 300, 300). Die Teilprozesse verwendeten isolierte temporäre Daten und SDL-Dummy-Ausgabe. Ein früherer, nach Testklassen getrennter Lauf deckte gemeinsam genutzte Test-Fixtures auf. Diese und die Werft-Testprofile wurden für V2 beziehungsweise unabhängige Ausführung korrigiert. Der anschließende vollständige Lauf war erfolgreich.
