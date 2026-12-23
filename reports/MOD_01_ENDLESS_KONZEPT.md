# MOD-01 – Endless-Konzept, Revision

**Status** · Zur Freigabe. Ausschließlich Konzept und isolierte Proben. Es gibt keinen produktiven Endless-Modus. Zahlen sind Vorschläge, keine geänderten Spielwerte.

## Zugang und Ablauf

Nach dem ersten Abschluss von S1/15 öffnet sich Endless in der vorhandenen Moduswahl. Ein gespeicherter Sektorabschluss oder ein belegter freigeschalteter Sektor 2 genügt bei Altprofilen. Der Start wählt einen freigeschalteten NG+-Grad, einen Startsektor und eine Druckstufe. Ausrüstung und wirksames Skillsystem werden für den Lauf festgehalten. Es gibt keine Eintrittskosten.

Vier normale Wellen, dann eine Bosswelle. Jeder fünfte Abschluss sichert den Abschnitt und bietet Ausfahrt oder Fortsetzung. Kämpfe nutzen den vorhandenen PvE-Schadenspfad, Bossphasen, Waffenpausen, Schutz, Drohnen, Champions und Innenräume. Zwischen Wellen bleiben Hülle, Abklingzeiten, Munition, Ladungen, temporäre Effekte und offene Schadensschuld erhalten. Die Auswahl pausiert die Simulation. Die Kampagne und Expeditionen behalten ihre eigenen Fortschritte.

Die Druckstufen werden vor dem Lauf gewählt und bleiben fest. q0 ist am Eingang verfügbar, q1 nach gesicherter Welle 50, q2 nach gesicherter Welle 150. Die Stufen eröffnen eigene Rekordklassen. Die Auswahl verändert keine Gegner anhand des aktuellen Builds.

## Deterministische Gegner und begrenzte Skalierung

Für Welle w gilt k = w − 1. Der Inhaltssektor ist s = min(15, Smax, s_start + floor(k/10)). Smax ist der beim Start erreichte Kampagnenstand, auf 1–15 begrenzt. Ein früher Startsektor kann bis Smax vorrücken. Das freigegebene Inhaltsset wird für den Lauf eingefroren.

**Normale Gegner.** Aus dem Sektor kommen nur reguläre Einträge, die in ENEMY_DATA und den individuellen Normalgegner-Profilen vorhanden sind, positive Spawngewichte besitzen und die feste Referenzstufe min(60, 12 + 3(s − 1)) erlauben. Keine Boss- oder Legacy-Einträge. Der Pool hängt weder vom ausgerüsteten Rumpf noch von den aktuellen Spielerwerten ab. Die vorhandenen Basiswerte stammen aus dem PvE-Pfad für s, Stufe 1 und den gewählten NG+-Grad.

Mit u = 1 − exp(−k/40) gelten Hn = (1 + 0,65u)(1 + 0,12q) und Dn = (1 + 0,75u)(1 + 0,18q). Hn skaliert maximale und aktuelle Gegner-HP einmal. Dn skaliert den fertigen Rohschaden einmal vor der Spielerabwehr. Basiswerte und individuelle Angriffsabläufe bleiben erhalten. Die Faktoren bleiben für q0 unter 1,65 beziehungsweise 1,75. Auch q2 hat feste Obergrenzen.

Die Standardanzahl ist n = min(24, 4 + min(12, floor(k/8)) + floor(max(0, k − 120)/80)). Gleichzeitig aktiv sind höchstens min(8, 3 + floor(k/20) + q) Gegner. Für gleichzeitig ausgeführte normale Angriffe gilt a = min(4, 1 + floor(k/20) + q, 3 + floor(max(0, k − 300)/150)). Zwischen zwei Angriffsbeginnzeiten liegen mindestens 0,45 Simulationssekunden. Bereits begonnene Angriffe laufen aus. Ein voller Platz wartet, ohne nachgeholte Angriffssalve. Spawnabstand ist max(0,9; (2,2 − 0,02k)(1 − 0,08q)) Sekunden, mit 0,8 Sekunden sichtbarer Eintrittswarnung. Ein voller Platz verschiebt den Spawn.

