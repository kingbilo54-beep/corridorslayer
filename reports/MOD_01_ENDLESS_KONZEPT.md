# MOD-01 – Konzept für Endless

**Status** · Entwurf zur gemeinsamen Bewertung. Sämtliche Zahlen in den folgenden Regeln sind Vorschläge. Es gibt noch keinen spielbaren Endless-Modus und keine gemessenen Endless-Kampfergebnisse.

## 1. Spielidee und Zugang

Endless ist eine Folge zunehmend schwerer Gefechtswellen. Jede fünfte Welle enthält einen einzelnen Boss. Nach dessen Niederlage kann der Spieler sicher aussteigen oder mit einer optionalen Herausforderung weiterspielen. Ein Lauf endet durch Ausfahrt, Aufgabe oder Niederlage. Die Kampagne bleibt der feste Fortschrittspfad mit Missionsabschlüssen. Expeditionen bleiben begrenzte Einsätze mit Routen und Fundzielen.

Der Modus wird nach dem ersten Abschluss von Sektor 1, Stufe 15 freigeschaltet. Als Nachweis gelten der gespeicherte Abschluss, ein abgeschlossener erster Sektor oder `highest_campaign >= 2`. Das deckt ältere Profile ab, deren einzelne Missionsnachweise fehlen. Es gibt keine Rumpf-, Nexus- oder Interior-Pflicht und keine Eintrittskosten. Die Auswahl erfolgt über Hauptmenü → Modi → Endless. Vor der Freischaltung zeigt der Eintrag den fehlenden Kampagnenabschluss. Die anderen geplanten Modi bleiben in ihrem bisherigen Umfang.

Der Spieler wählt einen freigeschalteten NG+-Grad von 0 bis zum gespeicherten Grad. Standard ist der zuletzt gewählte Grad. Die Wahl verändert weder den Kampagnen-NG-Grad noch den Kampagnenfortschritt.

## 2. Ablauf und Regeln

1. Vor dem Start werden Regeln, gewählter NG+-Grad, Ausrüstung und die verfügbaren Gegnerreferenzen angezeigt. Der Lauf übernimmt den aktiven Slot und dessen gültige Kampfkonfiguration.
2. Wellen 1–4 enthalten normale Gegner. Welle 5 enthält einen Boss. Dieses Muster wiederholt sich ohne festes Wellenende.
3. Eine normale Welle endet nach dem letzten besiegten Gegner. Eine Bosswelle endet nach allen vorhandenen Formen und der vollständigen Todessequenz.
4. Nach jeder fünften Welle werden die verdienten Belohnungen einmalig gesichert. Nur ein lebendes Schiff erhält einmal 10 % seiner maximalen Hülle, begrenzt auf fehlende HP. Dieser Schritt wird mit dem Prüfpunkt gespeichert. Er füllt keine Fähigkeiten, Ladungen oder Verbrauchsgegenstände auf.
5. An dieser Grenze kann der Spieler ausfahren oder für die nächsten fünf Wellen eine Herausforderung wählen. Ohne Auswahl gilt Standard. Die Auswahl wird vor der nächsten Welle festgehalten.
6. Zwischen den Wellen bleiben Hülle, verbleibende Ladungen, Abklingzeiten, temporäre Effekte und offene Schadensschuld erhalten. Fällige Bastionsschuld wird vor der Sicherung beglichen. Ein Tod während der Zahlung zählt als Niederlage.

Die Simulation hält zwischen Wellen an. Pausen und die Auswahlzeit zählen nicht zur aktiven Laufzeit. Temporäre Effekte laufen während dieser Pause nicht weiter und erhalten keine zusätzlichen Schüsse. Der Lauf nutzt den normalen PvE-Schadenspfad, vorhandene Ausweich-, Schild-, Feuerpausen-, Drohnen-, Champion-, Nexus- und Innenraumfunktionen.

### Entscheidungen alle fünf Wellen

| Auswahl | Nächster Abschnitt | Creditfaktor |
| --- | --- | ---: |
| Standard | Reguläre Wellen nach den Formeln | 1,00 |
| Sturmflotte | Vier zusätzliche normale Gegner, höchstens 28 insgesamt. Normale Gegner erhalten 0,85 × HP. Bosswerte bleiben gleich. | 1,10 |
| Panzerverband | Zwei normale Gegner weniger, mindestens zwei. Normale Gegner erhalten 1,25 × HP, Bosse 1,15 × HP. | 1,10 |

