# ONL-01 bis ONL-11 · Lokaler Stand und Voraussetzungen

Die [Entwicklungsumgebung](../online/README.md) startet eine temporäre PostgreSQL-Instanz mit FastAPI, ausschließlich lokal. Die [Architektur](ONL_01_05_ARCHITEKTUR.md) bleibt Grundlage für einen späteren Betrieb. Der Spielclient bleibt offline. Keine produktiven Konten, Zahlungen, öffentlichen Server oder Store-Veröffentlichungen.

| ID | Lokal überprüfbarer Umfang | Vor einem öffentlichen Einsatz |
|---|---|---|
| ONL-01 | Gast, einmalige Testtickets, Bindung und drei neue Slots | E-Mail-Verifikation, Google OIDC mit verifizierter Identität und sicherem Gerätespeicher |
| ONL-02 | Lokale Backupversionen, Integritätsprüfung und Rücksicherung | Verschlüsselter Objektspeicher, Aufbewahrung, Wiederherstellung auf Zweitgerät |
| ONL-03 | FastAPI, PostgreSQL, drei Migrationen mit Prüfsummen | Betrieb, TLS, Monitoring, Ausfall- und Lasttests |
| ONL-04 | Serverinterne Ereignisse, Kaufprüfung, Transaktionsjournal | Serverseitige Prüfung realer Kampfergebnisse und vollständiger Ressourcenquellen |
| ONL-05 | 90-s-Schreibrecht, Generation, Konflikt, monotone Revision, Wiederherstellung derselben Revision | Client-Synchronisation, Offline-Warteschlange und Wiederanlauf nach Datenbankausfall |
| ONL-06 | Einladungsduell mit drei verdeckten Zügen und serverseitiger Wertung | Spielintegration, Matchmaking, Abbruchregeln, Netzwerktests |
| ONL-07 | Gildenbeitritt und gemeinsame Herausforderung mit zwei bestätigten Mitgliedern | Reguläre Spielereignisse, Rollen, Missbrauchsschutz, Moderation |
| ONL-08 | Testberechtigungen für kosmetische Gegenstände, eindeutige Belege | Produktfreigabe, Testkäufe, Rückerstattung und serverseitige Store-Validierung |
| ONL-09 | Eigener Datenexport, bestätigte Löschung, Sitzungswiderruf | Rechtsprüfung, Datenschutzerklärung, Löschfristen, Auftragsverarbeitung |
| ONL-10 | Lokale Zugangsliste für Sozialfunktionen | Geschlossener Testkanal, Testkonten, Einladungen und Geräteabnahme |
| ONL-11 | Installationspaket für lokale Beta | Play-Console-Konto, App-ID, Uploadschlüssel, Release-AAB, Store-Eintrag, Altersfreigabe und Freigabe zur Veröffentlichung |

Die Datenbank sperrt den Profilstand vor einer Änderung. Wiederholte identische Befehle liefern die gespeicherte Antwort, abweichende Wiederverwendung und veraltete Schreibrechte werden abgewiesen. Lokale Backups geben keine Online-Ressourcen frei. Das PvP-Protokoll ist ein begrenzter Test für die Zugabwicklung. Der Gildenfortschritt setzt serverseitig angelegte und verbuchte Ereignisse voraus. Die Testberechtigungen ändern keine Kampfwerte.

Für die nächste Phase sind eine freigegebene Hosting- und Datenbankumgebung, Domain, TLS, getrennte Dev-/Test-/Produktionszugänge und sichere Verwaltung der Zugangsdaten erforderlich. Das Login benötigt einen freigegebenen Identitätsanbieter, Google-Client-ID und einen E-Mail-Dienst. Die Datenbank braucht Sicherung, Wiederherstellungsübungen und Zugriffskontrollen. Die Android-Beta verwendet eine lokale Debug-Signatur. Die Bedingungen für den späteren Store-Upload müssen vor der Veröffentlichung erneut geprüft werden.
