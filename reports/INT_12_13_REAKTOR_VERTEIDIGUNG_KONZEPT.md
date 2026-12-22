# INT-12 und INT-13 – Reaktor und Verteidigungsleitstand

Konzeptstand · Vorschlag zur Freigabe. Die folgenden Werte und Schnittstellen sind Planungswerte. Sie verändern noch keine Spiellogik, Spielstände oder Forschungsfreigaben.

## 1. Ausgangslage und Ziel

Der Reaktor verteilt ein knappes Budget auf Hauptwaffe, offensive Drohnen und Schutz. Der Verteidigungsleitstand bietet gezielt aktivierbare Antworten auf unterschiedliche Angriffstypen. Beide Räume ergänzen Werft, Nexus, Hangar und Kommandozentrale. Sie ersetzen deren Fähigkeiten nicht.

| Bestand | Bedeutung für den Entwurf |
| --- | --- |
| [Raumregeln](../fortress_room_system.py) und [Kaufpfad](../module_system.py) | Reaktor und Verteidigung sind als Orte ab R11 beziehungsweise R10 vorgesehen. Funktionale Raumränge sind für diese beiden Orte noch nicht definiert. Raumkäufe prüfen Rumpf, höchsten erreichten Kampagnenstand und Ressourcen. |
| [Kampfpfad](../pve_system.py) und [Bastion](../skilltree_v2/bastion.py) | Bestehende Panzerung, Schildimpuls, Bastion-Barriereschutz und nachgelagerte Schutzsysteme besitzen eigene Regeln. Kontinuierliche Treffer werden bereits an Schildgrenzen aufgeteilt. |
| [Hangar](../interior_hangar.py) | Schutzdrohnen und Technikimpulse haben begrenzte Einsätze. Die offensive Rolle eines belegten Platzes entfällt entsprechend. |
| [Kommando](../interior_command.py) | 100 maximale Kommandopunkte, Start 50, Regeneration 3/s. Letzte Bastion verschiebt begrenzt Schaden und erzeugt eine spätere Zahlungspflicht. |
| [Forschung](../interior_research.py) und [Forschungsgefecht](../research_combat.py) | F08 und F11 sind gesperrt. F05 besitzt zwei Frontfeld-Einsätze, jeweils 2 s, 8 % Maximalhülle und 18 s Sperre. |

Alle folgenden Zahlen sind vorgeschlagene Startwerte für spätere kontrollierte PvE-Tests. Die Rechenbeispiele sind Modellrechnungen, keine gemessenen Kampfresultate.

## 2. Ausbau und Kosten

Die Ränge werden nacheinander gekauft. Die Kampagnenzahl entspricht dem Wert höchster erreichter Kampagne im vorhandenen Kaufpfad. Die Rumpf- und Kampagnengrenzen gelten gemeinsam. Preise sind je Kauf angegeben.

| Raum und Rang | Rumpf | Kampagne | Credits | Cores | Freischaltung |
| --- | --- | --- | --- | --- | --- |
| Verteidigung I | R10 | 2 | 28.000 | 8 | Kinetischer Ableiter, 1 Einsatzplatz |
| Verteidigung II | R11 | 3 | 75.000 | 17 | Strahlverteiler, 2 Einsatzplätze |
| Verteidigung III | R12 | 4 | 180.000 | 34 | Stoßanker, 2 Plätze für 3 Systeme |
| Reaktor I | R11 | 3 | 90.000 | 20 | Manuelle Energieverteilung, 6 Einheiten |
| Reaktor II | R12 | 4 | 220.000 | 42 | 8 Einheiten, weiterhin 1 Reserve |
| **Verteidigung gesamt** | | | **283.000** | **59** | |
| **Reaktor gesamt** | | | **310.000** | **62** | |

Zusammen ergeben sich 593.000 Credits und 121 Cores. Forschung und Fertigung werden separat bezahlt. Die Preise sind ein Vorschlag für die späte Entwicklung. Bei angenommenen frei verfügbaren 500 beziehungsweise 2.000 Credits/min entsprechen die Raumkosten rund 1.186 beziehungsweise 297 aktiven Minuten. Cores, andere Ausgaben und vorhandenes Guthaben können den tatsächlichen Zeitraum stark ändern. Diese Annahmen stellen keine gemessenen Einkommen dar. Für eine spätere Freigabe ist ein Vergleich mit den dann aktuellen Wirtschaftsdaten erforderlich.

