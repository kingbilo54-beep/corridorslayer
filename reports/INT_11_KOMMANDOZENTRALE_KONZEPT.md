# INT-11 – Taktische Kommandozentrale

**Stand** · INT-11 ist implementiert. Die zehn Befehle, Raumränge, Kauf- und Speicherpfade sind aktiv. Abschnitt 6 enthält das ursprüngliche Rechenmodell. Die ergänzenden PvE-Messungen und ihre Grenzen stehen in Abschnitt 9.

## 1. Technische Grundlage

Vor der Umsetzung besaß die Kommandozentrale drei kaufbare Intel-Ränge. Die bestehende Schiffsmap ist ab R8 zugänglich. Die früheren Intel-Stufen bleiben abrufbar. Die aktive Befehlsleiste und ihre Punkte werden jetzt im regulären PvE verwendet.

| Bestand | Bedeutung für das Konzept |
| --- | --- |
| [Raumregeln](../fortress_room_system.py), [Kaufpfad](../module_system.py), [Kampagnenanzeige](../main.py) | Bisherige Kommando-Ränge kosten 500/2, 2.100/7 und 6.200/18 Credits/Cores. Der letzte Rang verlangt mindestens R12. |
| [PvE](../pve_system.py), [Kampfwerte](../rpg_config.py) | Manuelle Zielwahl, Feuerpause und Schildimpuls sind vorhanden. Der Basisschild hält 1,15 s, reduziert 75 % und hat 5 s Abklingzeit. Ausweichen und EMP haben eigene Freischalter. Die allgemeinen Schalter sind derzeit aus, Nexus kann Reaktionen freigeben. Freie Schiffsbewegung ist nicht vorausgesetzt. |
| [Gegnerangriffe](../normal_enemy_combat.py), [PvE-Angriffsfolgen](../pve_system.py) | Nahkampf, gerichtete Projektile, Fächer, Flächen und Strahlen haben verschiedene Auslöse- und Trefferpfade. Carrier und Shard besitzen Projektilangriffe. Für Scheinziel kommen nur einzeln umleitbare, noch nicht festgelegte Projektile infrage. |
| [Interior-Hangar](../interior_hangar.py), [INT-10](INT_10_HANGAR_KONZEPT.md) | Sechs reguläre Plätze. Jäger, Bomber und Belagerung verursachen direkten Schaden. Schutz nutzt eine begrenzte Barriere, Stör verschiebt geeignete noch nicht gestartete Angriffe, Technik verbraucht eigene Ladungen. |
| [Nexus-Katalog](../skilltree_v2/catalog.json), [Stat-Auflösung](../skilltree_v2/arsenal.py) | Die sechs Bäume liefern getrennte Boni und Ereignisse. Die vorhandene Situationssumme direkter V2-Treffer ist auf 0,45 begrenzt. Krit, Projektilzahl, Flächen und Folgepakete haben eigene Regeln. |
| [Champions](../champions/registry.json), [Aktivierung](../pve_system.py) | Ingenieur heilt, Lyra erhöht zeitweise die Krit-Chance, Nova verursacht einen separaten Treffer. Keine Kommando-Funktion setzt einen bestimmten Champion voraus. |

Befehle schaffen zeitlich begrenzte Entscheidungen. Die Ausrüstung bleibt auch ohne investierte Nexus-SP sinnvoll. Bestehende Fähigkeiten behalten ihre Verfügbarkeit und ihre Kosten.

## 2. Ränge und Preise

Die akzeptierte Preisstruktur bleibt bestehen. Käufe erfolgen in Reihenfolge und zusätzlich zur Rumpfgrenze. R8 stellt den ersten Zugang kostenlos bereit.

| Raumrang | Neue Befehle | Ausgerüstete Plätze | Kauf Credits / Cores | Kumuliert |
| --- | --- | ---: | ---: | ---: |
| I / R8 | Scheinziel, Fokusfeuer | 2 | 0 / 0 | 0 / 0 |
| II / R9 | Systemanalyse, Sperrfeuer | 2 | 12.000 / 4 | 12.000 / 4 |
| III / R10 | Breschenprotokoll, Notfallprotokoll | 3 | 38.000 / 10 | 50.000 / 14 |
| IV / R11 | Gegenoffensive, Staffelkoordination | 3 | 100.000 / 22 | 150.000 / 36 |
| V / R12 | Totaloffensive, Letzte Bastion | 3 | 250.000 / 44 | 400.000 / 80 |

Die Belegung ist außerhalb des Gefechts kostenlos änderbar. Jeder Befehl belegt höchstens einen Platz. Ziel und gegebenenfalls Auftragsart werden beim Einsatz gewählt. Gesperrte oder situativ unbrauchbare Befehle werden mit Grund angezeigt. Die vorhandenen Kampagneninformationen bleiben verfügbar.

## 3. Kommandopunkte und gemeinsame Regeln

