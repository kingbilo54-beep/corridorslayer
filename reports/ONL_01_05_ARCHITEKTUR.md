# CORRIDOR SLAYER · ONL-01 bis ONL-05

**Freigegebene Architektur.** [Lokaler Prototyp ONL-01 bis ONL-03](../online/README.md). Empfohlen wird ein freiwilliger Online-Modus mit drei Profilplätzen und einem separaten, optionalen Cloud-Backup für persönliche lokale Spielstände. Der Offline-Modus bleibt vollständig spielbar. Die zentrale Grenze liegt beim Übergang von lokalem Fortschritt zu serverbestätigten Ressourcen.

## ONL-01 · Identität und Profiltypen

| Profil | Zugriff und Wiederherstellung | Wirtschaft |
|---|---|---|
| Lokal | Ohne Anmeldung. Die bisherigen drei Slots bleiben auf dem Gerät. Optional verschlüsseltes Backup im persönlichen Konto. | Lokale Regeln, beliebig offline spielbar. |
| Online-Gast | Server vergibt Konto-ID und Gerätesitzung. Verknüpfung mit einem Login behält dieselbe Konto-ID. Vor Verknüpfung kann ein Geräteverlust den Zugang kosten. | Dieselben Serverregeln wie für registrierte Konten. |
| Online-Konto | Anmeldung auf weiteren Geräten, Sitzungen anzeigen und einzeln widerrufen. Drei serverseitige Slots mit stabilen Profil-IDs. | Serverbestätigte Guthaben und Käufe. |
| Lokale Beta | Eigene App-ID und Datenverzeichnisse. Kein regulärer Cloud-Zugang. Spätere Online-Tests ausschließlich in separater Umgebung. | Testressourcen bleiben isoliert. |

