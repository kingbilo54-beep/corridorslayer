# MOD-01 – Endless-Konzept

**Stand** · Die V4-Grundlage ist produktiv integriert. Der [Implementierungsbericht](MOD_01_IMPLEMENTIERUNG.md) beschreibt den Laufzeitstand, Grenzen und Messungen. Frühere Proben und Vorschläge bleiben als historische Entscheidungsgrundlage erhalten.

## Ablauf und Freischaltung

Nach dem ersten Abschluss von S1/15 wird Endless in der Moduswahl zugänglich. Bei Altprofilen genügt ein belegter Sektorabschluss oder ein belegter freigeschalteter Sektor 2. Der Spieler wählt einen bereits freigeschalteten Startsektor, NG+-Grad und Druckstufe. Es gibt keine Eintrittskosten. Startsektor und NG+ bleiben während des Laufs fest. Die gültigen Ausrüstungs-, Nexus-, Champion- und Interior-Einstellungen werden mit einer Inhalts- und Regelversion als Lauf-Signatur festgehalten.

Welle 1 beginnt im gewählten Sektor. Normale Gruppen folgen in angekündigten Teilwellen. Auf jeder zehnten Welle steht ein Boss mit Prüfpunkt, ab W205 auf jeder fünften. Nach der letzten besiegten Welle kann am Prüfpunkt sicher ausgefahren oder mit derselben Konfiguration fortgesetzt werden. Zwischen Wellen bleiben Hülle, Cooldowns, Munition, Ladungen, Effekte und offene Bastionsschuld erhalten. Schuld wird am Bossprüfpunkt zuerst beglichen. Pause, Auswahl und Hintergrundmenüs halten die Simulationszeit an.

Die Auswahl nutzt die regulären normalen Gegner des Startsektors ohne Boss- und Legacy-Datensätze. Für den festen Inhaltspool gilt die Referenzstufe min(60,12+3×(s−1)), unabhängig vom Spieler. Der Boss-Pool enthält nur bereits besiegte Archetypen. Pro Archetyp wird die letzte belegte Begegnung als Vorlage verwendet. Bei mehreren Kandidaten folgt die deterministische Reihenfolge aufeinander, eine direkte Wiederholung wird übersprungen. SHA-256 über kanonisches JSON aus Lauf-ID, Regelversion, NG+, Startsektor und sortierten Referenzen bildet den Seed. Getrennte Zufallsfolgen für Gruppen und Bosse verhindern gegenseitige Beeinflussung. Wiederaufnahme verändert keine bereits festgelegte Welle. Die Probe verwendet vereinfachte reproduzierbare Seeds und prüft noch keinen persistenten Laufbeleg. Ihre Referenzsektoren gelten als vollständig abgeschlossen.

## Vorgeschlagene Skalierung

Alle Werte hängen von Welle, Druck, Startsektor, NG+ und Inhalt ab. Spielerschaden, Hülle und Ausrüstung sind keine Eingaben. Für Welle w ≥ 1 gelten k = (w−1)/100, z = ln(1+k), t = max(0,(w−150)/100), q = 0, 1 oder 2.

- Normale HP-Faktor H = (1 + 0,35z + 0,65k^1,35) × (1 + 0,025t²) × (1 + 0,15q).
- Normaler Schadensfaktor D = (1 + 0,30z + 0,85k^1,45) × (1 + 0,006t²) × (1 + 0,20q).
- Bossfaktoren Hb = H × (1 + 0,025 floor(w/50)), Db = D × (1 + 0,06 floor(w/50)). Beide Formen werden proportional skaliert. Vorhandene individuelle Phasen- und Angriffsregeln bleiben erhalten.
- Gegnerzahl N = min(24, 4 + floor(2,5 log₂(1+w/10)) + floor(w/100)). Gleichzeitig sichtbare Gegner A = min(6, 3 + floor(log₂(1+w/40))). Angriffsplätze S = min(4, 1 + floor(log₂(1+w/20)) + q). Startabstand der Spawns I = max(0,8 s, 2,4 s / (1 + 0,18 ln(1+w/20)) / (1+0,08q)). Ein neuer Angriff beginnt frühestens 0,45 s nach dem vorherigen. Warnungen und individuelle Trefferfenster bleiben unverändert. Slots und Sichtbarkeitsgrenzen sind technische Grenzen, keine Obergrenze für Schwierigkeit.
- Druck 0 ist sofort verfügbar, Druck 1 nach erstmals abgeschlossener W50, Druck 2 nach W150. Freischaltungen bleiben profilbezogen. Die höhere Stufe ist freiwillig und erhält eine eigene Rekordklasse.