Ab k > 150 steigt p = 1 − exp(−(k − 150)/160). Je fünf Wellen rotiert der Schwerpunkt zwischen Projektilrollen, Rollen ohne Projektil und einem benachbarten Paar der sortierten Typen. Passende Typen erhalten Gewicht ×(1 + p), alle anderen ihr Basisgewicht. Fehlt eine Rolle, bleibt die normale Auswahl. Dadurch ändern sich Zusammensetzung und Angriffsüberlappung. Vorhandene Vorwarnungen und Angriffsfenster bleiben unverändert.

**Bosse.** Nur bereits besiegte Kampagnenarchetypen sind wählbar. Je Typ zählt die früheste belegte Begegnung als Referenz. T_s(ng) ist das Maximum aus dem Median der belegten Boss-Gesamt-HP in Sektor s und den Gesamt-HP seines Finales. Gesamt-HP umfassen alle vorhandenen Formen. Die aktuelle Kampagnenreferenz kommt aus encounter_stats_for_stage, die Formen aus boss_phases.py. Für einen Typ e mit Referenz in s0 gilt r_e = clamp(T_ref(0) / T_s0(0), 0,8, 1,2). Die Gesamt-HP sind T_s(ng) × C_s × r_e × Hb mit C_s = 0,05 + 0,95((s − 1)/14)² und Hb = (1 + 1,20u)(1 + 0,18q). Der ursprüngliche Formenanteil bleibt erhalten. Der Rohschaden nutzt den Referenz-Basisschaden bei ng, die vorhandenen individuellen Angriffs- und Phasenfaktoren und Db = (1 + u)(1 + 0,25q). Kein zweiter NG+-Faktor. Heilung und Selbstkosten werden nicht mit Db verstärkt.

Als weitere spätere taktische Stellschraube ist eine Verkürzung der reinen Wartezeit zwischen vollständig abgeschlossenen Bosssequenzen um höchstens 0,20u + 0,05q vorgesehen. Vorwarnung, Ausführung, Recovery, Transformation und Immunität werden dabei nicht gekürzt. Diese Änderung ist in den Proben noch nicht enthalten und muss je Archetyp geprüft werden. Keine zusätzlichen Bossangriffe parallel.

| Welle | Hn | Hb | Dn | Db | Gegner / aktiv / Angriffe |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1,000 | 1,000 | 1,000 | 1,000 | 4 / 3 / 1 |
| 5 | 1,062 | 1,114 | 1,071 | 1,095 | Boss |
| 50 | 1,459 | 1,847 | 1,530 | 1,706 | Boss |
| 150 | 1,634 | 2,171 | 1,732 | 1,976 | Boss |
| 500 | 1,650 | 2,200 | 1,750 | 2,000 | Boss |
| 1000 | 1,650 | 2,200 | 1,750 | 2,000 | Boss |

Die Tabelle zeigt Standard bei q0. Obergrenzen sind absichtlich endlich. Nach Erreichen der Grenzen bleiben Seeds, Rollen und Kombinationen variabel. Eine unbegrenzte Steigerung der Kampfzeit ist nicht vorgesehen. W1000 bedeutet einen Rekord in derselben begrenzten Regelversion.

## Sechs Herausforderungen

Die Wahl gilt für genau fünf Wellen. Standard bleibt frei wählbar. R ist der Creditfaktor. Die Auswahl erfolgt vor der nächsten Welle und wird gespeichert. Fehlende Rollen sperren die entsprechende Wahl mit Begründung.