- Start mit 50 von maximal 100 Kommandopunkten. Regeneration mit 3 Punkten je aktiver Simulationssekunde. Menüs, Pause, Idle-Gefechte und reine Transformationszeiten ohne angreifbares Ziel erzeugen keine Punkte. In einer laufenden Kampagne bleiben Punkte und Sperren über Phasenwechsel erhalten.
- Kosten fallen beim gültigen Einsatz einmal an. Ungültige Ziele, zu wenig Punkte und gesperrte Befehle kosten nichts. Ein nachträglicher Fehlschlag oder Ablauf wird nicht erstattet. Die eigene Abklingzeit beginnt beim Einsatz. Zusätzlich gilt eine gemeinsame Sperre von 2 s.
- Höchstens ein offensiver oder zielsteuernder Auftrag ist gleichzeitig aktiv oder vorbereitet. Dazu zählen Fokusfeuer, Systemanalyse, Sperrfeuer, Breschenprotokoll, Gegenoffensive, Staffelkoordination und Totaloffensive. Scheinziel, Notfallprotokoll und Letzte Bastion können daneben eingesetzt werden.
- Ein Auftrag kann sich selbst nicht überlagern. Zielgebundene Aufträge enden bei ungültigem Ziel oder Formwechsel. Bereits laufende Abklingzeiten bleiben erhalten. Die Schuld der Letzten Bastion bleibt bestehen.
- Bei direkten Treffern ist S die bestehende Situationssumme, bei V2 höchstens 0,45. T ist der Bonus genau eines aktiven Kommandobefehls. Für die ausdrücklich betroffenen Treffer gilt D = Basis × Kritfaktor × (1 + S + T) × Zielschutzfaktor. Die bisherigen übrigen Faktoren bleiben an ihrer bisherigen Stelle. Es gibt keine zweite Kritprobe. Bei Legacy ohne getrennte Situationssumme wird der bereits berechnete direkte Grundtreffer als Basis verwendet.
- T gilt nur für die genannten direkten Erstkontakte. Zusatzläufe zählen als eigene direkte Treffer mit ihrem normalen reduzierten Basiswert. Durchschlag, Sprengspitze, Bomber-Splash, D10, K8–K10, B5/B10, U3/U8, Logistikpakete und Champion-Fähigkeiten erhalten keinen zusätzlichen Kommandobonus. Kein Befehl erzeugt eigene Projektile oder zusätzliche Treffer.
- Vorhandene Trefferzonen, Reichweite, Immunität, Abschussintervalle und normale Zielgültigkeit bleiben maßgeblich. Alle Zeitgrenzen laufen auf Simulationszeit. Bei Gefechtsende verfallen Punkte und temporäre Aufträge. Offene Bastionsschuld wird vorher verrechnet.

## 4. Die zehn Befehle

| Rang | Befehl | Punkte | Eigene Sperre | Wirkung |
| --- | --- | ---: | --- | --- |
| R8 | Scheinziel | 30 | 22 s | 5 s, bis zu 3 einzeln umlenkbare gegnerische Projektile eines gewählten Gegners |
| R8 | Fokusfeuer | 40 | 20 s | 7 s, T = 0,55 gegen ein gewähltes Körper- oder Modulziel für Kanone und offensive Drohnen |
| R9 | Systemanalyse | 30 | 24 s | 8 s, Kanonenziel zwischen zwei gewählten Zielen anhand ihrer aktuellen Schutzfaktoren steuern |
| R9 | Sperrfeuer | 35 | 20 s | 7 s, Zone mit Radius 100, Zielverteilung der Kanone und T = 0,40 bei mindestens zwei Zielen |
| R10 | Breschenprotokoll | 40 | 24 s | 6 s, ausgewählte geschlossene Boss-Körperpanzerung für direkte Kanonen- und Drohnentreffer teilweise umgehen |
| R10 | Notfallprotokoll | 20 | Einmal je Gefecht | Eine laufende, geeignete Befehls-Sperre um bis zu 12 s verkürzen |
| R11 | Gegenoffensive | 40 | 26 s | 5 s vorbereitet, nach bestätigter Abwehr 6 s T = 0,85 gegen den Verursacher |
| R11 | Staffelkoordination | 40 | 24 s | 8 s, Wahl zwischen Angriff, Schutz oder Stör als Drohnenauftrag |
| R12 | Totaloffensive | 65 | 45 s | 8 s, T = 1,00 für direkte Kanonen- und offensive Drohnentreffer gegen alle gültigen Ziele |
| R12 | Letzte Bastion | 45 | 42 s | 6 s, bis 18 % der Maximalhülle an Schaden verschieben und danach vollständig bezahlen |

### 4.1 Scheinziel

Ein sichtbares Scheinziel lenkt bis zu drei noch nicht festgelegte, einzeln zielbare Projektile des gewählten Gegners auf einen versetzten Punkt im sichtbaren Kampffeld. Die Freigabe gilt 5 s. Das Ziel muss vor der Zielpunktfestlegung gewählt werden. Der Punkt liegt außerhalb der aktuellen Schiffskontur. Ist keine gültige Bahn möglich, wird der Befehl nicht ausgelöst.

Die Angriffe finden zum vorgesehenen Zeitpunkt statt. Flugbewegung und Kollision bleiben erhalten. Bereits fliegende Projektile, festgelegte Bahnen, Flächen, Strahlen und nicht einzeln zielbare Muster sind ausgeschlossen. Ein tatsächlicher Kontakt verursacht normalen Schaden. Der Auftrag endet nach drei Umlenkungen, Zielverlust oder Ablauf. Er unterbricht keinen Angriff und fängt nichts ab.

### 4.2 Fokusfeuer

Der Spieler wählt ein angreifbares Körper- oder Modulziel. Für 7 s erhalten direkte Kanonen- und offensive Drohnentreffer genau dieses Ziels T = 0,55. Ein ausgewähltes Modul und der Körper seines Besitzers sind verschiedene Ziele. Stirbt das Ziel oder wechselt die Form, endet der Auftrag. Die übrigen Waffen- und Drohnentimer laufen weiter.

Das Fenster eignet sich für einen wichtigen Gegner oder eine kurze Modulöffnung. Zielwechsel und Feuerpause bleiben möglich. Wer mitten im Fenster das Ziel wechselt, verliert den Bonus für dieses Ziel. Bestehende Krit- und Fokusregeln wirken weiterhin.

### 4.3 Systemanalyse

Der Spieler benennt ein Hauptziel A und ein Ausweichziel B. Beide müssen unterschiedliche, regulär anwählbare Ziele sein. Das System vergleicht beim Abschuss den aktuellen direkten Schutzfaktor m der Ziele. Ist A unverwundbar oder mA < 0,60 × mB bei mB > 0, geht das nächste primäre Kanonenprojektil an B. Sonst bleibt A bevorzugt. Ist nur eines gültig, wird dieses verwendet. Sind beide ungültig, endet der Auftrag.