Normale Gegner verwenden als feste Basis die regulären Werte des Startsektors bei Referenzstufe 3. Die bestehende NG+-Skalierung bleibt erhalten. Für Bosse wird die gesamte Basis-HP des Referenzfinales im Startsektor mit b(s) = 0,05 + 0,95((s−1)/14)² multipliziert. Für den Einführungssektor gilt b(1) = 0,015. Die Tests mit 0,05 und 0,03 zeigten zu wenig Reserve am ersten Prüfpunkt. Der individuelle Faktor ist clamp(HP der gewählten Referenz / HP des Referenzfinales ihres Sektors, 0,8, 1,2). Für Schaden gilt entsprechend der feste Final-Basisschaden des Startsektors mal clamp(Referenzschaden / Final-Basisschaden des Referenzsektors, 0,8, 1,2). Darauf wirken Hb beziehungsweise Db und die regulären NG+- und Phasenfaktoren. So bleiben frühe Sektoren zugänglich und spätere Bosse erhalten feste, vergleichbare Budgets. Keine laufende Anpassung an den Spieler.

| Welle | H | D | Hb | Db | N / A / S bei q0 | I | Boss |
| ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| 10 | 1,06 | 1,05 | 1,06 | 1,05 | 6 / 3 / 1 | 2,24 s | ja |
| 25 | 1,17 | 1,17 | 1,17 | 1,17 | 8 / 3 / 2 | 2,09 s | nein |
| 50 | 1,39 | 1,42 | 1,42 | 1,51 | 10 / 4 / 2 | 1,96 s | ja |
| 100 | 1,88 | 2,04 | 1,98 | 2,29 | 13 / 4 / 3 | 1,81 s | ja |
| 200 | 3,05 | 3,64 | 3,35 | 4,51 | 16 / 5 / 4 | 1,68 s | ja |
| 500 | 9,56 | 11,04 | 11,95 | 17,66 | 23 / 6 / 4 | 1,51 s | ja |
| 1000 | 45,94 | 36,76 | 68,91 | 80,86 | 24 / 6 / 4 | 1,41 s | ja |

Die spätere Schwierigkeit wächst weiter. W1000 ist eine Langzeitmarke. Warnungen werden nicht verkürzt, und die Gegner verwenden ihre vorhandenen Angriffe, einschließlich Phasen und Immunitätsfenstern. Die vorhandenen Schiffssysteme, Fähigkeiten und Verbrauchsgrenzen gelten unverändert.

## Verbindliches Ziel für Build-Diversität

Endless soll unterschiedliche Spezialisierungen durch die Begegnungen wertvoll machen. Die Gegnerauswahl kennt weder investierte SP noch Ausrüstung, Flotte oder Kapitän. Es gibt keine Klassenboni gegen bestimmte Gegner und keine adaptiven Konter. Die folgenden Rezepte konkretisieren den vorhandenen Vorschlag. Die Produktionsfreigabe der Zahlen steht weiter aus.

| Wellentyp | Festes Begegnungsrezept | Taktische Entscheidung |
| --- | --- | --- |
| Schwarm | N+4 bis 28, Einzel-HP ×0,90, Schwerpunkt auf den zwei bis drei schwächeren verfügbaren Grundtypen | Flächenwirkung und schnelle Zielwechsel gegen viele Ziele. Einzelzielwaffen müssen nacheinander räumen. |
| Belagerung | N aus den zwei Typen mit höchster Grund-HP, normale Angriffstakte und Slots | Zähe Ziele und längerer Druck begünstigen Durchschlag, Belagerungsdrohnen und konzentriertes Feuer. |
| Elite | Jeder dritte Gegner stammt aus den zwei schwersten Typen und erhält HP ×1,8, dazwischen reguläre Gegner | Priorisierung und gezielte Fähigkeiten konkurrieren mit dem Räumen der Begleiter. Es werden vorhandene Angriffe verwendet. |
| Störung | Zwei von drei Gegnern aus dem vorhandenen Projektilpool, jeder dritte aus dem Gesamtpool | Fernfeuer belastet Abwehr und Aufmerksamkeit. Ohne Fernkampfpool gilt der Gesamtpool. Zusätzliche unsichtbare Störeffekte sind nicht vorgesehen. |
| Boss | Ein deterministisch ausgewählter, bereits besiegter Boss mit seinen Phasen und Modulen, Skalierung Hb/Db | Längere Einzelzielprüfung mit angekündigten Angriffen, begrenzten Abwehrladungen und Zielwahl. |
| Gemischt | Regulärer Gesamtpool mit den bestehenden Angriffs- und Sichtbarkeitsgrenzen | Wechselnde Ziele und Druckarten verlangen flexible Entscheidungen ohne erzwungenen Umbau. |