| Herausforderung | Risiko und Vorteil | R |
| --- | --- | ---: |
| Sturmflotte | +4 normale Gegner, maximal 28; ein zusätzlicher aktiver Platz bis zum Limit 8; normale HP ×0,90, Spawnabstand ×0,85 mit Untergrenze 0,9 s. Dünnere Gegner erleichtern Flächenschaden. | 1,10 |
| Panzerverband | Zwei normale Gegner weniger, mindestens zwei. Normale HP ×1,25, Boss-HP ×1,15. Weniger Ziele, längere Einzelduelle. | 1,10 |
| Fernfeuer | Zwei von drei Spawns bevorzugen vorhandene Projektilrollen, jeder dritte nutzt den ganzen Pool. Die Auswahl ist vorhersagbar und erleichtert passende Abwehr. Kein Zusatzschaden. | 1,12 |
| Nahkampfdruck | Drei von vier Spawns bevorzugen Rollen ohne Projektil. +1 aktiver Platz und +1 Angriff bis zu den Limits 8 und 4. Weniger Fernfeuer, höherer Kontaktdruck. | 1,12 |
| Wechselverband | Zwei feste Typen in sortierter Reihenfolge. Die zweite Hälfte beginnt erst nach Ausschalten der ersten. Mehr Zeit zum Neuorientieren bei klarer, vorhersagbarer Zusammensetzung. | 1,15 |
| Bossdruck | Drei normale Gegner weniger, mindestens zwei. Boss-HP ×1,10 und Boss-Rohschaden ×1,12. Kürzere normale Wellen, höherer Bossdruck. | 1,15 |

Fernfeuer und Nahkampfdruck benötigen mindestens einen passenden Typ. Wechselverband benötigt zwei Typen. Die Standardauswahl nutzt die jeweiligen positiven Spawngewichte. Keine Herausforderung stapelt sich mit einer anderen. Die sechs Optionen verändern weder bestehende Angriffsmechaniken noch die Kampagnenwerte.

## Prüfpunkt und begrenzte Versorgung

Nach einer vollständig besiegten Bosswelle wird offene Bastionsschuld zuerst beglichen. Ein lebendes Schiff erhält einmal 8 % der Maximalhülle, begrenzt auf fehlende HP. Danach ist höchstens eine der folgenden Optionen verfügbar. Jede Option hat je Lauf eine eigene Sperre von 20 vollständig abgeschlossenen Wellen. Es gibt keine Wiederbelebung.

| Option | Wirkung | Grenze |
| --- | --- | --- |
| Feldreparatur | Zusätzlich 12 % Maximalhülle | Nur fehlende HP, keine Überheilung |
| Verteidigungswartung | Eine bereits verbrauchte Ladung eines ausgerüsteten Schutzsystems | Nur bis zur ursprünglichen Kapazität, keine Rücksetzung von Abklingzeiten oder F08/F11-Reserven |
| Versorgung | Eine temporäre Einheit eines ausgerüsteten F03/F06/F09-Munitionsmodus, einer vorhandenen Scanladung oder Reparaturzelle | Höchstens eine offene Leihgabe, zuerst verbrauchen, ursprüngliche Kapazität beachten, keine Rücksetzung von F04/F07/F10. Leihgabe verfällt bei Ausfahrt oder Tod und gelangt nie in den Bestand. |
| Kommando | +25 Kommandopunkte | Maximal 100, keine Befehls- oder Cooldown-Rücksetzung |

Ist eine Option nicht nutzbar oder gesperrt, bleibt die Grundreparatur erhalten. Ohne verfügbare Systeme ist eine Ausfahrt jederzeit möglich. Die Regeln gelten im Endless-Prüfpunktzustand und verändern keine Raum-, Forschungs- oder Inventarbestände. Die Wirkung über lange zusammenhängende Läufe ist vor Umsetzung gesondert zu prüfen.

## Auszahlung und Langzeitziele

Die versionierte Referenz N stammt aus idle_nominal_reward(5, 12, s). M_s ist das laufende Maximum von N bis s. Das verhindert sinkende Referenzbeträge beim Sektorwechsel. Die Werte werden mit der Regelversion eingefroren.