Die Anzeige zeigt die bekannten Schutzfaktoren und den gewählten Weg. Die Entscheidung verwendet den aktuellen Zustand, keine Vorhersage zukünftiger Zustände. Ein fliegendes Projektil wird nicht umgelenkt. Die Analyse verändert weder Schaden noch Panzerung oder Feuerrate. Zusatzläufe, Drohnen und Champions behalten ihre eigene Zielwahl. Eine manuelle neue Zielwahl beendet den Auftrag.

### 4.4 Sperrfeuer

Der Spieler setzt eine ortsfeste Zone mit Radius 100 um einen Punkt im Kampffeld. Für 7 s verteilt die Kanone ihre ohnehin fälligen direkten Schüsse der Reihe nach auf bis zu drei gültige Ziele innerhalb der Zone. Die normale Reichweite und Projektilkollision bleiben erhalten. Liegen beim Treffer mindestens zwei lebende, angreifbare Ziele in der Zone und befindet sich das getroffene Ziel darin, erhält der direkte Treffer T = 0,40.

Sind weniger Ziele verfügbar, fällt die Kanone auf die normale Zielwahl zurück und der Bonus ruht. Es entstehen keine zusätzlichen Schüsse, kein Flächenschaden und keine automatischen Mehrfachtreffer. Eine manuelle neue Zielwahl beendet die Verteilung.

### 4.5 Breschenprotokoll

Der Spieler wählt einen Boss mit ausdrücklich geschlossener Körperpanzerung. Für 6 s sinkt deren Reduktionswert a bei direkten Kanonen- und offensiven Drohnentreffern auf den gewählten Körper auf a' = a − min{0,40a | 0,25 | 0,60 × (1−a)}. Der letzte Term begrenzt den relativen Gewinn aus dieser Schicht auf 60 %.

Andere Schutzschichten, Schilde, Immunität und besondere Bosseffekte bleiben unverändert. Die Regel gilt nur für die vorhandene explizite Panzerungsschicht. Ist sie offen, ruht der Vorteil. Module erhalten keinen zusätzlichen Bonus. Der Auftrag öffnet die Panzerung nicht dauerhaft.

### 4.6 Notfallprotokoll

Einmal je Gefecht kann der Spieler die verbleibende Sperre eines anderen ausgerüsteten Befehls verkürzen. Der Befehl darf gerade nicht aktiv oder vorbereitet sein und muss noch mindestens 8 s Sperre haben. Neue Restzeit = max(4 s, bisherige Restzeit − 12 s). R12-Befehle und das Notfallprotokoll selbst sind ausgeschlossen.

Es gibt keine Punkte zurück. Der erneut verfügbare Befehl kostet bei seinem nächsten Einsatz den normalen Betrag. Ein bereits laufender Effekt wird nicht verlängert. Damit kann der Spieler eine wichtige Gelegenheit vorziehen und muss seine Punkte dafür einplanen.

### 4.7 Gegenoffensive

Der Spieler wählt einen Gegner. Die Gegenoffensive ist für höchstens 5 s vorbereitet. Der erste bestätigte Schildblock oder ein tatsächliches verfügbares Ausweichmanöver gegen genau diesen Gegner öffnet 6 s lang T = 0,85 für direkte Kanonen- und offensive Drohnentreffer gegen ihn. Die Sperre von 26 s beginnt beim Vorbereiten. Ohne bestätigte Abwehr verfällt die Vorbereitung.

Der Befehl aktiviert keinen Schild und kein Ausweichen. Ein durch Scheinziel verfehlter Schuss, eine reine Barriere und später fällige Bastionsschuld zählen nicht. Bestehende K10- und B6-Ereignisse werden nur nach ihren eigenen Regeln behandelt. Der Befehl verursacht selbst keinen Gegentreffer.

### 4.8 Staffelkoordination

Beim Einsatz wählt der Spieler genau einen der folgenden Aufträge. Alle gelten 8 s und teilen Kosten und Sperre. Nur tatsächlich vorhandene Rollen können ausgewählt werden.

| Auftrag | Wirkung |
| --- | --- |
| Angriff | Direkte Treffer vorhandener offensiver Drohnen erhalten T = 0,90 gegen alle gültigen Ziele. Kanone, Bomber-Splash, Belagerungsfaktor und D10 behalten ihre Regeln. |
| Schutz | Eine vorhandene Schutzdrohne beginnt eine neue Barriere erst bei einem nach anderen Schutzschichten verbleibenden einzelnen Treffer von mindestens 4 % der maximalen Hülle. Eine bereits aktive Barriere bleibt bestehen. Der übliche Pool von 6 %, die Dauer von 2 s und die Sperre von 8 s bleiben gleich. |
| Störung | Eine vorhandene Stördrohne bevorzugt den gewählten Gegner, sobald der reguläre Störschuss fällig und das Ziel nach den bisherigen Regeln zulässig ist. Sonst gilt die normale Zielwahl. Schusstakt, Flugzeit, Verzögerung und Zielsperre bleiben unverändert. |

Der Angriff schafft keine zusätzlichen Schüsse. Schutz kann kleine Treffer bewusst durchlassen und lohnt sich bei erwarteten schweren Treffern. Störung wählt den Zeitpunkt oder die Angriffsfähigkeit des Gegners nicht um. Die Technikdrohne behält ihre manuellen Systemimpulse und Ladungen. Bei fehlender passender Rolle gibt es keinen Ersatzbonus.

### 4.9 Totaloffensive

Für 8 s erhalten direkte Kanonen- und offensive Drohnentreffer T = 1,00 gegen alle gültigen Ziele. Der Spieler kann zwischen Zielen wechseln. Der Befehl nutzt vorhandene Schüsse und löst keine Champion-Fähigkeit aus. Er kostet 65 Punkte und ist bei leerem Startverlauf frühestens nach 5 s aktivierbar.