Außer Bosswellen rotiert der Typ über den Index der **Nichtbosswellen**. Dadurch bleiben alle fünf Typen auch bei Bossen alle fünf Wellen erhalten. Die nächste Zusammensetzung und ihre Warnung werden vor Beginn angezeigt. Bei fehlenden Typen wird deterministisch aus dem zulässigen Sektorpool ergänzt. Die sechs optionalen Herausforderungen bleiben eine getrennte Wahl und verändern keine Spielerwerte. Die Probe testet die Typen ohne zusätzlichen Herausforderungsbonus.

### Spezialisierungen und Kombinationen

Arsenal (A) verkürzt durch Hauptwaffenwirkung die Exposition. Drohnenkommando (D) verbessert fortlaufenden Drohnendruck und Interzeption. Bastion (B) nutzt abgewehrte Treffer und Gegenentladungen. Überleben (U) wirkt über Heilung und Reserven. Kommandant (K) nutzt Zielmarkierung, gezielte Unterbrechung und Ausweichfenster. Logistik (L) bietet begrenzten Ertrag und Ladungen innerhalb derselben Auszahlungsgrenzen. Jeder Baum bleibt auch ohne seine bevorzugte Wellenart nutzbar.

| Paar | Möglicher Vorteil | Zielkonflikt |
| --- | --- | --- |
| A+D | Hauptkanone und stetige Drohnen ergänzen sich | Wenig direkte Hüllensicherung |
| A+B | Kurze Gefechte und Rückwirkung abgewehrter Treffer | Weniger Heilungsreserve |
| A+U | Schaden mit Erholung zwischen Druckspitzen | Heilung ersetzt keine gezielte Abwehr |
| A+K | Präzise Haupttreffer auf markierte Ziele | Markierung bindet Zielwahl |
| A+L | Schnelle Abschlüsse mit begrenztem Mehrertrag | Wirtschaftspunkte fehlen bei Schutz und Kontrolle |
| D+B | Drohnenabfang und Bastion gegen Druckspitzen | Abfangereignisse können Bastion seltener aufladen |
| D+U | Laufender Drohnenschaden und Erholung | Unterstützungsrollen kosten offensive Drohnenplätze |
| D+K | Gemeinsame Zielwahl und Unterbrechung | Kontrolle verlangt passende Angriffsfenster |
| D+L | Kontinuierlicher Schaden und Wirtschaftsbonus | Obergrenzen gelten auch bei vielen Abschüssen |
| B+U | Schadensaufnahme und anschließende Heilung | Weniger Tempo bei zähen Einzelzielen |
| B+K | Schutz, Konter und gezielte Unterbrechung | Ausweichen kann Konterfenster verkürzen |
| B+L | Ausdauer und gesicherte Abschnittserträge | Mehrertrag entsteht erst bei erfolgreicher Abrechnung |
| U+K | Erholung und kontrollierte Angriffslücken | Weniger unmittelbarer offensiver Druck |
| U+L | Lange Versorgung und begrenzte Effizienz | Ressourcenlimits bleiben gemeinsam wirksam |
| K+L | Zielkontrolle und planbare Abschnittsgewinne | Markierung und Wirtschaft benötigen Zeit oder Kills |

Rumpf und Panzerung erhöhen die Reserve, Kanone und Antrieb verkürzen die Exposition. Schild und Reaktor verändern die verfügbaren Schutz- und Schadensfenster. Jäger liefern gleichmäßigen Einzelschaden, Bomber profitieren von Gruppen, Belagerungsdrohnen von Modulen. Schutz-, Stör- und Technikdrohnen belegen reguläre Plätze. Champion-Kapitän und Team, Forschung und Fertigung, Energieverteilung und Kommandobefehle bleiben bestehende Systeme mit ihren Grenzen. Es entstehen keine zusätzlichen Kampfboni aus der Wellenklassifikation.

Der Vergleich [Build-Diversität](MOD_01_BUILD_AUSWERTUNG.md) enthält gleiche SP-Budgets, Einzelwellen und fortgesetzte Abschnitte. Reichweite, Tempo und wiederholbarer Ertrag werden getrennt bewertet. Eine universelle Dominanz ist erst nach längeren Läufen mit manueller Steuerung auszuschließen. Bei Gleichstand oder abgeschnittenen Abschnitten bleibt die Rangfolge offen. Spätere Modi erhalten nach MOD-08 eigene Begegnungsanforderungen.