Die Ränge sind unabhängig kaufbar. Weder der Reaktor noch der Leitstand verlangt vorher den jeweils anderen Raum. Dadurch bleiben defensive und offensive Investitionswege möglich. Die Forschungstechnologien folgen ihren eigenen Voraussetzungen.

## 3. Reaktor

### 3.1 Energieverteilung

Die Einstellung besteht aus ganzzahligen Einheiten W für Waffen, D für Drohnen und V für Verteidigung. Es gelten jeweils 0 bis 4 Einheiten und W + D + V = Budget. Ohne gekauften Reaktor gelten alle Faktoren 1. Der Raum verändert keine vorhandenen Werftwerte.

| Rang | Budget | Vorgabe bei Erstkauf | Fähigkeit |
| --- | --- | --- | --- |
| I / R11 | 6 | 2 / 2 / 2 | Verteilung und Anschluss der einmaligen Forschungsreserve |
| II / R12 | 8 | 3 / 3 / 2 | Zwei zusätzliche Einheiten, weiterhin höchstens 4 je Bereich |

Bei Rang II ergänzt der Aufstieg die vorhandene Verteilung um zwei Einheiten. Die Vorgabe verteilt sie in der Reihenfolge W, D, V auf Bereiche mit freiem Platz und beginnt bei Bedarf erneut bei W. Bei 2/2/2 ergibt das 3/3/2. Bereits verteilte Einheiten bleiben erhalten. Es entsteht keine Heilung oder Aufladung. Ein Spieler kann die Einheiten anschließend frei verschieben.

Außerhalb des Kampfes ist die Verteilung kostenlos änderbar. Im Kampf verschiebt eine bestätigte Aktion genau eine Einheit von einem Bereich in einen anderen. Danach sperrt eine gemeinsame Uhr 2 s lang jede weitere Verschiebung. Quelle und Ziel müssen gültig sein. Die Anzeige zeigt Verteilung, Faktoren und Restzeit vor der Bestätigung. Pausen halten die Simulationsuhr an. Phasenwechsel, Unterbrechungen und Nachladen erzeugen weder Einheiten noch eine zusätzliche Reserve.

### 3.2 Wirkungsformeln

- Hauptwaffe: M_W = 1 + 0,08 × (W − 2). Der Faktor wirkt einmal auf den Hauptwaffenschaden nach dessen bisheriger Berechnung. Krit, Munition und zugehörige Effekte erhalten keinen zweiten Reaktorfaktor.
- Offensive Drohnen: M_D = 1 + 0,08 × (D − 2). Der Faktor wirkt einmal auf den vorhandenen Drohnenschaden. Er verändert weder Drohnenzahl noch Takt, Ladungen oder Unterstützungseffekte.
- Verteidigung: M_V = 1 − 0,06 × (V − 2). Der verbleibende feindliche Schaden wird damit nach vorhandener Panzerung, Schild und vorhandenen Barrieren, vor dem neuen aktiven Verteidigungssystem bewertet. Bei V = 0 steigt dieser Rest um 12 %, bei V = 4 sinkt er um 12 %.
- Champions, Heilung, Ressourcengewinn, Cooldowns und reine Unterstützung bleiben unverändert. Kein Reaktorbonus wird ein zweites Mal über Arsenal oder Drohnenkommando eingerechnet. Die Bonusquelle bleibt am Treffer nachvollziehbar.

Für Geschosse wird der Faktor beim tatsächlichen Abschuss festgehalten. Bei einem kontinuierlichen Strahl gilt die Verteilung für den jeweiligen Zeitabschnitt. Ein Wechsel innerhalb eines Schadensintervalls teilt dieses an der Wechselzeit. Explosionen und abgeleitete Effekte übernehmen genau den ursprünglichen Quellenfaktor. Kein gespeicherter Schuss bekommt beim Treffer einen zweiten Faktor. Drohnenfähigkeiten behalten ihre bisherigen eigenen Grenzen.

### 3.3 Beispielverteilungen