Für Windows und Android empfiehlt sich OpenID Connect über den Systembrowser mit Authorization Code und PKCE S256. Der Server prüft Aussteller, Zielgruppe, Signatur, Ablauf und Nonce. Identität über Aussteller und Subject, niemals über eine übereinstimmende E-Mail. Keine Client-Geheimnisse im Spiel. Zugangstoken für 10 Minuten, rotierende Erneuerungstoken mit 30 Tagen Inaktivitätsgrenze und Widerruf bei Wiederverwendung. Speicherung über Android Keystore mit verschlüsseltem Token und Windows Credential Manager. Bei bereits belegtem Zielkonto beide Profile erhalten und eine bewusste Auswahl verlangen. [Native Apps](https://www.rfc-editor.org/rfc/rfc8252.html) · [OAuth-Sicherheit](https://www.rfc-editor.org/rfc/rfc9700.html)

## ONL-02 · Cloud-Spielstände

[SaveSlots](../save_slots.py) verwaltet drei Slots mit Modul- und Skilldatei. [FortressModules](../module_system.py) speichert unter anderem Credits, Cores, RPG, Nexus, NG+, Interior, Serien, Idle-Fenster und offene Berichte. [Endgame](../endgame_ui.py) schreibt Juwelen über den RPG-Pfad. [Die Beta](../beta_launcher.py) nutzt eigene Verzeichnisse und vorbereitete Testschiffe.

Für lokale Backups beide Dateien unter der bestehenden Slotsperre gemeinsam erfassen. Fehlende optionale Dateien und unbekannte Felder erhalten. Ein versioniertes Backup enthält Profil-ID, Schema, Revision, Prüfsummen und Zeitstempel. Zugriff nur über das zugehörige Konto. Verschlüsselung bei Übertragung und Speicherung. Backups ausschließlich in einen lokalen Slot wiederherstellen, mit Sicherung vor dem Austausch. Beta-Verzeichnisse ausschließen. Ein manipulierbarer Client kann seine Herkunft fälschen, daher gilt diese Grenze auch für vermeintlich reguläre Dateien.

Online-Profile starten mit einem serverseitig erzeugten Anfangszustand. Ein lokaler Import darf keine Guthaben, Gegenstände, Ranglistenwerte oder Ansprüche erzeugen. Der Server exportiert einen lesbaren Spielstand für den Client. Persönliche Backups und Online-Zustände besitzen getrennte Tabellen, Rechte und Endpunkte.

## ONL-03 · Betrieb und Skalierung

**Empfehlung** · Ein modularer Python-Dienst mit FastAPI, HTTPS und PostgreSQL in einer EU-Region. Ein kleiner Anwendungsserver, eine private Datenbank und getrennt aufbewahrte verschlüsselte Sicherungen genügen zum Start. Lokale Entwicklung mit Containern. Für den ersten öffentlichen Betrieb verwaltetes PostgreSQL mit Wiederherstellung auf einen Zeitpunkt bevorzugen. Kein Dienst gebucht.

- Module für Identität, Profile, Regeln, Ressourcen und Synchronisation. Geschäftsdaten in PostgreSQL, große lokale Backup-Dateien bei Bedarf im privaten Objektspeicher. Versionsgebundene Regelpakete für Preise, Drops und Freischaltungen.
- Tabellen für Konten, Identitäten, Sitzungen, Profile, Revisionen, Befehle, Buchungen, Ansprüche und Läufe. Fremdschlüssel und eindeutige Schlüssel pro Profil. Spieler-ID aus der verifizierten Sitzung, Eigentumsprüfung bei jedem Zugriff.
- Kostentreiber sind Datenbank, Sicherungen, Datenverkehr und Kampfvalidierung. Erst bei gemessener Last weitere API-Instanzen oder getrennte Prüfworker einsetzen. Keine Pflicht für Kubernetes, Redis oder eigene Matchserver im Startumfang.
- Spätere Gilden referenzieren Konto-IDs. PvP kann eigene autoritative Sitzungen mit festem Ausrüstungsstand verwenden. Beides bleibt außerhalb dieser Etappe.

## ONL-04 · Ressourcen und Manipulationsschutz

Der Client sendet Absichten wie „Kanone auf Stufe 8 kaufen“. Der Server berechnet Kosten, Voraussetzungen und Folgen für Credits, Data Cores, Juwelen, Shards, Inventar und Fortschritt. Zeitfenster basieren auf Serverzeit. Zufallsbelohnungen und Garantiezähler werden gemeinsam verbucht. Ein lokaler Zeitstempel, eine Prüfsumme oder ein vom Client gemeldeter Sieg ist kein Nachweis.

1. Sitzung und Profilzugriff prüfen. Profil in einer kurzen Datenbanktransaktion sperren. Bereits verbuchte Befehls-ID vor der Revisionsprüfung erkennen. Gleicher Inhalt liefert das ursprüngliche Ergebnis, abweichender Inhalt wird abgewiesen.
2. Revision, Kaufbedingungen und verfügbares Guthaben prüfen. Erstabschluss, Quest oder Meilenstein zusätzlich über einen dauerhaften fachlichen Schlüssel absichern. Eine neue Befehls-ID darf keinen zweiten Anspruch schaffen.
3. Buchung, Bestand, Spielzustand, Anspruch, neue Revision und gespeicherte Antwort gemeinsam bestätigen. Bei Fehler vollständig zurückrollen. Korrekturen als Gegenbuchungen protokollieren. [PostgreSQL-Sperren](https://www.postgresql.org/docs/current/explicit-locking.html)

**Kampfvalidierung als Freigabekriterium** · Online-Läufe erhalten eine serverseitige Lauf-ID, Startausrüstung, Regelversion und Zufallsstart. Für wertvolle Belohnungen muss der Server den Kampf selbst ausführen oder die Eingaben mit derselben Spielregelversion reproduzieren. Vor Freigabe die Reproduzierbarkeit des bestehenden PvE-Pfads prüfen. Ohne belastbare Prüfung bleiben betreffende Belohnungen lokal. Plausibilitätsgrenzen allein verhindern erfundene Siege nicht.

## ONL-05 · Mehrgerätebetrieb und Wiederherstellung

- Online-Zustand mit monotoner Revision laden. Ein Gerät hält je Profil eine erneuerbare Schreibberechtigung, vorgeschlagen 90 Sekunden. Übernahme auf dem zweiten Gerät erhöht die Sitzungsgeneration. Veraltete Schreibvorgänge scheitern auch nach Wiederverbindung.
- Verbindungsabbruch während eines begonnenen Laufs erlaubt lokales Weiterspielen mit ausstehender Abrechnung. Nach Rückkehr dieselbe Lauf-ID und dieselbe Befehls-ID übermitteln. Bis zur Prüfung sind Gewinne weder ausgebbar noch erneut beanspruchbar. Offline bleiben lokale Profile uneingeschränkt verfügbar.
- Bei divergierenden lokalen Backups beide Fassungen behalten und mit Gerät, Fortschritt und Zeitpunkt zur Auswahl anzeigen. Kein automatisches Zusammenzählen von Guthaben oder Überschreiben anhand der Geräteuhr.
- Tägliche Sicherungen und kontinuierliche PostgreSQL-WAL-Archivierung, vorgeschlagen 30 Tage Aufbewahrung. Zielwerte maximal fünf Minuten Datenverlust und vier Stunden Wiederanlauf, erst durch Wiederherstellungstests belegbar. Wiederherstellung in separater Umgebung, danach Abgleich von Buchungen und Ansprüchen. Eine ältere Profilfassung darf keine bereits eingelösten Prämien reaktivieren. [PostgreSQL-Wiederherstellung](https://www.postgresql.org/docs/current/continuous-archiving.html)

## Freigabe und Reihenfolge

1. **Profilgrenze** · Bestehende Spielstände bleiben vollständig offline nutzbar und optional sicherbar. Online-Profile beginnen neu. Eine spätere Übernahme wirtschaftlicher Fortschritte erfordert einen gesonderten Nachweisweg.
2. **Offline im Online-Profil** · Begonnene Läufe dürfen fortgesetzt werden. Neue wirtschaftlich wirksame Aktionen benötigen eine Serververbindung.
3. **Betrieb** · Erst lokal Identität, Sicherung und Wiederherstellung prototypisch prüfen. Danach Transaktionen und Mehrgerätebetrieb, zuletzt verifizierbare PvE-Abrechnung. Erst dann Anbieter und Budget anhand tatsächlicher Last entscheiden.

Abnahmetests vor einem Online-Betrieb umfassen Kontoübernahme beim Gastwechsel, Fremdzugriff, parallele Käufe, verlorene Antworten, doppelte Ansprüche, manipulierte Uhr, Beta-Import, unterbrochene Wiederherstellung und einen vollständigen Backup-Restore. ONL-04 und ONL-05 folgen separat.