Die starke kurze Phase eignet sich für eine Öffnung oder eine dichte Welle. Die 45-s-Sperre, die hohen Startkosten und der Ausschluss anderer offensiver Aufträge begrenzen den Einsatz. Fokusfeuer bietet über längere Zeit einen häufigeren gezielten Nutzen.

### 4.10 Letzte Bastion

Der Befehl ist bei höchstens 45 % aktueller Hülle verfügbar. Für 6 s wird von jedem feindlichen, nach den vorhandenen Schutzschichten verbleibenden Hüllenverlust L der Anteil 0,60 × L verschoben, bis insgesamt 18 % der maximalen Hülle H gebunden sind. Der Rest wirkt sofort. Bei kontinuierlichem Schaden wird zeitanteilig gerechnet. Die Berechnung erfolgt vor der Begrenzung auf aktuelle HP.

Nach Ende der 6 s wird die gesamte Schuld in zwölf gleichen Teilbeträgen im Abstand von 0,5 s bezahlt. Sie kann weder durch Schild, Barriere, Ausweichen noch durch Schadensreduktion oder weitere Befehle gelöscht werden. Normale Niederlagenprüfung und eine bereits vorhandene einmalige Rettung bleiben möglich. Die Schuld löst keine Reflexion, Schildenergie, Heilung oder neuen Treffer aus. Ein geplanter Sieg, Abbruch oder Speicherwechsel rechnet die Restschuld vor dem Übergang ab. Es gibt keine neue Unverwundbarkeit und keine kostenlose Heilung.

## 5. Wechselwirkungen

| System | Vorgesehene Wechselwirkung |
| --- | --- |
| Arsenal | A1/A2 und A10 verändern die bestehenden Grundwerte und Schusstermine. A4 liefert seine normalen Zusatzläufe. A5/A7 und weitere Folgepakete erhalten keinen zweiten Kommandobonus. A8/A9 bleiben in S. Die höhere Schusszahl erhöht den Nutzen eines echten Zeitfensters. |
| Drohnenkommando | D1/D4 verändern reguläre Plätze und Grundwerte, D2 die Frequenz. D3/D5/D6 behalten Zielübernahme, Formation und Fokus. D7 bleibt Abfangschutz. D8 bündelt nur fällige Schüsse, D10 bleibt ein separates Paket. Staffelkoordination Angriff erhöht nur direkte Drohnentreffer. |
| Bastion | B2/B4/B9 bestimmen echte Schildabsorption. B5/B6/B10 reagieren nur auf ihre bisherigen Ereignisse. Letzte Bastion folgt den vorhandenen Schutzschichten und erzeugt keine Schildenergie. B7 bleibt ein eigener einmaliger Pool. |
| Überleben | U1–U10 behalten Heilung, Kaskaden, Entzug und Rettung. Echte Heilung kann während der Schuldzahlung hilfreich sein. Schuld selbst ist keine Heilquelle und setzt U9 nicht zurück. |
| Kommandant | K1/K4 liefern Markierung und Scan, K3/K6 die vorhandenen Reaktionen. K7–K10 behalten ihre Auslöser. Ein echter Schildblock oder ein echtes Ausweichen kann Gegenoffensive öffnen. Scheinziel ist kein K3- oder K10-Erfolg. K2/K5 ändern keine Kommandopunkte. |
| Logistik | L2/L5/L8/L9/L10 behalten ihre Ladungen und Effekte. L10 kann den vorhandenen Feuertakt ändern, aber keine Kommandosperre. L1/L3/L4/L6/L7 verändern die Punkte nicht. |
| Hangar und Champions | Bomber-Splash und Belagerungsmodulbonus bleiben getrennt. Schutz/Stör lassen sich über Staffelkoordination gezielt einsetzen, Technik behält ihre Ladungen. Lyra kann direkte Treffer kritischer machen, Ingenieur kann echte HP heilen, Nova bleibt ein separates Paket. Kein Befehl verlangt Nova oder einen anderen Champion. |

## 6. Rechenprüfung

### 6.1 Ressourcen und Einsatzfenster

Ohne Ausgaben gilt P(t) = min(100, 50 + 3t). Bei einem Einsatz werden zuerst die seit dem letzten Ereignis verdienten Punkte gutgeschrieben und dann die Kosten abgezogen. Die eigene Sperre begrenzt die Verfügbarkeit, der Vorrat begrenzt aufeinanderfolgende Einsätze.

| Befehl | Maximaler zeitlicher Takt | Punkte je Sekunde bei Dauereinsatz |
| --- | --- | ---: |
| Scheinziel | 5 s Wirkung, 22 s Sperre | 1,36 |
| Fokusfeuer | 7 / 20 s | 2,00 |
| Systemanalyse | 8 / 24 s | 1,25 |
| Sperrfeuer | 7 / 20 s | 1,75 |
| Breschenprotokoll | 6 / 24 s | 1,67 |
| Notfallprotokoll | Einmal je Gefecht | 20 Punkte einmalig |
| Gegenoffensive | 5 s Vorbereitung, danach bis 6 s Wirkung, 26 s Sperre | 1,54 |
| Staffelkoordination | 8 / 24 s | 1,67 |
| Totaloffensive | 8 / 45 s | 1,44 |
| Letzte Bastion | 6 s Sammlung, 6 s Zahlung, 42 s Sperre | 1,07 |

Fokusfeuer und Scheinziel benötigen bei vollständigem Takt zusammen 40/20 + 30/22 = 3,36 Punkte/s. Die Regeneration reicht dafür dauerhaft nicht. Ein mögliches 60-s-Beispiel mit gültigen Zielen nutzt Fokusfeuer bei 0 / 20 / 43,33 s und Scheinziel bei 6,67 / 30 / 53,33 s. Es verbraucht 210 Punkte von 230 verfügbaren Punkten. Am Ende bleiben 20. Die gemeinsame Sperre ist eingehalten.