Die 30-Hz-Proben mit 24 SP je Build zeigen bei R9/W500 in der ursprünglichen Kurve 6/12 Einzelsiege für Arsenal und 7/12 für Arsenal+Überleben. Die übrigen Einzelbäume gewinnen dort keine Probe. Die 12 Fälle umfassen sechs Typen und zwei Seeds. Diese Kurve bevorzugt in diesem Vergleich schnellen Schaden deutlich. Bei R12/W491 erreichen dagegen alle Builds die Grenze von 20 Testwellen. Arsenal benötigt im Mittel 695,5 s für den Abschnitt, die Referenz 752,9 s. Arsenal+Logistik erzielt rechnerisch rund 53.061 wiederholbare Credits/h gegenüber 51.242 für Arsenal und 47.339 ohne SP. Die Erträge setzen die vorgeschlagene Prüfpunktabrechnung voraus und sind keine tatsächlich gebuchten Ressourcen.

Feste Abflachungen der späten Druckkurve wurden zusätzlich im Messwerkzeug geprüft. Für t=max(0,(w−150)/100) werden H und Hb durch 1+a·t und D und Db durch 1+b·t geteilt. V1 verwendet a=0,07 und b=0,17, V2 a=0,15 und b=0,45. V3 und V4 verwenden V2 und teilen zusätzlich Hb durch 1+c·t und Db durch 1+0,60t, mit c=0,12 beziehungsweise 0,35. Die Kurven wachsen weiter und gelten für jeden Build gleich. Die [Auswertung](MOD_01_BUILD_AUSWERTUNG.md) stellt die Varianten für R9/W500 und zusammenhängende Abschnitte W491–510 gegenüber. Die Varianten sind noch keine freigegebenen Produktionswerte.

V4 erlaubt in der isolierten R9/W500-Bossprobe 17/44 Siege. Im Abschnitt ab W491 schafft Arsenal in beiden Seeds vier Siege, Arsenal+Überleben jeweils neun. Arsenal ist im Vergleich am schnellsten je Sieg, Arsenal+Überleben führt bei Reichweite und gesicherten Credits/h. Das macht diese Kombination zu einem Prüfpunkt für Dominanz. Kein Lauf erreichte W510. Für eine Freigabe müssen längere Läufe, andere Bossarchetypen und manuelle Abwehr und Bewegung die Grenzen bestätigen. Die Daten belegen noch keine dauerhaft ausgeglichene Verteilung.

Die vollständige Regression wurde wegen des Speicherbedarfs der Grafiktests in 32 isolierten Teilgruppen ausgeführt. Alle 955 Tests bestanden, ohne Fehler oder übersprungene Tests.

## Herausforderungen und Versorgung

Eine Herausforderung gilt jeweils für den nächsten Abschnitt. Standard bleibt jederzeit wählbar. Bei fehlender Rolle bleibt die Option mit Begründung gesperrt. Keine Stapelung. Die folgenden Effekte sind die Messregeln, der Bonus gilt für wiederholbare Credits innerhalb des gemeinsamen Budgets.

| Wahl | Wirkung und Abwägung |
| --- | --- |
| Sturmflotte | +4 Gegner bis 28, Einzel-HP ×0,90, Spawnabstand ×0,85 bis zur Untergrenze; Flächenwirkung hilft. |
| Panzerverband | −2 Gegner, mindestens 2, normale HP ×1,25, Boss-HP ×1,15; Einzelzielschaden hilft. |
| Fernfeuer | Zwei von drei Auswahlen aus dem Fernkampfpool, jede dritte aus dem Gesamtpool; Fernabwehr gewinnt an Wert. |
| Nahkampfdruck | Zwei von drei Auswahlen aus dem Nahkampfpool, jede dritte aus dem Gesamtpool, +1 Angriffsplatz bis 4. |
| Wechselverband | Zwei aufeinanderfolgende Rollenblöcke; Block 2 startet erst nach dem Räumen von Block 1. |
| Bossdruck | −3 normale Gegner, mindestens 2, Boss-HP ×1,10 und Boss-Schaden ×1,12; weniger Gruppendruck. |

Alle sechs Herausforderungen geben +10 % wiederholbare Credits. Ein Bossprüfpunkt begleicht zuerst offene Schadensschuld. Ein lebendes Schiff erhält 5 % Maximalhülle als Grundreparatur und wählt höchstens eine Option. Vorgeschlagen werden zusätzlich 10 % Maximalhülle, eine verbrauchte Verteidigungsladung, eine temporäre Einheit bereits ausgerüsteter Munition/Scan/Reparaturzelle oder 20 Kommandopunkte. Dieselbe Option ist frühestens am zweiten folgenden Bossprüfpunkt wieder verfügbar; keine Option überschreitet bestehende Kapazitäten. Leihgaben sind laufgebunden und verfallen am Ende. Keine Wiederbelebung und keine Rücksetzung von Cooldowns, Forschung, Sternen oder permanentem Bestand. Ist eine Option nicht nutzbar, bleibt die Wahl offen oder wird übersprungen. Die Probe wählt bei weniger als 70 % Hülle bevorzugt Reparatur, danach eine fehlende Verteidigungsladung, Zelle, Scan, Munition oder Kommandopunkte. Sie prüft nicht alle Optionen mit eigens dafür ausgerüsteten Profilen.