| Rang und W/D/V | Hauptwaffe | Drohnenschaden | Eingehender Restschaden | Entscheidung |
| --- | --- | --- | --- | --- |
| I · 2/2/2 | 100 % | 100 % | 100 % | Neutral |
| I · 4/2/0 | 116 % | 100 % | 112 % | Kanonenfokus mit Risiko |
| I · 0/2/4 | 84 % | 100 % | 88 % | Schutz mit weniger Hauptwaffenschaden |
| II · 3/3/2 | 108 % | 108 % | 100 % | Ausgewogen |
| II · 4/4/0 | 116 % | 116 % | 112 % | Offensiv, höhere Belastung |
| II · 4/2/2 | 116 % | 100 % | 100 % | Kanonenfokus |
| II · 2/2/4 | 100 % | 100 % | 88 % | Schutz |
| II · 4/0/4 | 116 % | 84 % | 88 % | Kanone und Schutz, weniger Drohnenschaden |

## 4. Verteidigungsleitstand

Die Systeme werden vor dem Gefecht konfiguriert und im Gefecht manuell aktiviert. Rang I bietet einen Platz, Rang II und III zwei Plätze. Die Systeme eines Typs können nur einmal ausgerüstet werden. Es ist höchstens ein System gleichzeitig aktiv. Die gemeinsame Sperre endet 1 s nach dem Ende seiner 2-s-Aktivierung. Alle Ladungen gelten pro Gefecht, ohne Nachladen durch Runden- oder Phasenwechsel.

| System | Ab Rang | Ladungen | Sperre ab Start | Dauer | Wirkung auf verbleibenden Schaden |
| --- | --- | --- | --- | --- | --- |
| Kinetischer Ableiter | I | 2 | 16 s | 2 s | 25 % gegen direkt eintreffende Projektile, maximal 4 % Maximalhülle je Aktivierung |
| Strahlverteiler | II | 2 | 20 s | 2 s | 30 % gegen aktive Strahlen und kontinuierlichen Strahlschaden, maximal 4 % Maximalhülle je Aktivierung |
| Stoßanker | III | 1 | 30 s | 2 s | 35 % gegen Flächen- oder Körperkontakt, maximal 6 % Maximalhülle je Aktivierung |

Für den Ableiter gilt zusätzlich das bestehende Frontfenster von ±45° zur Schiffsfront. Ein nur optisch vorbeifliegendes Projektil verbraucht keinen Schutz. Der Strahlverteiler benötigt einen tatsächlichen Kontakt mit einem aktiven Strahl. Der Stoßanker wirkt auf echte Flächen- und Kontaktpakete. Schäden durch Schulden, Selbstkosten, Heilung und nicht feindliche Ereignisse zählen nie als Angriffe.

Ein Schadensereignis erhält genau eine Angriffsklasse. Ein separater, tatsächlich ausgelöster Einschlag kann eine eigene Flächenwirkung sein. Derselbe Schaden darf dabei nicht als Projektil und Fläche doppelt verarbeitet werden. Die Schutzwirkung beträgt min(Wirkungsanteil × Restschaden, noch verfügbares Aktivierungslimit). Das Limit ist ein gemeinsames Konto je Aktivierung. Mehrere Treffer, Strahltakte und Bildratenwechsel teilen dieses Konto. Bei fortlaufendem Schaden sind Beginn, Ende und Aufteilung der Zeitabschnitte zu berücksichtigen. Nach Verbrauch des Limits endet die Wirkung vorzeitig. Ein Fehlschlag verbraucht die Aktivierung, aber keinen Schadensbetrag.

Der Leitstand erzeugt keine dauerhafte Immunität. Eine kleine Einzelattacke kann durch bestehende zusätzliche Schutzschichten vollständig abgefangen werden. Der Leitstand allein verhindert höchstens den jeweiligen Anteil und das Hüllenlimit. Die Oberfläche zeigt Angriffsklasse, aktive Zeit, Ladungen, Sperre und Restlimit.

## 5. Forschungsanschluss F08 und F11

Die bestehende Forschung und Fertigung behalten ihre Preise, Zeitregeln, Plätze und Abhängigkeiten. Beide Technologien bleiben bis zur Implementierung und Prüfung des folgenden Vertrags gesperrt.