Totaloffensive ist mit 50 Startpunkten frühestens bei 5 s finanzierbar. Wird bei niedrigem Hüllstand sofort Letzte Bastion für 45 Punkte eingesetzt, reicht der Rest frühestens bei 20 s für Totaloffensive. Das sind zwei belegte Plätze und eine echte Ressourcenentscheidung. Eine Freischaltung von R12 erhöht weder den Vorrat noch die Regeneration.

Notfallbeispiel. Fokusfeuer bei 0 s kostet 40 Punkte. Bei 7 s sind 31 Punkte vorhanden. Notfall kostet 20 und reduziert die 13 s Restzeit auf 4 s. Fokus ist bei 11 s bereit, aber erst bei 16,67 s sind wieder 40 Punkte vorhanden. Gegenüber dem regulären Zeitpunkt 20 s gewinnt der Spieler in diesem Fall 3,33 s. Der Befehl kostet einen Platz und ist danach verbraucht.

### 6.2 Treffer und Angriffstakte

Bei 1.000 direktem Basisschaden und S = 0 liefert Fokusfeuer 1.550, Sperrfeuer 1.400 und Totaloffensive 2.000 vor Zielschutz. Bei S = 0,45 lauten die Werte 2.000, 1.850 und 2.450 gegenüber 1.450 ohne Befehl. Die relativen Gewinne betragen dann 37,9 %, 27,6 % und 69,0 %. Sperrfeuer setzt zwei Ziele voraus.

Bei gleicher Zielverfügbarkeit ergibt sich für Fokusfeuer ein langfristiger Zusatz von 0,55 × 7/20 = 0,1925 des unmodifizierten direkten DPS. Für Staffelkoordination Angriff sind es 0,90 × 8/24 = 0,30 des direkten Drohnen-DPS. Totaloffensive liefert 1,00 × 8/45 = 0,178 des direkten Gesamt-DPS. Diese Werte gelten bei vollständiger Trefferauslastung, S = 0 und ohne Punktemangel. Bei höherem S sinkt der relative Gewinn. Fokusfeuer kann sein Ziel verlieren, Totaloffensive wirkt auf wechselnde Ziele, Staffelkoordination lässt die Kanone unverändert.

Breschenbeispiel. Bei a = 0,60 ist a' = 0,36. Der Faktor der Panzerung steigt von 0,40 auf 0,64. Das ergibt 60 % mehr Schaden während des geschlossenen Zustands. Bei a = 0,20 steigt der Faktor von 0,80 auf 0,88 und damit um 10 %. Bei offener Panzerung ist der Gewinn null. Der normale Bossschutz bleibt wirksam.

Gegenoffensive öffnet nach echter Abwehr ein Fenster von 6 s mit T = 0,85. Bei zwei direkten Treffern pro Sekunde und 100 Basisschaden sind das bei zwölf Treffern 1.020 zusätzlicher Rohschaden. Ohne bestätigte Abwehr innerhalb der 5 s beträgt der Gewinn null. Mit S = 0,30 beträgt der relative Treffergewinn 0,85/1,30 = 65,4 %.

### 6.3 Kurze und lange Gefechte im Rechenmodell

Das deterministische Modell verwendet identische Schuss- und Zielbedingungen je Vergleich. Es bildet keine Pygame-Kollisionen und keine vollständige Kampagnen-KI ab.

- Kanone 100 Schaden je Treffer, ein Treffer alle 0,5 s. Drohnenbasis 30, Intervall je Platz (1,15 + 0,18 × (Index mod 3)) × Rollenfaktor. Jäger 1/1, Bomber 0,60/1,45, Belagerung 2,20/2,20 für Schaden/Intervall. Schutz, Stör und Technik verursachen hier keinen direkten Schaden.
- Gruppen bestehen aus drei Zielen mit je 1.100 HP. Alle stehen in der Sperrfeuer-Zone und innerhalb der Bomberreichweite. Bomber-Splash trifft bis zu zwei andere Ziele für 0,55 × Drohnenbasis. Kanone bevorzugt das erste lebende Ziel, Drohnen verteilen sich im Fächer auf lebende Ziele. Im Sperrfeuer wechselt die Kanone reihum.
- Der Modellboss hat 12.000 HP, einen weiteren Schutzfaktor 0,8 und während der ersten 4 s jedes 8-s-Zyklus eine geschlossene Panzerung mit a = 0,60. Sonst ist a = 0. Bei Breschenprotokoll wird nur diese Schicht verändert.
- Alle Schüsse treffen sofort zum geplanten Zeitpunkt. Der erste Kanonentreffer liegt bei 0,5 s, Drohnen treffen erstmals nach ihrem Intervall. Krits, Flugzeit, Ausweichbewegungen, überzählige Treffer und weitere Skillpakete werden nicht simuliert. Übertreffer verfallen. Die Gegenoffensive bekommt bei jedem Einsatz nach 2 s einen bestätigten Schildblock gegen das gewählte Ziel. Alle anderen gültigen Fenster werden nach Ablauf der Sperre so früh wie möglich erneut genutzt, sofern Punkte reichen.
- Befehle werden einzeln verglichen. Die Punkteregeneration, Startpunkte und eigenen Sperren gelten. Die Eingaben sind rechtzeitig. Die Zeiten sind Sekunden bis zur vollständigen Zielvernichtung.