## Vorgeschlagene Belohnungen und Abrechnung

Für wiederholbare Erträge und Limits gilt inzwischen die [produktive Wirtschaftskorrektur](MOD_01_WIRTSCHAFT.md). Die nachfolgenden ursprünglichen Beträge dokumentieren die Vergleichsbasis. Erstabschluss und einmalige Meilensteine bleiben gültig.

B(s) = gerundet [40 + 25 × (s−1) − 15/16 × max(0,s−7)²] Credits, mit s als Startsektor und Rundung zur nächsten ganzen Zahl bei 0,5 aufwärts. Die Abflachung ab S8 begrenzt den späten Credit-Vorteil gegenüber der Kampagne. Normale Welle 1 B, Boss inklusive Prüfpunkt 5 B. Jeder erstmalige Abschluss gibt 1 Juwel. Wiederholung gibt keine weiteren Juwelen. Ein Bossprüfpunkt gibt zusätzlich 1 Data Core. Die folgenden einmaligen Meilensteine sind separat abholbar und gelten für das Profil über alle Varianten hinweg.

| Welle | Credits | Cores | Juwelen zusätzlich |
| ---: | ---: | ---: | ---: |
| 25 | 2 B | 1 | 2 |
| 50 | 4 B | 2 | 3 |
| 100 | 8 B | 3 | 5 |
| 200 | 12 B | 5 | 8 |
| 500 | 20 B | 8 | 12 |
| 1000 | 40 B | 12 | 20 |

Beispiel ohne Bonus bei zehn Wellen bis zum Prüfpunkt 9 × B + 5 × B = 14 B. Für S1/S7/S15 sind das 560/2.660/4.620 Credits, ein Core und bei zehn neuen Wellen zehn Juwelen. Nach W200 sind es 4 × B + 5 × B = 9 B je Fünferabschnitt, also 360/1.710/2.970 Credits. Dauer und höhere Gefahr ändern den tatsächlichen Ertrag pro Minute.

Wiederholbare Auszahlungen werden im Vorschlag auf 100.000 Credits und 12 Cores je rollierenden 24 Stunden pro Slot begrenzt. Logistik darf höchstens 15 % zusätzliche Credits auf die Abschnittsbasis geben. Der Bonus ist min(0,15, max(0, (Gesamt−Basis)/B)), wobei Gesamt und Basis aus der bestehenden Logistik-Creditberechnung für B und die Radarstufe stammen. Ohne Logistik ist er null. Herausforderung und Logistik addieren sich auf die Abschnittsbasis, danach wird einmal abgerundet. Beide zählen in dieselbe Grenze. L3-Idle und L4-Core-Procs erzeugen im Endless keine zusätzlichen dauerhaften Ressourcen. Einmalige Meilensteine bleiben getrennt und erhalten keinen Bonus. Die Grenze wird erst bei tatsächlicher Buchung belastet und gilt über Neustarts und Varianten hinweg. Bestehende Wirtschaft und Kampagnenpreise bleiben unverändert.

Der erstmalige Abschluss und sein Juwel werden gemeinsam je Welle atomar gespeichert. Ein profilweiter Höchststand verhindert erneute Erstprämien bei NG+, Druckwechsel, Neustart oder Migration. Wiederholbare Abschnittserträge werden am Bossprüfpunkt mit Schlüssel aus Slot, Lauf-ID und Abschnitt genau einmal gebucht. Niederlage oder Aufgabe verwirft den ungesicherten Abschnitt. Meilensteinansprüche und Abholungen besitzen eigene dauerhafte Belege. Ein fehlgeschlagener Schreibvorgang behält den letzten gültigen Stand. Wiederaufnahme nutzt den gespeicherten Prüfpunkt samt Hülle, Cooldowns, Schuld, Verbrauch und Zufallszustand. Bei geänderter Ausrüstung bleibt nur sichere Ausfahrt. Lokale Uhrmanipulation ist ohne vertrauenswürdige Serverzeit nicht vollständig ausschließbar.

## Oberfläche und Rekorde

Für regulär erspielbare Juwelen schlägt die Meilensteinoberfläche zusätzlich 1/2/3/4/5 Juwelen bei 15/45/75/120/180 erstmals abgeschlossenen Kampagnenmissionen vor. Die Ansprüche werden pro Slot getrennt von den Champion-Shards und den Endless-Ansprüchen geführt. Belegte Altfortschritte können einmalig abgeholt werden. Weitere Kategorien behalten ihre bestehenden beziehungsweise separat zu planenden Belohnungen. Juwelen eröffnen keine exklusiven Kampfvorteile.