Die Varianten gelten ausschließlich für den nächsten Abschnitt. Die gleichzeitige Gegnerzahl und der Schadensfaktor bleiben begrenzt. Es gibt keine Stapelung und keine zufällige Neuauslosung durch Wiederladen. Die Standardroute bleibt jederzeit wählbar. Risikoentscheidungen werden im Rekord mitgeführt.

## 3. Wellen und Skalierung

Alle folgenden Größen hängen von Welle, Regelversion, gewähltem NG+-Grad und dem beim Start festgehaltenen Inhaltsstand ab. Aktuelle Spieler-DPS, Hülle, Rumpf und ausgerüstete Boni verändern die Gegnerwerte nicht.

Für Welle `w >= 1` gilt `k = w - 1`. Der Inhaltssektor ist `s = min(15, S_max, 1 + floor(k / 10))`, wobei `S_max` der beim Start erreichte Kampagnensektor, begrenzt auf 1 bis 15, ist. Das ist eine Inhaltsauswahl, keine Kampagnenfreischaltung. Die Welle verändert den regulären Kampagnenstand nicht.

### Normale Gegner

- Die Anzahl beträgt `min(24, 4 + floor(k / 2))`. Die gleichzeitig aktive Anzahl beträgt `min(10, 4 + floor(k / 10))`. Für Sturmflotte und Panzerverband gelten die Anpassungen aus der Entscheidungstabelle.
- Zwischen zwei Spawns liegen `max(0,6; 2,0 - 0,025 × k)` Simulationssekunden. Bei voller aktiver Gruppe wartet der nächste Spawn auf einen freien Platz. Es gibt keinen nachgeholten Spawnstoß.
- Der HP-Faktor beträgt `H_n = 1 + 0,10 × k + 0,004 × k²`. Der Schadensfaktor beträgt `D_n = min(6; 1 + 0,035 × k + 0,0005 × k²)`.
- Ausgangspunkt ist die normale Gegnerdefinition aus `pve_system.py` für den gewählten Typ in Sektor `s`, Stufe 1, mit den dortigen Sektor- und NG+-Faktoren. Die bisherige individuelle Angriffslogik bleibt erhalten. `H_n` gilt einmal für die maximalen HP. `D_n` gilt einmal für den fertig bestimmten Rohschaden vor der Spielerabwehr.
- Der Pool verwendet `normal_spawn_pool(s, t, recommended_hull)` mit `t = 1 + (k mod 4)` und dem festen `recommended_hull` des Sektors aus `campaign_system.py`. Dadurch wird die vorhandene Poolauswahl reproduzierbar genutzt. Die tatsächliche Ausrüstung dient nicht als Filter. Für die Basiswerte bleibt Stufe 1 maßgeblich.

### Bosse

- Jede durch fünf teilbare Welle enthält genau einen Boss und keine zusätzlichen Gegner. Der Pool umfasst die im Profil bereits besiegten Kampagnenbosse bis Sektor `s`. Pro Archetyp wird die früheste belegte Begegnung als feste Referenz gewählt. Fehlt bei einem Altprofil der Einzelbeleg für S1/15, belegt der freigeschaltete zweite Sektor den ersten Abschluss.
- Die Reihenfolge kommt aus einer deterministisch gemischten Liste. Bei mindestens zwei Kandidaten wird der unmittelbar vorherige Archetyp übersprungen. Der nächste Listenzyklus wird erneut deterministisch gemischt. Der Startpool und die Referenzbegegnungen bleiben für den Lauf fest.
- Ein Lauf erhält beim Start eine zufällige Lauf-ID. Regelversion, NG+-Grad, Inhaltssektor und die sortierten Bossreferenzen werden zusammen mit der ID gespeichert. Der SHA-256-Hash dieser Daten in kanonischer JSON-Darstellung bildet den Startwert. Getrennte, daraus abgeleitete Zufallsfolgen für `normal:<Welle>` und `boss:<Zyklus>` verhindern, dass Spawnreihenfolge und Bossauswahl einander verändern. Wiederaufnahme verwendet dieselben Daten. Die ID dient zugleich als Buchungsschlüssel.
- Die Basiswerte stammen aus `encounter_stats_for_stage(Referenzstufe, Referenzsektor, gewählter NG+-Grad)`. Damit bleiben individuelle Panzerung, Angriffe, Phasen und die vorhandene feste NG+-Kurve erhalten. Es kommt kein zweiter NG+-Faktor hinzu.
- Der HP-Faktor beträgt `H_b = 1 + 0,075 × k + 0,0025 × k²`. Beide Lebenspools werden nach ihrer bestehenden Berechnung einmal skaliert. Transformation, Immunität und Tod behalten ihre bisherigen Regeln.
- Der Schadensfaktor beträgt `D_b = min(5; 1 + 0,025 × k + 0,0004 × k²)`. Er gilt einmal auf den Rohschaden jedes Bossangriffs einschließlich einzelner Strahl- oder Flächentakte vor der Spielerabwehr. Individuelle Angriffsfaktoren und Phase 2 bleiben wirksam. Heilung, Schutz und Selbstkosten werden nicht mit `D_b` skaliert.