- N für S1–S15 = 25, 48, 80, 41, 62, 99, 237, 336, 209, 385, 625, 215, 307, 415, 641.
- M = 25, 48, 80, 80, 80, 99, 237, 336, 336, 385, 625, 625, 625, 625, 641.
- g = 1 + 0,25(1 − exp(−k/30)). Pro normaler Welle c = floor(2 M_s g), pro Bosswelle c = floor(3 M_s g).
- Abschnittsbetrag B = floor(sum(c) × R × (10 + min(ng,5))/10 × Q). Q ist 1,00 / 1,05 / 1,10 für q0/q1/q2. Alle Faktoren wirken einmal.
- Pro Slot gilt ein gemeinsames rollendes 24-Stunden-Budget für wiederholbare Endless-Credits von 1200 M_U. U ist der aktuell höchste freigeschaltete Sektor. Bereits verbuchte Beträge bleiben bei einer Änderung erhalten. Credits oberhalb des Budgets verfallen. Einmalige Meilensteine bleiben davon unabhängig.

Logistik bekommt einen begrenzten Vorteil analog zum aktiven Ertrag. Mit d = min(6, max(0, investierte SP im Baum − 30)) und den Rängen L1 und L10 gilt ell = 0,025 × L1 + L10 × (0,02 + 0,01d). Der zusätzliche Betrag ist floor(B × ell). Er ist auf 20 M_U pro rollenden 24 Stunden begrenzt und zählt zum gemeinsamen Creditbudget. Zuerst wird der Grundbetrag bis zur freien Grenze gebucht, danach der mögliche Bonus. Bei vollen Budgets bleiben Rekorde und einmalige Meilensteine erreichbar. Neustart, NG+-Wechsel und Risikoauswahl setzen die Budgets nicht zurück. Der Radarbonus und andere Kampagnen- oder Idle-Ertragsboni werden im Endless nicht zusätzlich angewandt. L3-Idle und L4-Core-Procs bleiben hier aus, L7 wirkt bei tatsächlichen regulären Käufen außerhalb des Laufs. Kampfregeln L2/L5/L6/L8/L9/L10 bleiben aktiv. Es gibt keine Core-Vergütung pro Kill und keine parallelen Missions-, Quest-, XP- oder Idle-Auszahlungen.

| Gesicherte Welle | Credits einmalig | Data Cores einmalig | Zusätzlicher Nachweis |
| ---: | ---: | ---: | --- |
| 10 | 750 | 1 | |
| 20 | 1.500 | 1 | Schleusenwächter |
| 35 | 2.500 | 2 | |
| 50 | 4.000 | 3 | q1 zugänglich |
| 75 | 6.500 | 4 | |
| 100 | 9.000 | 5 | Sternenpfad |
| 150 | 12.000 | 7 | q2 zugänglich |
| 250 | 18.000 | 9 | |
| 500 | 28.000 | 12 | Flottenanker |
| 1.000 | 45.000 | 16 | Wellenbrecher |
| 2.000 | 70.000 | 24 | |
| 5.000 | 110.000 | 36 | Unbeirrbar |
| **Summe** | **307.250** | **120** | Einmalig je Slot |

Bis W1000 steigt die Summe von bisher 10 auf 60 Cores und 127.250 Credits. Einschließlich der Ziele bis W5000 sind es 120 Cores und 307.250 Credits. Die kosmetischen Titel geben keine Kampfwerte. Alle Meilensteine werden über NG+-Grade, Starts und Regelvarianten hinweg je Slot nur einmal gezahlt. Die Belohnungen sind vorläufig und werden vor einer Implementierung gegen reale Kampagnen- und Expeditionsraten abgeglichen.

### Wirtschaftliche Modellrechnung