Die Moduswahl öffnet Startsektor, Druck, Herausforderung und Laufstatus. Der Kampf zeigt Welle, nächste Bossmarke, Warnungen und verfügbare Versorgung. Am Prüfpunkt erscheinen Ausfahrt, Fortsetzen und die verfügbare Auswahl samt Sperrzeit. Der Rekord zählt vollständig besiegte Wellen, bei Gleichstand die kürzere aktive Zeit. Er bleibt auch nach Niederlage erhalten. Schlüssel sind Slot, Regelversion, Inhaltsstand, NG+, Startsektor, Druck und Standard beziehungsweise Herausforderung. Die gewählten Herausforderungen bleiben im Laufprotokoll sichtbar. Die eigenständige Meilensteinoberfläche erhält die Kategorien Kampagne, Endless, Schiffsausbau, Champions, Spielmodi und Langzeitziele mit scrollbaren Einträgen, Fortschritt, Belohnung und Abholung.

## PvE-Prüfung

Die [Probe](../tools/probe_mod01_v2.py) verwendet den tatsächlichen PvE-Updatepfad und die vorhandenen Gegneraktionen, Kollisionen und Phasen. Der Adapter setzt die vorgeschlagenen Werte nur im Prozess. Er nutzt leere temporäre Datenverzeichnisse. Gegner erscheinen für die Messung näher als im Spiel, das Schiff bleibt fest bei (100,270). Skills werden automatisch aktiviert. Manuelles Ausweichen, Touch-Bedienung, reale Ladezeiten und die spätere Buchung sind nicht simuliert. Die Rohwerte credits/cores in den JSON-Dateien stammen aus dem PvE-Killpfad und sind keine vorgeschlagenen Auszahlungen.

Profile sind früh R1, Module 1, Spielerlevel 5, S1; mittel R6, Kanone/Antrieb 7, Reaktor 6, Hangar 4, Schild/Panzerung/Reparatur/Radar 5, Spielerlevel 30, S7; spät R12, Module 15, Spielerlevel 60, S15. Einzelproben ohne SP laufen auf NG+0. Mittlere Einzelbäume verwenden 24 SP. Der späte 90-SP-Mischbuild nutzt NG+3, Hangar, Kommando, Energie und fünf maximale Champions. Für NG+0/1 dienen 66 SP aus Arsenal, Drohnenkommando und Bastion als zulässiger Mischbuild. Das späte Profil ist ein Endgame-Stresstest und kein frisches NG+0-Profil. Der Mehrwellenlauf trägt denselben PvE-Zustand weiter. Bossauswahl und Spawnfolge sind mit Seeds 1901 und 1729 reproduzierbar, jeweils 30 Hz. Ein Zeitlimit von 180 s je Probe dient nur dem Werkzeug.

Die [Einzelproben](MOD_01_PVE_V2_SAMPLES.json), [Mehrwellenläufe](MOD_01_PVE_V2_CONTINUOUS.json), [Herausforderungen](MOD_01_PVE_V2_CHALLENGES.json), [Kampagnenreferenzen](MOD_01_PVE_V2_CAMPAIGN.json) und [Langzeit-/NG+-Proben](MOD_01_PVE_V2_EXTENDED.json) sind getrennt abgelegt. Reproduktion mit `python -B tools/probe_mod01_v2.py --suite samples --workers 3 --out reports/MOD_01_PVE_V2_SAMPLES.json` und entsprechend `continuous`, `challenges`, `campaign` oder `extended` mit dem passenden Ausgabepfad. `python -B tools/summarize_mod01_v2.py` erstellt die [Auswertung](MOD_01_PVE_V2_AUSWERTUNG.md).

Die zusammenhängenden Läufe tragen die Hülle und Laufzeitzustände weiter. Der Messautomat repariert an Bossprüfpunkten nach obiger Regel. Der Vorschlag zur Abrechnung wurde rechnerisch auf die gesicherten Abschnitte angewandt. Die persistente Transaktion selbst ist noch zu implementieren und zu prüfen.