| Technologie | Zusätzliche Raumvoraussetzungen | Bestehende Voraussetzungen | Forschung | Fertigung |
| --- | --- | --- | --- | --- |
| F08 Reservefeldgerät | Reaktor I, Verteidigung I | R11, Labor II, F05 erforscht; F05 als Fertigungsteil | 28.000 Credits, 12 Cores, 50 min | 4.500 Credits, 4 Cores; ein F05 wird umgerüstet |
| F11 Verbundkern | Reaktor II, Verteidigung II | R12, Labor III, Kommando I, F08 erforscht; F08 als Fertigungsteil | 65.000 Credits, 26 Cores, 90 min | 15.000 Credits, 12 Cores; ein F08 wird umgerüstet |

Die Raumränge gelten für Forschungsstart, Fertigung und Ausrüstung. Labor- und Kommandoanforderungen verwenden die tatsächlich wirksamen Ränge einschließlich zulässiger Grundfreischaltungen. Forschungsabschluss und Besitz bleiben bei späteren Änderungen erhalten. Beide Geräte belegen denselben Zusatzgeräteplatz wie F05. F11 ersetzt F08 bei der Fertigung und übernimmt dessen Feldfunktion.

Eine Reaktorreserve ist ein separates, einmaliges Einsatzrecht pro aktivem PvE-Gefecht. Sie existiert nur mit Reaktor I und Verteidigung I sowie einem ausgerüsteten passenden Gerät. Sie wird weder regeneriert noch durch Raumwechsel, Umrüstung, Phasenwechsel oder Neustart eines pausierten Gefechts neu vergeben.

- F08 erlaubt nach Verbrauch der zwei regulären F05-Einsätze genau einen zusätzlichen Feldeinsatz. Die 18-s-Sperre, 2 s Dauer, 8 % Hülle und das Frontfenster bleiben unverändert. Der Spieler bestätigt die Verwendung der Reserve ausdrücklich. Ohne gültigen Einsatz wird sie nicht verbraucht.
- F11 bietet zusätzlich vor dem Gefecht die Wahl zwischen Feldreserve und Kommandoreserve. Im Feldmodus gilt genau die F08-Regel. Im Kommandomodus kann der Spieler einmal 20 Kommandopunkte bei einem gültigen Befehl sparen, mindestens bis 0 Punkte Kosten. Notfallprotokoll, Totaloffensive und Letzte Bastion sind ausgeschlossen. Alle Ziel-, Zeit-, Sperr- und sonstigen Bedingungen gelten weiter. Die Reserve wird erst bei erfolgreicher Ausführung verbraucht. Im Kommandomodus gibt es keinen dritten Feldeinsatz.
- Ein abgebrochener oder ungültiger Versuch verändert weder Reserve noch Punkte oder Sperren. Bei Abschluss oder Abbruch des Gefechts wird der Laufzeitzustand verworfen. Ein neu gestartetes echtes Gefecht erhält seine normalen Anfangswerte.

Der Vertragsvorschlag sieht einen zentralen Reservestatus mit den Zuständen bereit und verbraucht sowie der vorgewählten Verwendung vor. Die Kauf- und Ausrüstungsprüfung liest dieselben Anforderungen. Der Kampfpfad prüft zuerst alle Voraussetzungen und bucht anschließend Reserve und Wirkung gemeinsam. F08 und F11 dürfen keine separate Reserve anlegen. Die bestehenden Forschungs- und Fertigungspfade bleiben die Quelle für Besitz und Umrüstung.

## 6. Zusammenspiel im Kampf

Der zentrale Schadenspfad behält seine bestehenden Schutzschritte. Für neue feindliche Schadensereignisse folgt nach vorhandener Panzerung, Schild, Bastion-Barriere und Hangarschutz die Reaktorbeteiligung. Danach folgen der passende aktive Leitstandsschutz, F05/F08/F11 und die bestehende Schuldverschiebung der Letzten Bastion. Erst danach wird Hüllenschaden gebucht und die vorhandene Rettungslogik ausgewertet. Für laufende Treffer werden Zeitgrenzen und Limitverbrauch genau einmal verarbeitet. Idle-Schutz, Selbstkosten und fällige Bastionsschulden bleiben von den neuen Schritten ausgenommen.