NG+0, Standardrisiko, keine vorherigen Budgetbuchungen. Die Zeit ist 4 × Median der normalen Einzelwelle plus Median des Bosses. Das ist eine Näherung aus getrennten Proben, kein durchgehender Lauf. L6 und L24 der Testverteilungen ergeben +7,5 %, L36 +15,5 %. Die Bonusspalte hält die Zeit für den reinen Geldvergleich konstant. Rundungen erfolgen wie oben, Credits/min = 60 B / Sekunden.

| Abschnitt | Standard-Credits | angenommene Zeit ohne L | Credits/min ohne L | mit L (gleiche Zeit) |
| --- | ---: | ---: | ---: | ---: |
| 1–5, q0 | 278 | 122,5 s | 136 | 298 (+20) |
| 61–65, q0 | 3173 | 129,2 s | 1474 | 3410 (+237) |
| 141–145, q0 | 8795 | 100,2 s | 5266 | 10158 (+1363) |
| 141–145, q1 | 9234 | 100,6 s | 5505 | 10665 (+1431) |
| 141–145, q2 | 9674 | 101,1 s | 5740 | 11173 (+1499) |

### Einkommen nach Nexus-Richtung

Modellierte Credits pro aktiver Minute bei q0, NG+0 und Standardrisiko, ohne einmalige Meilensteine oder vorherigen Budgetverbrauch. Die Zeit basiert auf denselben getrennten PvE-Proben. Logistik enthält den jeweiligen Bonus. Kürzere Kämpfe erhöhen auch bei anderen Bäumen den modellierten Ertrag pro Minute.

| Build | Früh Credits/min | Mitte Credits/min | Spät Credits/min |
| --- | ---: | ---: | ---: |
| none | 136 | 1474 | 5266 |
| A | 188 | 2108 | 6275 |
| D | 149 | 1592 | 5322 |
| B | 143 | 1499 | 5266 |
| U | 152 | 1528 | 5508 |
| K | 140 | 1459 | 5266 |
| L | 152 | 1616 | 6274 |

## Ausfahrt, Niederlage und Rekorde

Ein Lauf besitzt eine einmalige ID. Lauf-ID, Regelversion, NG+, Startsektor, sortierte Referenzen und Ausrüstung werden festgehalten. SHA-256 über kanonisches JSON liefert einen Startwert. Getrennte Zufallsfolgen für normal:Welle und boss:Zyklus verhindern gegenseitige Beeinflussung. Der Boss-Pool wird zyklisch deterministisch gemischt. Bei mindestens zwei Kandidaten wird ein direkter Wiederholungsboss übersprungen. Der nächste Zyklus wird aus seinem eigenen Seed gemischt.

Ausfahrt ist nach einer gesicherten Bosswelle möglich. Eine Aufgabe außerhalb der Grenze oder Niederlage verwirft den ungesicherten Abschnitt. Der letzte gesicherte Zustand bleibt erhalten. Bei einem Prozessabbruch wird derselbe Abschnitt mit demselben Seed und denselben Ressourcen erneut begonnen. Es gibt keine freie Neuauslosung. Ein Ausrüstungswechsel verhindert die Fortsetzung dieses Prüfstands, eine sichere Ausfahrt bleibt möglich.

Wallet, verbrauchte Budgets, Meilensteinbelege, Rekord und Prüfpunkt werden gemeinsam atomar im aktiven Slot gespeichert. Der Buchungsschlüssel besteht aus Slot, Lauf-ID und Abschnitt. Ein wiederholter Buchungsversuch ist wirkungslos. Bei Schreibfehler bleibt der letzte gültige Stand erhalten. Gespeichert werden auch Hülle, Munition, Ladungen, Cooldowns, Effekte, Schuld und die Sperren der Versorgung. Zeitfenster verwenden gespeicherte UTC-Belege mit Rücksprungschutz. Ohne vertrauenswürdige Serverzeit bleibt absichtliche lokale Uhrmanipulation ein Restrisiko.