Die Schadensobergrenzen begrenzen einzelne Treffer. Die weiter wachsenden HP erhöhen langfristig den Zeit- und Ressourcenbedarf. Sehr lange Läufe benötigen vor einer Freigabe Messungen zu überlangen Kämpfen und Zahlenpräzision.

| Welle | Sektor bei `S_max = 15` | `H_n` | `H_b` | `D_n` | `D_b` | Normale Gegner / gleichzeitig |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1,000 | 1,000 | 1,000 | 1,000 | 4 / 4 |
| 5 | 1 | 1,464 | 1,340 | 1,148 | 1,106 | Boss |
| 10 | 1 | 2,224 | 1,877 | 1,356 | 1,257 | Boss |
| 20 | 2 | 4,344 | 3,327 | 1,845 | 1,619 | Boss |
| 50 | 5 | 15,504 | 10,677 | 3,915 | 3,185 | Boss |
| 100 | 10 | 50,104 | 32,928 | 6,000 | 5,000 | Boss |
| 150 | 15 | 104,704 | 67,677 | 6,000 | 5,000 | Boss |

Als Rechenbeispiel verwendet Welle 5 bei NG+0 den allein belegten Drachen aus S1/15. Dessen aktuelle Referenz beträgt rund 14.117,71 HP und 62,49 Basisschaden. Mit den vorgeschlagenen Faktoren ergeben sich rund 18.917,73 HP und 69,14 Rohbasis vor individuellen Angriffsfaktoren und Abwehr. Die Zahlen stammen aus dem vorhandenen Kampagnenkatalog und der Rechnung. Ein Endless-Kampf wurde dafür nicht ausgeführt.

## 4. Belohnungen und Wirtschaft

Jede vollständig abgeschlossene Welle trägt Credits zu einem vorläufigen Abschnittsertrag bei. Maßstab ist ein fester, versionsgebundener Katalog. Zunächst wird `N_s = max(1, idle_nominal_reward(5, 12, s))` aus dem vorhandenen Spiel ermittelt. Für `M_s` gilt das Maximum aller `N_j` für `1 <= j <= s`. Damit sinkt der Referenzbetrag beim Wechsel des Inhaltssektors nicht. Die Werte werden bei Veröffentlichung der Regelversion festgeschrieben.

Die Vorschlagswerte für S1 bis S15 lauten

- `N = [25, 48, 80, 41, 62, 99, 237, 336, 209, 385, 625, 215, 307, 415, 641]`
- `M = [25, 48, 80, 80, 80, 99, 237, 336, 336, 385, 625, 625, 625, 625, 641]`

Diese Referenz nutzt die vorhandene Poolberechnung als wirtschaftlichen Maßstab. Sie vergütet keine Idle-Zeit. Für eine normale Welle gilt `c_w = floor(M_s × (20 + min(k, 20)) / 10)`. Für eine Bosswelle gilt `c_w = floor(M_s × (20 + min(k, 20)) × 3 / 20)`.