| System | Vertrag |
| --- | --- |
| Arsenal | Reaktor wirkt einmal auf den Hauptwaffenanteil. Zusatzprojektile und abgeleitete Explosionen erben den Quellenfaktor. Treffer- und Kritregeln bleiben erhalten. |
| Drohnenkommando und Hangar | Nur offensiver Drohnenschaden erhält M_D. Schutz, Störung, Technikladungen und Staffelfunktionen erhalten keine zusätzlichen Auslösungen. Bestehende Drohnenlimits bleiben unverändert. |
| Bastion und Überleben | Bisherige Schild-, Barriere-, Heil- und Rettungsregeln bleiben bestehen. Der Leitstand heilt nicht und erzeugt keine Schildabsorption für Nexus-Auslöser. |
| Kommandozentrale | Kommandoboni bleiben im bisherigen Schadenspfad. Reserve spart höchstens einmal Punkte. Letzte Bastion verschiebt Schaden weiterhin mit voller späterer Zahlung. |
| Champions | Bisherige Champion-Effekte bleiben unverändert. Reaktor verstärkt weder Champion-Schaden noch deren Abklingzeiten. |
| Forschung und Fertigung | Geräte benötigen ihren bestehenden Ausrüstungsplatz. F08/F11 fügen keinen vierten Platz hinzu. Die Scan-Funktion und Reparaturzellen bleiben getrennt. |

Für die spätere Implementierung braucht jedes feindliche Ereignis eine eindeutige Angriffsklasse und eine Ereigniskennung. Direkte Projektile, aktive Strahlen sowie Fläche und Kontakt müssen zuverlässig unterscheidbar sein. Bei nicht klassifizierbaren Altangriffen greift kein neuer spezialisierter Leitstandsschutz. Der vorhandene Schutz bleibt wirksam. Die Anzeige nennt diese Einschränkung bei fehlender Klassifizierung.

## 7. Mathematische Prüfung

### 7.1 Offensive Verteilung

Bei gleicher Ausrüstung und gleichem Gegner seien Hauptwaffen-DPS P, offensive Drohnen-DPS D und sonstiger Schaden C. Ohne Reaktor gilt P + D + C. Mit Reaktor gilt P × M_W + D × M_D + C. Bei 600 / 400 / 100 DPS ergeben sich mit 4/4/0 insgesamt 1.260 statt 1.100 DPS. Der eingehende Restschaden steigt dabei um 12 %. Die Aufteilung 4/2/2 ergibt 1.196 DPS bei unverändertem eingehendem Restschaden. 2/2/4 ergibt 1.100 DPS bei 12 % weniger eingehendem Restschaden. Alle Beispiele verwenden Budget 8 und unveränderte Trefferquoten.

Eine einzelne Quelle wächst durch den Reaktor höchstens auf 116 % ihres vorherigen Werts. Bei einem isolierten Totaloffensiven-Faktor von 2,00 ergibt sich höchstens 2,32 × der entsprechende Schaden vor Reaktor und Befehl. Andere bereits wirksame Boni sind im Ausgangswert enthalten. Der Reaktor dupliziert keine Projektile und verkürzt keine Intervalle. Die temporären Befehle behalten ihre bisherige gegenseitige Ausschließung und ihre Sperren.

### 7.2 Schutzschichten

Beispiel mit 100.000 Maximalhülle, 20 % vorhandener Schadensreduktion, normalem Schildimpuls mit 75 % Absorption und V = 4. Ein gültiger direkter Treffer mit 60.000 Rohschaden erreicht nach dem Schild 12.000. Der Reaktor reduziert diesen Rest auf 10.560. Ein aktiver Ableiter verhindert 2.640, es bleiben 7.920. Ein bereitstehendes Frontfeld kann diese 7.920 absorbieren und behält 80 Kapazität. Bei einem zweiten identischen Treffer innerhalb derselben Aktivierung verbleiben beim Ableiter nur 1.360 seines 4.000-Limits. Nach dem Restfeld von 80 gehen 9.120 Schaden weiter. Der Schutz ist dadurch auch bei hoher Trefferfrequenz begrenzt.