Ein Rekord zählt nur vollständig besiegte Wellen, bei Gleichstand die kürzere aktive Zeit. Er bleibt auch nach Niederlage oder Aufgabe erhalten. Separate Ranglisten je Slot, Regelversion, NG+, Inhaltsstand, Startsektor und Druckstufe. Standardläufe und Läufe mit mindestens einer Herausforderung erhalten getrennte Rekorde. Einzelne Risikoentscheidungen stehen im Laufprotokoll. Kein Vergleich mit Kampagnen- oder Expeditionsrekorden.

## Systemanschluss

- [game_modes.py](../game_modes.py) liefert den Moduseintrag. Der spätere Endless-Adapter ergänzt Zugang, Auswahl und Prüfstände.
- [pve_system.py](../pve_system.py), [boss_phases.py](../boss_phases.py) und [boss_progression.py](../boss_progression.py) liefern Kampfpfad, Formen und feste Referenzen. Belohnungsereignisse der Kampagne müssen im Endless unterdrückt werden.
- [expedition_system.py](../expedition_system.py) und [expedition_checkpoint.py](../expedition_checkpoint.py) dienen als Vorbilder für Seed, Prüfstände und einmalige Buchung. Expeditionen bleiben ein eigener Modus.
- Arsenal und Drohnenkommando behalten Treffer- und Salvenregeln. Bastion und Überleben behalten Schutz, Heilung und Schuld. Kommandant und Logistik behalten ihre Kampfregeln. Es gilt jeweils nur das aktive Legacy- oder v2-System.
- Hangar, Kommando, Reaktor, Verteidigung, Forschung und Mannschaft behalten ihre vorhandenen Ausrüstungsregeln. Navigation zeigt die nächsten Rollen an. Es gibt keine kostenlose Neuaufladung pro Welle und keinen Forschungsfortschritt aus Endless-Siegen.

## Isolierte Validierung

[Messdaten](MOD_01_PROBEMESSUNG.csv) und [Probe](../tools/probe_mod01_concept.py) sind reproduzierbar. 192 isolierte PvE-Proben mit Seeds 1901 und 1729 bei 30 FPS endeten mit 192 Siegen. Sie testen einzelne Wellen oder einzelne Bossbegegnungen, keine vollständigen Endless-Läufe. Der Probeprozess nutzt ein temporäres Datenverzeichnis. Die CSV enthält theoretischen Kanonen- und Drohnen-DPS, Kampfdauer und Resthülle.

Früh ist R1, alle Module 1, Spielerlevel 5. Mitte ist R6, Kanone/Antrieb 7, Reaktor 6, Hangar 4, Schild/Panzerung/Reparatur/Radar 5, Spielerlevel 30. Spät ist R12, alle Module 15, Spielerlevel 60. Die Einzelbäume verwenden die vorhandenen 6/24/36-SP-Vorgaben, jeweils gegen dieselbe Ausrüstung ohne SP. Der zusätzliche 90-SP-Stresstest kombiniert Arsenal 30, Drohnen 24, Bastion 12, Überleben 12, Kommandant 6 und Logistik 6 sowie Innenräume. Er ist ein Endgame-Modell und kein frisch erreichbares NG+0-Profil. Keine Champions in den Profilen.

Die Probe steuert gezielte offensive Fähigkeiten, Schildimpuls, verfügbare Heilung und im Mischprofil ausgewählte Innenraumfunktionen automatisch. Sie verwendet feste Schiffspositionen und kein manuelles Ausweichen. Bossauswahl und Startpositionen sind für die Probe fixiert, normale Spawns und Angriffslimits werden im Messprozess überlagert. Boss-Wartezeitverkürzung, volle Seed-Auswahl, Prüfpunktversorgung und Buchung sind noch nicht implementiert oder getestet. Die Proben belegen daher Kampfverhalten ausgewählter Situationen, keine Siegquote kompletter Läufe.

### Einzelbäume bei q0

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

### Druckstufen am späten Referenzboss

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

### Herausforderungen in der Mitte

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

### Späte Einzelproben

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