Bei der Sicherung eines Abschnitts gilt `Credits = floor(sum(c_w) × R × (10 + min(ng, 5)) / 10)`. `R` beträgt 1,00 für Standard und 1,10 für die beiden Herausforderungen. Der NG+-Faktor wird einmal angewandt. Die vorhandenen Kampagnen-, Radar-, Logistik- und sonstigen Wirtschaftsboni erhöhen diese Auszahlung nicht zusätzlich. Bestehende Kaufpreise und Rabatte bleiben unverändert.

| Abschnitt | Annahmen | Credits bei NG+0, Standard |
| --- | --- | ---: |
| W1–5 | S1, `M_1 = 25` | 304 |
| W6–10 | S1, `M_1 = 25` | 372 |
| W11–15 | S2 erreicht, `M_2 = 48` | 847 |
| W21–25 | S3 erreicht, `M_3 = 80` | 1.760 |
| W96–100 | S10 erreicht, `M_10 = 385` | 8.470 |

Die Zahlen sind Modellrechnungen mit den derzeitigen Referenzwerten. Sie sind keine gemessenen Einnahmen pro Minute. Vor der Umsetzung müssen sie gegen reguläre Wiederholungsmissionen mit vergleichbarem Ausbau gemessen werden. Zielbereich für wiederholbare Credits sind 75–110 % des Kampagnenwerts je aktiver Minute. Bei Überschreitung werden die Auszahlungskonstanten vor Freigabe überprüft.

### Individuelle Meilensteine

Die erste gesicherte Welle 15, 30, 50, 75, 100, 150, 200, 300, 500 und 1.000 gibt jeweils einen Data Core. Diese zehn Nachweise gelten pro Slot über alle NG+-Grade und Regelvarianten hinweg. Sie können durch Wiederholung oder Neustart nicht erneut bezahlt werden.

Optionale kosmetische Abzeichen für W5, W25, W100, W300 und W1.000 markieren die erreichten Grenzen im Rekordbildschirm. Sie beeinflussen keine Kampfwerte. Es gibt keine zeitlich verpflichtenden Aufgaben und keinen zusätzlichen Power-Ausbau nur für Endless. Normale Kill-, Missions-, Quest-, Forschungs-, XP- und Idle-Auszahlungen werden im Endless-Lauf nicht parallel gebucht. Insbesondere dürfen Logistik-Kills keine zusätzlichen dauerhaften Cores erzeugen.

## 5. Ausfahrt, Niederlage und Rekorde

Die Ausfahrt ist nach einer gesicherten Bosswelle möglich. Eine Aufgabe außerhalb dieser Grenze beendet den Lauf und verwirft den ungesicherten Abschnitt. Bei Niederlage bleiben bereits gesicherte Credits und Meilensteine erhalten. Ein Neustart beginnt bei W1 mit einem neuen Lauf. Es gibt keine Reparatur- oder Eintrittsgebühr.

Ein aktiver Lauf hat eine eindeutige ID und höchstens einen offenen Prüfpunkt. Die Sicherung schreibt Wallet, beanspruchte Meilensteine, Abschnittsnummer, Rekord und Kampfprüfpunkt atomar in denselben Slot. Eine bereits gebuchte Abschnittsnummer darf keine zweite Auszahlung auslösen. Bei einem Schreibfehler bleibt die vorherige Buchung erhalten und die Sicherung kann erneut versucht werden. Nach einem Neustart wird der letzte gesicherte Prüfpunkt angeboten. Der laufende Abschnitt beginnt erneut mit seinem gespeicherten Zustand und derselben Reihenfolge.

Der Prüfpunkt muss Hülle, Ressourcen, Abklingzeiten, aktive Effekte, Verbrauch, Schadensschuld, gewählte Variante, Zufallszustand und Ausrüstungskennung enthalten. Geänderte Ausrüstung verhindert die Fortsetzung dieses Prüfpunktes. Die sichere Ausfahrt bleibt möglich. Es gibt keine Belohnung für bloß erreichte oder übersprungene Wellen.