| Modell und Flotte | Ohne | Fokus | Sperr | Bresche | Gegen | Staffel Angriff | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gruppe, 6 Jäger | 10,50 | 9,06 | 9,00 | – | 9,31 | 7,98 | 7,55 |
| Gruppe, 3 Jäger / Bomber / Belagerung / Technik | 11,50 | 10,00 | 9,50 | – | 10,00 | 9,00 | 8,34 |
| Gruppe, 4 Jäger / Schutz / Technik | 11,50 | 10,50 | 10,35 | – | 10,50 | 10,00 | 8,50 |
| Gruppe, ohne offensive Drohnen | 16,50 | 15,00 | 14,50 | – | 15,00 | – | 11,00 |
| Boss, 6 Jäger | 64,50 | 54,05 | – | 61,18 | 53,50 | 55,87 | 53,50 |
| Boss, 3 Jäger / Bomber / Belagerung / Technik | 71,82 | 61,00 | – | 69,00 | 57,50 | 65,00 | 56,50 |

Bei einer sehr kurzen Gruppe mit zwei Zielen zu je 500 HP und sechs Jägern ergeben sich 3,45 s ohne Befehl, 3,00 s mit Fokus oder Sperrfeuer und 3,00 s mit Staffel-Angriff. Total ist vor 5 s nicht verfügbar. Damit ist der teure Endrang in kurzen Gefechten kein automatischer Ersatz für frühe Befehle.

Die Modellgruppe ohne offensive Drohnen verwendet nur die Kanone. Der Gedankenversuch ist keine vorgeschriebene Flotte. Gegenoffensive setzt in allen gezeigten Fällen den angenommenen echten Block voraus. Bei Bossen ohne passende geschlossene Panzerung entfällt der Breschengewinn. Sperrfeuer ist gegen ein einzelnes Ziel ohne Zusatzwirkung.

### 6.4 Nexus und unterschiedliche Feuertakte

Für eine Sensitivitätsprüfung wurde ein mit dem vorhandenen Skillservice zulässiger 37-SP-Ausschnitt geprüft. Er enthält A1/2/3/4/5/6/9, D1/2/3/5/6/9 und K1. Die Ränge lauten A1=3, A2=2, A3=2, A4=1, A5=1, A6=2, A9=1, D1=1, D2=2, D3=2, D5=2, D6=2, D9=1, K1=3. Das Modell hält Basiswerte und Frequenzen für die isolierte Prüfung konstant und berücksichtigt nur die genannten situativen Beiträge.

Bei einem Boss gilt für die Kanone A9 = 0,08 und bei aktiver K1-Marke zusätzlich 0,09. Für Drohnen gelten im Keil D5 = 0,08, nach aufgebautem Fokus D9 = 0,10 und während der Marke K1 = 0,09. Die Marke hält 4 s je 12 s, der Modellfokus ist nach 1 s aufgebaut. Zusätzliche Krits, A4-Schüsse und K-Pakete sind in den folgenden normierten Zahlen nicht enthalten.

| Bossmodell | Ohne Kommando | Fokus | Bresche | Gegen | Staffel Angriff | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 Jäger, ohne Situationsboni | 64,50 | 54,05 | 61,18 | 53,50 | 55,87 | 53,50 |
| 6 Jäger, mit A9/D5/D9/K1 | 56,00 | 46,81 | 52,90 | 46,50 | 51,75 | 49,50 |
| 3 Jäger / Bomber / Belagerung / Technik, ohne Situationsboni | 71,82 | 61,00 | 69,00 | 57,50 | 65,00 | 56,50 |
| Gleiche Mischflotte, mit A9/D5/D9/K1 | 63,00 | 54,00 | 60,03 | 53,50 | 57,00 | 53,50 |

Die Addition von T zur begrenzten vorhandenen Summe verhindert die Multiplikation mehrerer Kommandoboni. K1, D5 und D9 behalten ihre normale Begrenzung. Ein vollständiger Build kann wegen anderer Grundwerte, Krits und Zusatzpakete anders abschneiden. Bei wenig Drohnenschaden verliert Staffel-Angriff gegenüber Fokus. Der Schutz- oder Störauftrag kann dennoch wertvoller sein.

| Haupttreffer je Sekunde im Bossmodell, 6 Jäger, S = 0 | Ohne | Fokus | Bresche | Gegen | Staffel Angriff | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 93,00 | 78,00 | 87,00 | 77,00 | 78,00 | 77,01 |
| 2 | 64,50 | 54,05 | 61,18 | 53,50 | 55,87 | 53,50 |
| 4 | 40,25 | 33,25 | 38,25 | 31,00 | 37,50 | 32,25 |

Hier steigt mit der Feuerrate auch der Grund-DPS. Die Tabelle untersucht die absolute Wirkung bei gleichem Schaden je Treffer. In einem Vergleich mit konstantem Grund-DPS bliebe der erwartete relative T-Gewinn gleich. Nur Trefferzahl, Übertreffer und zeitliche Fenster verändern sich.

### 6.5 Nutzen von Zielwahl und Abwehr

**Scheinziel.** Bei 100.000 maximalen HP und 8.000 sonst verlorenem Schaden je geeignetem Projektil ergeben ein, zwei oder drei tatsächlich vermiedene Treffer 8.000 / 16.000 / 24.000 vermiedene HP. Beispielhafte Freigaben bei 2 s, bei 1/3 s oder bei 1/2/4 s passen in das 5-s-Fenster. Sind die Projektile ohnehin abgewehrt, verfehlen sie ohnehin oder treffen sie trotz Umlenkung, sinkt der Zusatznutzen. Bei einem bereits aktiven 75-%-Schild spart ein umgeleiteter Treffer höchstens 2.000 HP.

**Systemanalyse.** A hat in den ersten 3 s einen Schutzfaktor 0,40, B während der gesamten 6 s einen Faktor 0,90. Danach ist A offen. Die zwölf Kanonentreffer erfolgen alle 0,5 s. Bei zwölf Treffern zu je 100 Basis ergibt ausschließlicher Beschuss von A 6 × 40 + 6 × 100 = 840. Die Analyse verteilt die ersten sechs auf B und die nächsten sechs auf A. Das ergibt 6 × 90 + 6 × 100 = 1.140, also 300 mehr auf beide Ziele zusammen. A erhält dabei nur 600 statt 840. Wer A sofort ausschalten muss, sollte die Analyse nicht verwenden.

