# ONL-01 bis ONL-10 · Lokaler Prototyp

[Architektur](../reports/ONL_01_05_ARCHITEKTUR.md) · [Roadmap](../MASTER_ROADMAP.md)

**Nur für lokale Tests mit künstlichen Profilen.** Der normale Spielstart benötigt weder Server noch Online-Abhängigkeiten. Der Prototyp startet PostgreSQL auf 127.0.0.1 mit zufälligem Port und temporärem Passwort. Er initialisiert ein neues Datenverzeichnis pro Lauf. Beim regulären Beenden wird es entfernt. Kein persönlicher Slot wird automatisch gelesen oder übertragen.

## Reproduzieren

Im Projektstamm mit Python 3.14 x64 und den regulären Spieldaten einschließlich game_data.xlsx und Nexus-Katalog arbeiten. Windows PowerShell, frischer Arbeitsordner

```powershell
python -m venv dist/onl-env
dist/onl-env/Scripts/python -m pip install -r online/requirements.txt
dist/onl-env/Scripts/python -m pip check
dist/onl-env/Scripts/python -B -m online.windows_postgres
dist/onl-env/Scripts/python -B -m online.dev --pg-bin dist/onl-db/bin
```

Der einmalige Download prüft die SHA-256-Summe der portablen PostgreSQL-16.16-Binärdateien aus Maven Central. Bei bereits vorhandenem dist/onl-db diesen Schritt überspringen. Alternativ ein lokales PostgreSQL-16-bin-Verzeichnis mit initdb und pg_ctl angeben. Unter Linux als normaler Benutzer ausführen.

Mit dem Zusatz `--serve` startet FastAPI auf `http://127.0.0.1:8765`. Der lokale Testaussteller erzeugt zwei einmalige Tickets für dieselbe Testidentität. Ihre Dateien liegen im temporären Verzeichnis des Prozesses und sind zwei Minuten gültig. Keine Schlüssel in Git oder in Anfragen an externe Dienste übernehmen.

| Endpunkt | Verhalten |
|---|---|
| POST /guests | Leerer Request erzeugt ein Gastkonto mit drei eigenen Startprofilen und einem zehn Minuten gültigen Bearer-Token. |
| POST /link | Mit Bearer-Token und JSON-Feld `ticket` aus link-ticket.txt verknüpfen. Bestehende Bindungen bleiben bei Konflikt erhalten. |
| POST /login | Mit dem zweiten Ticket eine weitere Sitzung für dasselbe Konto eröffnen. |
| GET /profiles/{slot} | Nur das eigene Online-Profil lesen. Der Server erstellt die Slots über denselben Initialisierer wie das Spiel. |
| POST /backups/{slot} | Mit Bearer-Token eine lokale Sicherung als Binärdaten ablegen. Die Antwort enthält die neue Revision. |
| GET /backups/{slot}/{revision} | Eine bestimmte eigene Revision nach Integritätsprüfung herunterladen. |

## Speichergrenzen

`online.backups.snapshot(data_dir, slot)` liest unter der Slotsperre die vorhandenen Modul- und Skilldateien bytegenau. Die optionale Skilldatei darf fehlen. Format und Prüfsumme schützen vor versehentlicher Beschädigung. Das Limit beträgt 8 MiB je Paket. Unerwartete Dateien und bekannte Beta-Pfade werden abgewiesen. Eine lokale Herkunft ist grundsätzlich fälschbar. Daher bleibt jeder Upload ein isoliertes Backup ohne Zugriff auf Online-Ressourcen.

`online.backups.restore(data_dir, slot, payload, confirmed=True)` prüft das Paket vor dem Schreiben, legt die Dateien separat an und archiviert den bisherigen Slot. Ohne Bestätigung ist ein belegter Slot geschützt. Bei fehlgeschlagenem Austausch wird das Archiv zurückverschoben. Der Server erhält keine lokalen Dateipfade. Die Migration erfasst ihre Prüfsumme und wird in einer Transaktion angewendet.

## Automatisierte Abnahme

Unter Windows mit Python 3.14 und PostgreSQL 16.16 bestanden sieben Prototyptests und 42 gezielte Offline-Regressionstests. Der zusätzliche HTTP-Test über Uvicorn bestätigte Gastanlage, Ablehnung ohne Sitzung und Profilzugriff mit Sitzung. Geprüft wurden auch die wiederholte Migration, getrennte Profil-IDs, Ticketwiederverwendung, Verknüpfungskonflikte, abgelaufene Sitzungen, parallele Backup-Revisionen, Fremdzugriff und Rücksicherung nach einem simulierten Schreibfehler. Der Prüflauf verwendete ausschließlich temporäre Testdaten.

## Abnahmegrenzen

Die Testidentität ersetzt keinen produktiven OIDC-Anbieter. Offen sind insbesondere TLS, sichere Gerätespeicherung, produktive Sitzungsverwaltung, dauerhafte Backups, Datenschutz, Zugriffslimits, Ausfallsicherheit, Wiederanlauf nach Prozessabbruch und Gerätetests. Die lokale Datenbank ist flüchtig. Die nachfolgenden Erweiterungen laufen ausschließlich lokal.

## Erweiterungen

Die Migrationen 002 und 003 erweitern das lokale Schema. Start und Tests wie oben. Für die Entwicklungsumgebung kann das lokale PostgreSQL-Verzeichnis mit `python -B -m online.dev --pg-bin dist/onl-db/bin` angegeben werden.

- `GET /backups/{slot}` listet getrennte Sicherungen. `GET /profiles/{slot}/history` zeigt Online-Revisionen. `POST /profiles/{slot}/lease` nutzt 90 s Schreibrecht, `takeover: true` wechselt die Generation. `POST /profiles/{slot}/commands` erwartet UUID, Revision, Generation und Aktion. Buchungen nutzen echte Kaufbedingungen oder ein serverseitig angelegtes Ereignis. Die Wiederherstellung erfolgt administrativ aus der gleichen Revision.
- Die lokale Beta-Freigabe erfolgt ausschließlich durch einen Eintrag in `beta_access`. `/duels` und `/guilds` erfordern diese Freigabe. Drei verdeckte Züge mit Angriff, Block und Finte bilden den PvP-Test. Zwei Mitglieder mit bestätigten Ereignissen schließen die gemeinsame Herausforderung ab. `/cosmetics` zeigt Testberechtigungen.
- `GET /me/export` gibt eigene Profil-, Buchungs- und Backupdaten zurück. `DELETE /me?confirm=true` entfernt das lokale Testkonto inklusive seiner Zugänge. Bei Löschung des Gildeninhabers wird seine Gilde aufgelöst.
- [Grenzen und Freigaben](../reports/ROADMAP_1_ONLINE_REQUIREMENTS.md).