Ohne Schild und weitere Schutzschichten liefert derselbe erste Treffer 60.000 × 0,80 × 0,88 = 42.240. Der Ableiter verhindert wegen seiner Grenze höchstens 4.000. Ein volles Frontfeld nimmt weitere 8.000 auf. Bei aktiver Letzter Bastion und erfüllter Hüllenschwelle können von den verbleibenden 30.240 höchstens 18.000 als Schuld verschoben werden. 12.240 werden sofort gebucht, die 18.000 bleiben zahlbar. Eine vorhandene Bastion-Barriere oder Schutzdrohne würde vorher separat wirken.

Ohne Limits ergeben 20 % bestehende Reduktion, 75 % Schild, 12 % Reaktor und 25 % Ableiter gemeinsam 1 − 0,80 × 0,25 × 0,88 × 0,75 = 86,8 % Vermeidung. Die Werte werden multipliziert. Die tatsächliche Wirkung sinkt bei leerem Schutzkonto, unpassendem Angriffstyp oder fehlendem Trefferfenster. Der Stoßanker hat zwar einen höheren Anteil, gilt für andere Klassen und kann nicht gleichzeitig mit dem Ableiter aktiviert werden.

### 7.3 Ressourcen und Einsatzhäufigkeit

Der Ableiter kann höchstens 2 × 4 % = 8 %, der Strahlverteiler 2 × 4 % = 8 % und der Stoßanker 1 × 6 % = 6 % Maximalhülle pro Gefecht vermeiden. Mit zwei Plätzen können höchstens 16 % über zwei unterschiedliche Systeme verhindert werden. Dies sind Obergrenzen bei passenden Angriffen. Der gemeinsame Aktivierungsabstand verhindert überlappende Wirkungen. Ein Gerät mit F08 erreicht bei drei vollständigen Feldnutzungen insgesamt höchstens 24 % Absorption über mindestens 36 s zwischen erster und dritter Aktivierung. Ohne Reserve sind es 16 %. Die Felder gelten nur bei ihren zulässigen Fronttreffern.

Die Reservealternative spart einmal 20 Kommandopunkte, entsprechend etwa 6,7 s normaler Regeneration bei 3 Punkten/s. Sie verkürzt keine Sperre. Ein Befehl für 40 Punkte kostet einmal 20. Bei 50 Startpunkten und höchstens 3 Punkten/s bleibt das gesamte verfügbare Budget bis zur Zeit t höchstens 50 + 3t, zuzüglich höchstens 20 einmaliger Ersparnis. Die Obergrenze von 100 gespeicherten Punkten und die bestehenden Befehlszeiten gelten weiterhin.

Eine volle Forschungs- und Fertigungsfolge für F08 und F11 kostet zusätzlich 112.500 Credits und 54 Cores. Sind F05 und seine Fertigung noch nicht vorhanden, kommen 9.300 Credits und 7 Cores hinzu. Raum- und Laborpreise sind darin nicht enthalten. Die Entscheidung zwischen zusätzlichem Feld und Kommandoersparnis hängt von Begegnungsdauer, Angriffsklassen und tatsächlich genutzten Befehlen ab.

### 7.4 Spitzenkombinationen und Grenzen

Bei Budget 8 und 4/4/0 können Hauptwaffe und Drohnen jeweils höchstens 1,16 ihrer bisherigen Quellenleistung erreichen. Ein isolierter Totaloffensiven-Faktor von 2,00 ergibt je geeigneter Quelle 2,32. Bei W = 4 und einem einzelnen Fokusfeuer mit T = 0,55 ergibt sich ohne weitere Boni 1,16 × 1,55 = 1,798. Beide Befehle dürfen nicht gleichzeitig aktiv sein. Die Werte sind Quellenfaktoren vor gegnerischem Schutz. Die vorhandenen Zielbedingungen und Schadensgrenzen gelten weiter.

Bei V = 4 bleiben nach 20 % vorhandener Reduktion und 75 % Schild vor aktiven Schutzsystemen 0,80 × 0,25 × 0,88 = 17,6 % des Rohschadens. Ein passender Ableiter senkt den Rest vor seinem Limit auf 13,2 %. Die 4-%-Grenze pro Aktivierung verhindert, dass diese Quote für beliebig viele oder sehr große Treffer gilt. Ein passender Strahlverteiler ergibt vor seinem Limit 12,32 % Rest, ein Stoßanker 11,44 %. Diese drei Varianten sind einzeln aktiv und treffen verschiedene Klassen.