**Staffel Schutz.** Bei H = 100.000 trifft zunächst ein Angriff für 1.000 HP, nach 2,5 s ein Angriff für 8.000 HP. Eine normale Barriere startet beim kleinen Treffer, absorbiert 1.000 und läuft vor dem schweren Treffer ab. Verlust insgesamt 8.000. Mit Schutzauftrag bleibt der kleine Treffer bestehen, der schwere löst 6.000 Barriere aus. Verlust 1.000 + 2.000 = 3.000. Gewinn 5.000 HP. Bei anderer Trefferfolge oder bereits laufender Barriere kann der Auftrag keinen Nutzen bringen. Die spätere Barriere verschiebt auch den nächsten Bereitschaftszeitpunkt.

**Staffel Störung.** Erreicht der reguläre Störschuss einen Boss vor Angriffsbeginn, kann der vorhandene Timer um 1,2 s verschoben werden. Wird ein sonst bei 2,0 s eintreffender Angriff dadurch erst bei 3,2 s wirksam und ist der Schild ab 2,5 s bereit, kann der Spieler ihn einsetzen. Bei 8.000 HP Ausgangsverlust bleiben mit 75 % Reduktion 2.000. Der mögliche Nutzen beträgt 6.000 HP. Ohne passende Abwehr oder bei unzulässigem Ziel ist die Verschiebung allein keine Schadensvermeidung. Bestehende Störsperren gelten weiter.

**Letzte Bastion.** H = 100.000, aktuelle Hülle 40.000. Ein Treffer nach Schutz würde 30.000 kosten. Davon werden min(18.000, 18.000) verschoben. Sofort bleiben 28.000 HP, nach vollständiger Zahlung 10.000. Ein weiterer Treffer für 15.000 bei t = 3 s lässt 13.000 HP bis zur Zahlung. Eine tatsächlich verfügbare Heilung von 12.000 bei t = 4 s kann danach 7.000 Rest-HP ermöglichen. Ohne Bastion wäre der zweite Treffer vor der Heilung tödlich. Ohne Heilung oder andere reale Abwehr bleibt die gesamte Last tödlich. Der Befehl kauft Zeit und verhindert keinen Schaden.

## 7. Schutz vor dominanten Kombinationen

- Situationsboni und T werden addiert. Es kann nur ein offensiver Auftrag aktiv sein. Die Wirkzeit beginnt am tatsächlichen Einsatz oder, bei Gegenoffensive, am bestätigten Ereignis. K-, B-, U- und L-Pakete lösen keine neuen Kommandos aus.
- Zielwahl und Schutzfaktoren werden beim vorgesehenen Ereignis geprüft. Ein Wechsel der Phase setzt keine Sperren zurück. Immunität bleibt wirksam. Kein Auftrag greift bereits abgefeuerte Projektile nachträglich ab.
- Die Staffel-Modi sind gegenseitig exklusiv. Schutz darf keine vorhandene Barriere entfernen oder deren Sperre zurücksetzen. Stör erhält weder einen zusätzlichen Schuss noch eine zweite Verzögerung desselben Angriffs.
- Letzte Bastion speichert höchstens 18 % H, erzeugt keine Heilung und zahlt auch bei Missionsende. Der Spieler kann sie nicht mit Notfallprotokoll zurücksetzen. U9 und bestehende Rettungseffekte bleiben jeweils einmalig.
- Eine lange Abklingzeit und hohe Kosten sind keine alleinigen Belege für Balance. Besonders Gegenoffensive bei leicht ausweichbaren Angriffen, Totaloffensive gegen Gruppen und Schutz bei vielen kleinen Treffern brauchen einen späteren echten Kampftest.

## 8. Bestandsschutz und Darstellung

Für eine spätere Migration bleiben bestehende Kommando-Ränge 1/2/3 als I/II/III erhalten. Auch bereits gekaufte Ränge unterhalb der neuen Rumpfgrenze bleiben zugänglich. Weitere Käufe folgen der Reihenfolge und Rumpfgrenze des nächsten Rangs. Ein Profil ohne gekauften Kommando-Rang erhält ab R8 den kostenlosen Zugang I. Unter R8 bleibt es ohne neuen Zugang.

Rang I/II/III erhält die bisherigen Intel-Stufen 1/2/3. Frühere Informationen bleiben abrufbar. Es gibt keine rückwirkende Abbuchung oder Erstattung. Beim Laden werden vorhandene Ränge als I–III übernommen. Ohne gespeicherte Belegung gilt das Startpaar Scheinziel/Fokusfeuer; gespeicherte Belegungen werden auf gültige freigeschaltete Plätze begrenzt. Es erfolgt keine Abbuchung. Die neue Belegung wird bei regulärem Speichern mit dem Profil gesichert. Andere Räume, Hangarbelegung, Nexus, Ressourcen und Fortschritt bleiben erhalten.

Für die Raumdarstellung werden zunächst die vorhandenen Grafiken verwendet. Für eine spätere grafische Ausarbeitung sind fünf visuelle Raumstufen vorgesehen. I zeigt eine kompakte Brücke mit Kommandotisch, II zusätzliche Ziel- und Zonenanzeigen, III Panzerungsdaten und den dritten Platz, IV Staffel- und Gegenoffensivansichten, V eine vollständige Brücke für Offensiv- und Bastionsplanung. Spätere Außenanker können Brückenfenster, Sensorleitungen und Antennen tragen. Die Außenwirkung folgt dem erworbenen Rang. Es werden keine Grafiken produziert oder überschrieben.

## 9. Implementierung und Prüfung