Persönlicher Rekord ist die höchste vollständig besiegte Welle. Bei Gleichstand zählt die kürzere aktive Zeit bis zu dieser Welle. Bei Niederlage oder Aufgabe wird der Rekord der zuletzt vollständig besiegten Welle gespeichert, auch wenn der Abschnittsertrag verfällt. Ein unerwarteter Prozessabbruch kann höchstens den Stand seit der letzten Sicherung verlieren. Die Anzeige nennt zusätzlich höchste gesicherte Bosswelle, gewählten NG+-Grad, Ausrüstung und Ausstiegsgrund. Rekorde werden je Slot, Regelversion, NG+-Grad und Inhaltsstand geführt. Standardläufe und Läufe mit Herausforderungen werden getrennt gekennzeichnet. Die gewählten Herausforderungen bleiben im Laufprotokoll nachvollziehbar.

## 6. Nexus und Interior

| System | Verhalten im Endless-Lauf |
| --- | --- |
| Arsenal und Drohnenkommando | Bestehende Treffer-, Salven-, Formations- und Drohnenregeln wirken im normalen Kampfpfad. Laufzeitstatus bleibt über Wellen erhalten. |
| Bastion und Überleben | Schutz, Heilung und Abklingzeiten laufen regulär. Die einmalige 10-%-Prüfpunktheilung ist für alle Builds gleich. |
| Kommandant und Logistik | Kampffähigkeiten wirken regulär. Permanente Wirtschaftsboni und Core-Procs werden für die separate Auszahlung unterdrückt. |
| Hangar und Kommando | Die vorhandenen Belegungen und Befehle gelten. Kein kostenloser Vorrats- oder Kommandopunkte-Reset je Welle. |
| Forschung und Fertigung | Ausgerüstete Geräte bleiben aktiv. Herstellungsbestand und Einsatzgrenzen bleiben erhalten. Endless-Siege beschleunigen keine Kampagnenforschung. |
| Reaktor und Verteidigung | Energieverteilung und begrenzte Schutzsysteme funktionieren über den gesamten Lauf. Verbrauch und Sperren bleiben erhalten. |
| Mannschaft und Navigation | Bestehende Kampfdienste wirken über ihre normale Laufzeit. Navigation zeigt zusätzlich die nächsten Gegnerfamilien, Lyra die genaue Reihenfolge der nächsten zwei Wellen. Diese Vorschau verändert die Auswahl nicht. |

Für alte und v2-Profile gilt jeweils nur das aktive Skillsystem. Es werden keine SP vergeben, keine Champions automatisch umbelegt und keine Upgrade-Bedingungen verändert. Die Einteilung in offensive, defensive und Drohnen-Builds bleibt frei.

## 7. Technischer Anschluss für eine spätere Umsetzung

Die vorhandene Moduswahl in [game_modes.py](../game_modes.py) erhält später einen direkten Endless-Einstieg mit eigener Zugangsprüfung. [expedition_system.py](../expedition_system.py) und [expedition_checkpoint.py](../expedition_checkpoint.py) liefern Vorbilder für deterministische Läufe und Prüfstände. Der Expeditionskern und sein Belohnungsbuch bleiben für Expeditionen zuständig.

Der Endless-Adapter soll den bestehenden [PvE-Pfad](../pve_system.py), die [Bossphasen](../boss_phases.py) und die [festen Bossreferenzen](../boss_progression.py) nutzen. Er verwaltet Wellen, Auswahl, Abschnittssicherung und Rekorde. Er braucht eine ausdrückliche Abgrenzung von normalen Kill-, Missions- und Questbuchungen. Die vorhandenen Kampfsteuerungen bleiben zugänglich.

Für einen späteren Implementierungsauftrag sind insbesondere folgende Prüfungen vorgesehen.

- Freischaltung für neue und alte Profile, NG+-Auswahl und unveränderte Kampagnenstände.
- Wellen 1, 5, 10, 50 und 150, maximale Gegnerzahl, Spawnabstand und beide Bossformen.
- Gleiche Seeds bei unterschiedlichen FPS sowie identische Gegnerwerte bei unterschiedlichen Builds.
- Alle sechs Nexus-Richtungen und repräsentative Innenraumkonfigurationen, einschließlich Schutz, Heilung und begrenzter Ladungen.
- Ausfahrt, Tod, Schreibfehler, Neustart und wiederholte Buchungsversuche ohne doppelte Auszahlung.
- Creditrate pro aktiver Minute gegen Wiederholungsmissionen, Ausreißer bei Bossen und langfristige Laufzeit. Die vorgeschlagenen Werte bleiben bis zu dieser Prüfung vorläufig.