- Früh überstanden beide Läufe den ersten Boss. Sie endeten nach 15 beziehungsweise 11 Siegen bei rund 380 und 293 Sekunden. Die isolierte W10 gelang zweimal mit im Median 90,7 % Resthülle. Der kumulierte Hüllenschaden bleibt relevant.
- Mitte erreichte ein Lauf W100 mit 54,6 % Resthülle, der andere verlor in W100 nach 99 Siegen. Die Laufzeit lag bei etwa 44 bis 45 Minuten.
- Spät erreichten beide NG+3-Mischbuilds W100 mit voller Hülle nach rund 34 bis 35 Minuten. In den vollständigen Ziel-1000-Läufen endeten sie nach W585 beziehungsweise W684. Das ist eine Spannweite zweier automatisierter Läufe, keine Prognose für alle Spieler.
- Der Zeitproxy für wiederholbare Kill-Credits ergibt Mitte 685/678 und spät rund 1.353/1.508 Credits pro Minute für Kampagne/Endless. Der späte Vorteil von rund 11 % ist vor Freigabe zu bewerten. Die zunächst höhere S15-Basis von 390 Credits hätte rund 32 % Vorteil ergeben. Der Proxy verwendet ungeskillte NG+0-Referenzen und lässt Quests, Idle, einmalige Meilensteine und Logistik aus. Früh verloren beide die Kampagnen-Bossreferenz, daher ist dort kein fairer Vergleich möglich.
- Bei 24 SP in der Mitte gewannen in W200 Arsenal und Überleben je eine Probe, die vier übrigen Einzelbäume verloren. Die beiden Seeds je Standardwelle und ein Seed je Baum reichen für Hinweise, nicht für belastbare Quoten. Der feste Schiffspunkt und automatische Einsatz können insbesondere defensive Builds benachteiligen.

65 Champion-Regressionstests und drei Tests der Vorschlagsregeln bestanden. Die vorherige vollständige Regression umfasste 947 bestandene Tests. Die manuelle Champion-Sichtabnahme bleibt offen. Endlose Buchung, Wiederaufnahme und UI sind Konzept und wurden noch nicht als produktive Funktionen getestet.

## Freigabe

Zur Entscheidung stehen die oben genannten Skalierungs-, Versorgungs- und Belohnungszahlen einschließlich des späten Credit-Vorteils. Die Grundregeln bleiben beschlossen. Vor produktiver Einführung sind insbesondere manuelles Ausweichen, die Bedienung und die atomare Buchung im tatsächlichen Modus zu prüfen. Es wurden keine produktiven Wirtschafts-, Champion- oder Spielstandwerte geändert.

## Historische Validierung des begrenzten Vorentwurfs

[Messdaten](MOD_01_PROBEMESSUNG.csv) und [Probe](../tools/probe_mod01_concept.py) sind reproduzierbar. 192 isolierte PvE-Proben mit Seeds 1901 und 1729 bei 30 FPS endeten mit 192 Siegen. Sie testen einzelne Wellen oder einzelne Bossbegegnungen, keine vollständigen Endless-Läufe. Der Probeprozess nutzt ein temporäres Datenverzeichnis. Die CSV enthält theoretischen Kanonen- und Drohnen-DPS, Kampfdauer und Resthülle.

Früh ist R1, alle Module 1, Spielerlevel 5. Mitte ist R6, Kanone/Antrieb 7, Reaktor 6, Hangar 4, Schild/Panzerung/Reparatur/Radar 5, Spielerlevel 30. Spät ist R12, alle Module 15, Spielerlevel 60. Die Einzelbäume verwenden die vorhandenen 6/24/36-SP-Vorgaben, jeweils gegen dieselbe Ausrüstung ohne SP. Der zusätzliche 90-SP-Stresstest kombiniert Arsenal 30, Drohnen 24, Bastion 12, Überleben 12, Kommandant 6 und Logistik 6 sowie Innenräume. Er ist ein Endgame-Modell und kein frisch erreichbares NG+0-Profil. Keine Champions in den Profilen.

Die Probe steuert gezielte offensive Fähigkeiten, Schildimpuls, verfügbare Heilung und im Mischprofil ausgewählte Innenraumfunktionen automatisch. Sie verwendet feste Schiffspositionen und kein manuelles Ausweichen. Bossauswahl und Startpositionen sind für die Probe fixiert, normale Spawns und Angriffslimits werden im Messprozess überlagert. Boss-Wartezeitverkürzung, volle Seed-Auswahl, Prüfpunktversorgung und Buchung sind noch nicht implementiert oder getestet. Die Proben belegen daher Kampfverhalten ausgewählter Situationen, keine Siegquote kompletter Läufe.

#### Einzelbäume bei q0

N bedeutet normale Welle, B die anschließende Bosswelle. Pro Zelle stehen Sekunden / Resthülle für N und danach B. Mediane aus zwei Seeds, Hülle auf ganze Prozent gerundet. A = Arsenal, D = Drohnenkommando, B = Bastion, U = Überleben, K = Kommandant, L = Logistik.