Die Regeln und Grenzwerte liegen in [interior_command.py](../interior_command.py). [module_system.py](../module_system.py) und [fortress_room_system.py](../fortress_room_system.py) verwalten Rang, Kosten und Belegung. [main.py](../main.py) enthält Raumkonfiguration, Befehlswahl und Kampf-HUD. [pve_system.py](../pve_system.py) verbindet die Befehle mit Zielwahl, Treffern, Abwehr und Gefechtsende. Die vorhandenen Hangar- und Nexus-Ereignisse bleiben eigenständig.

Der Vergleich verwendet den tatsächlichen PvE-Updatepfad der Testarena mit gleicher Ausrüstung, Seed und Abwehrregel innerhalb jeder Gruppe. Die Befehlswahl erfolgt automatisiert. Die Fälle decken Gruppen, Fernkämpfer, frühen Boss, Armadillo, Bossmodule und Finale ab. Zeitlimits werden separat ausgewiesen. Für die Funktionsprüfung werden alle Befehle freigeschaltet, auch wenn ein einzelnes Profil den nötigen Raumrang im normalen Verlauf noch nicht erreicht hätte. Die Vergleichsprofile sind deshalb keine Nachweise für die Erreichbarkeit dieser Ränge.

[Messwerkzeug](../tools/int11_validation.py) · [Nexus-Vergleiche](../tools/int11_synergy.py) · [Messdaten](../artifacts/INT11_KOMMANDO/vergleich.csv) · [Nexus-Messdaten](../artifacts/INT11_KOMMANDO/synergien.csv)

Die Pygame-Aufnahmen unter [INT11_KOMMANDO](../artifacts/INT11_KOMMANDO/) zeigen die Raumseiten, Befehlswahl, Zielwahl und einen aktiven Fokus. Gezielt geprüft werden unter anderem Phasenwechsel, Ausschluss von Offensivaufträgen, Abwehr, Panzerung, Schuldobergrenze und Zahlung vor Gefechtsende sowie der Profil-Roundtrip.

### Messgrenzen

Die Vergleichsläufe nutzen 30 Simulationsschritte pro Sekunde, höchstens 60 s und die Seeds 1729 und 1901. Nexus-Vergleiche verwenden zusätzlich den Seed 1901 und dieselbe Champion-Strategie auf beiden Seiten. Die automatisierte Bedienung bildet menschliche Zielwahl und Reaktionszeiten nur eingeschränkt ab. Ergebnisse kurzer Läufe und einzelne Seeds reichen für eine endgültige Balancefreigabe nicht aus.

### Vergleich ohne Nexus und ohne Champions

Zwei Seeds je Fall. S = Sieg, N = Niederlage, Z = Zeitlimit. Zeit und Hülle sind Mittelwerte aller Läufe einschließlich Niederlagen und Zeitlimits.

| Begegnung | Ohne Befehl | Fokusfeuer | Totaloffensive |
| --- | --- | --- | --- |
| Gegnergruppe | 2S/0N/0Z · 16,5 s · 100,0 % | 2S/0N/0Z · 15,7 s · 100,0 % | 2S/0N/0Z · 14,8 s · 100,0 % |
| Fernkampfgruppe | 2S/0N/0Z · 25,0 s · 100,0 % | 2S/0N/0Z · 24,7 s · 100,0 % | 2S/0N/0Z · 23,3 s · 100,0 % |
| Boss 8/5 | 2S/0N/0Z · 56,1 s · 97,8 % | 2S/0N/0Z · 48,7 s · 97,7 % | 2S/0N/0Z · 48,0 s · 98,4 % |
| Armadillo | 0S/0N/2Z · 60,0 s · 99,6 % | 0S/0N/2Z · 60,0 s · 100,0 % | 0S/0N/2Z · 60,0 s · 99,9 % |
| Spire mit Modulen 14/10 | 2S/0N/0Z · 21,8 s · 100,0 % | 2S/0N/0Z · 21,5 s · 100,0 % | 2S/0N/0Z · 18,8 s · 100,0 % |
| Finale 15/15 | 0S/2N/0Z · 50,0 s · 0,0 % | 2S/0N/0Z · 55,6 s · 2,0 % | 0S/2N/0Z · 52,6 s · 0,0 % |

Die Modulprüfung priorisiert die beiden Spire-Generatoren und zählt deren Zerstörung. Der Armadillo erreicht in diesem Zeitfenster das Limit. Die Daten erlauben dort keine Aussage zur vollständigen Kampfdauer.

Im Finale erzielt Fokusfeuer in diesen zwei Läufen zwei Siege, die Referenz und Totaloffensive verlieren. In Gruppen verkürzt Totaloffensive die Zeit. Die Unterschiede hängen von Angriffstakt, Startpunkten und Zielwahl ab. Die geringe Stichprobe begründet keine pauschale Anpassung der Konzeptwerte.

### Gezielte Korrekturen und Grenzen

- Breschenprotokoll berücksichtigt die separate Panzerungsschicht des Armadillo und lässt die vorhandene Schutzschicht für Module und Folgepakete unverändert.
- Gegenoffensive reagiert auf bestätigte Schild- und Ausweichereignisse, einschließlich real vermiedener Nahkampf- und Projektilkontakte.
- Bastionsschuld wird nach den vorhandenen Schutzschichten und vor der Begrenzung auf aktuelle Hülle erfasst. Zahlungen umgehen Schutzschichten und werden vor einem regulären Gefechtsende verrechnet.
- Die Kampfauswahl zeigt laufende Wirkzeiten und Abklingzeiten. Gesperrte Ausbaukäufe nennen die fehlende Rumpfstufe oder Ressourcen.
- Die Nexus-Messung umfasst alle sechs Bäume einzeln sowie einen legalen 90-SP-Mix. Drei aktive und passive Champions werden identisch eingesetzt. Die Werte einzelner Läufe stehen in der CSV.

**Tests** · 781 Tests in 75 isoliert ausgeführten Modulen bestanden. [Laufprotokoll](../artifacts/INT11_KOMMANDO/suite_summary.json). Aufruf `python -B tools/int11_run_suite.py`.