Bastions präziser Schild kann mit entsprechender Fähigkeit für das kurze gültige Zeitfenster 90 % absorbieren. Die theoretische Obergrenze mit 60 % vorhandener Reduktion, V = 4 und Ableiter beträgt vor Kapazitätsgrenzen 1 − 0,40 × 0,10 × 0,88 × 0,75 = 97,36 % Vermeidung. Ob 60 % im jeweiligen Profil erreichbar sind, muss mit dessen realen Werten geprüft werden. Der Schutz ist an Ausrüstung, Auslösezeit, Angriffsklasse und Restlimit gebunden.

Bei 300.000 Maximalhülle entsprechen 3 % Technikheilung 9.000 Hülle. Das bestehende 6-%-Gesamtlimit entspricht 18.000. Die neuen Räume erhöhen weder diese Grenzen noch den Heilfaktor. Zeitlich verschobene Bastionsschulden bleiben vollständig zahlbar. Ein höherer Hüllenwert vergrößert absolute Prozentpools, weshalb die Prüfung neben niedrigen auch hohe Hüllenwerte einbeziehen muss.

Logistik beeinflusst weiterhin nur die jeweils dafür vorgesehenen Wirtschafts- und Regenerationspfade. Für die neuen Raumpreise wird kein zusätzlicher Rabatt eingeführt. Bei späterer Umsetzung sind vorhandene Preisregeln zu prüfen, ohne die Wirkung auf Modulpreise auf Räume auszuweiten. Überleben, Kommandant und Bastion behalten ihre bestehenden Auslöser. Neuer Leitstandsschutz zählt weder als Schildabsorption noch als zusätzliche Ausweichaktion.

## 8. Bedienung und Bestandsschutz

Die Reaktoransicht zeigt Budget, Verteilung, effektive Faktoren und die Transfersperre. Der Leitstand zeigt für jedes System Angriffsklasse, Dauer, Sperre und Ladungen sowie die zwei verfügbaren Plätze. Im Kampf reichen kompakte, getrennte Anzeigen für aktive Zeit, Restlimit und Reserve. Die Anzeige darf bestehende Bosswarnungen nicht verdecken. Außerhalb des Kampfes sind Auswahl und Umverteilung kostenlos.

Alte Raum- und Schiffsstufen, Ressourcen, Geräte, Skills und Fortschritt bleiben erhalten. Bei der späteren Einführung fehlen neuen Profilfeldern zunächst die neuen Raumränge und die Reservekonfiguration. Ein fehlender Raumrang gewährt keine neue Wirkung. Bestehende Scan-, Reparatur-, Hangar- und Kommandoränge bleiben unverändert. Der spätere Ladepfad muss unbekannte Felder erhalten und neue Einstellungen vor der Anwendung validieren. Ein ungültiges Energieprofil erhält eine neutrale zulässige Vorgabe ohne Veränderung von Guthaben oder Käufen.

## 9. Offene Abnahme vor Implementierung

- Alle zulässigen Energieverteilungen, Rangwechsel, Transfersperren und Treffer an Zeitgrenzen bei 30, 60 und 144 FPS prüfen.
- F08/F11 mit fehlenden Voraussetzungen, belegtem Geräteplatz, ungültigem Befehl, ausgeschöpftem Feld und Phasenwechsel prüfen. Die Reserve darf nur einmal verbraucht werden.
- Schutz gegen direkte Projektile, Strahlen und Flächen bei passender und unpassender Klasse mit Schild, Hangar, Bastion und Letzter Bastion im echten PvE-Pfad vergleichen.
- Stärkste Kombinationen mit und ohne Nexus, offensive und defensive Flotten sowie kurze und lange Begegnungen mit identischen Seeds messen. Besonders auf effektive Heilung, Schuldzahlung und wiederholte Auslöser achten.
- Preise, benötigte aktive Spielzeit und verfügbare Cores anhand aktueller Wirtschaftsdaten erneut prüfen. Kein Zwang zum Kauf für den Kampagnenabschluss.
- Altprofile und neue Profile über Speichern und Laden prüfen. Vor Freigabe bleiben die vorgeschlagenen Zahlen offen für gezielte Anpassungen.