| Build | Früh N / B | Mitte N / B | Spät N / B |
| --- | --- | --- | --- |
| none | 18,4 / 99 %; 48,8 / 39 % | 21,3 / 100 %; 44,0 / 54 % | 20,8 / 100 %; 16,9 / 100 % |
| A | 14,2 / 100 %; 31,9 / 70 % | 15,8 / 100 %; 27,0 / 73 % | 17,7 / 100 %; 13,2 / 100 % |
| D | 17,1 / 100 %; 43,9 / 46 % | 20,1 / 100 %; 39,2 / 64 % | 20,5 / 100 %; 17,0 / 100 % |
| B | 18,1 / 99 %; 43,9 / 49 % | 21,3 / 100 %; 41,8 / 65 % | 20,8 / 100 %; 16,9 / 100 % |
| U | 15,7 / 100 %; 47,1 / 68 % | 20,8 / 100 %; 41,4 / 83 % | 19,7 / 100 %; 16,9 / 100 % |
| K | 17,7 / 99 %; 47,9 / 33 % | 22,1 / 99 %; 41,9 / 56 % | 20,8 / 100 %; 16,9 / 100 % |
| L | 17,8 / 99 %; 46,5 / 43 % | 21,0 / 100 %; 42,6 / 58 % | 20,1 / 100 %; 16,9 / 100 % |

#### Druckstufen am späten Referenzboss

q2 bei W145 ist eine hypothetische Stressprobe vor der vorgesehenen Freischaltung nach W150.

| Build, spät | q=1 Boss | q=2 Boss |
| --- | --- | --- |
| none | 18,2 / 100 % | 18,7 / 100 % |
| A | 13,4 / 100 % | 13,8 / 100 % |
| D | 18,0 / 100 % | 19,3 / 100 % |
| B | 18,2 / 100 % | 18,7 / 100 % |
| U | 18,2 / 100 % | 18,7 / 100 % |
| K | 17,8 / 100 % | 19,2 / 100 % |
| L | 18,2 / 100 % | 18,7 / 100 % |
| mixed90 | 13,3 / 100 % | 13,0 / 100 % |

#### Herausforderungen in der Mitte

Je zwei Seeds, gleiche Ausrüstung ohne SP. Die Challenge wirkt sowohl auf die normale Welle als auch auf den Boss. Namen entsprechen den Regeln oben.

| Variante | Welle 64 | Boss 65 |
| --- | --- | --- |
| standard | 21,3 / 100 % | 44,0 / 54 % |
| storm | 26,9 / 100 % | 44,0 / 54 % |
| armor | 20,6 / 99 % | 47,3 / 42 % |
| ranged | 26,2 / 97 % | 44,0 / 54 % |
| close | 20,8 / 100 % | 44,0 / 54 % |
| switch | 27,8 / 100 % | 44,0 / 54 % |
| boss | 17,8 / 100 % | 46,0 / 48 % |

#### Späte Einzelproben

| Build | q | W999 normal | W1000 Boss |
| --- | ---: | --- | --- |
| none | 0 | 30,5 s / 100 % | 16,9 s / 100 % |
| none | 2 | 30,5 s / 100 % | 18,7 s / 100 % |
| mixed90 | 0 | 27,1 s / 100 % | 13,0 s / 100 % |
| mixed90 | 2 | 28,1 s / 100 % | 13,0 s / 100 % |

Die Werte zeigen auch eine offene Schwäche. Sehr starke Schiffe überleben den isolierten späten Boss fast unbeschädigt. Mehr HP allein würde den Kampf verlängern. Vor Freigabe müssen komplette Läufe mit tatsächlicher Bossauswahl, taktischer Taktung und Ressourcenverbrauch zeigen, ob die geplanten Rollenwechsel und Warnungen genügend Druck erzeugen. Besonders relevant sind höhere freigeschaltete NG+-Grade und gemischte Builds. Die zwei Seeds erlauben keine belastbare Erfolgswahrscheinlichkeit.

Reproduktion im Projektstamm

```powershell
foreach ($seed in 1901,1729) {
    python -B tools/probe_mod01_concept.py --seed $seed --tier 0
    python -B tools/probe_mod01_concept.py --seed $seed --tier 0 --mixed
    foreach ($q in 1,2) {
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --profile late
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --mixed
    }
    foreach ($q in 0,2) {
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --profile late --wave 999 --scenario normal --risk standard --tree none
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --wave 999 --scenario normal --risk standard --mixed
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --profile late --wave 1000 --scenario boss --risk standard --tree none
        python -B tools/probe_mod01_concept.py --seed $seed --tier $q --wave 1000 --scenario boss --risk standard --mixed
    }
}
```

Vor Umsetzung erforderlich sind vollständige Mehrwellenproben mit allen Ressourcen, unterschiedlichen FPS, manuellem Ausweichen und mehreren NG+-Graden, ein Vergleich der Credits pro aktiver Minute mit Kampagnenwiederholungen sowie Prüfungen für Absturz, Rücksprung, doppelte Buchung und Slotwechsel. Die endgültige Freigabe der Zahlen steht aus.
