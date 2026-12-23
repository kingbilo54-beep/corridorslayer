# MOD-01 – Endless-Konzept

**Status** · Konzept in Überarbeitung, keine produktive Implementierung. Die folgenden Beschlüsse ersetzen die zuvor vorgeschlagenen Obergrenzen der Schwierigkeit und die frühere Belohnungsverteilung. Mengen, Dropwahrscheinlichkeiten, Etappenabstände, Preise und Skalierungsfaktoren bleiben offen.

## Zugang und Ablauf

Endless wird nach dem ersten Abschluss von S1/15 in der vorhandenen Moduswahl zugänglich. Ein gespeicherter Sektorabschluss oder ein belegter freigeschalteter Sektor 2 genügt bei Altprofilen. Der Start wählt einen freigeschalteten NG+-Grad, Startsektor und eine verfügbare Druckstufe. Ausrüstung und wirksames Skillsystem werden für den Lauf festgehalten. Der bisherige Entwurf sieht keine Eintrittskosten vor.

Der Lauf besteht aus aufeinanderfolgenden normalen Wellen und wiederkehrenden Bosswellen. An Boss-Prüfpunkten werden Abschnitte gesichert und Ausfahrt oder Fortsetzung angeboten. Die genauen Etappen- und Bossabstände bleiben offen. Zwischen Wellen bleiben Hülle, Abklingzeiten, Munition, Ladungen, temporäre Effekte und offene Schadensschuld erhalten. Auswahl und Pause halten die Simulation an. Kampagne und Expeditionen behalten ihre eigenen Fortschritte.

## Schwierigkeit und Gegnerauswahl

Die Schwierigkeit wächst ohne endgültige Obergrenze. Auch ein vollständig ausgebautes Endgame-Schiff soll bei fortgesetztem Lauf an seine Grenzen gelangen. Welle 1000 ist eine außergewöhnliche Langzeitleistung und kein reguläres Farmziel.

- Die spätere Kurve muss mit wachsender Welle auch über bisherige Endgame-Werte hinausgehen. Reine HP-Zunahme genügt nicht. Rohschaden, Angriffs- und Gruppendruck sowie taktische Anforderungen entwickeln sich ebenfalls weiter.
- Der Entwurf nutzt abwechslungsreiche Gegnerrollen, Formationen, Angriffsabfolgen und Zeitfenster. Warnungen, erkennbare Trefferzonen und Gegenmaßnahmen bleiben lesbar. Begrenzungen gleichzeitig sichtbarer Akteure können technische Stabilität sichern und bilden keine endgültige Schwierigkeitsgrenze.
- HP sollen zur jeweiligen Begegnung passen und keine monoton langen Trefferfolgen erzwingen. Angriff, Bewegung, Vorbereitung und Recovery bleiben an die vorhandenen individuellen PvE-Mechaniken gebunden. Gezielte Abfolge und Zusammensetzung erhöhen den Druck, ohne Angriffe unvorhersehbar zu machen.
- Eine konkrete, überprüfbare Skalierungskurve und die Verteilung der Druckdimensionen werden erst anhand vollständiger Endless-Läufe festgelegt. Die alten begrenzten Faktoren im historischen Vergleich sind dafür keine Freigabe. Gegnerwerte dürfen von Welle, Regelversion, NG+ und Inhalt abhängen, nicht vom aktuellen Spieler-DPS oder der aktuellen Hülle.

Normale Gegner kommen aus dem freigegebenen Sektorenpool der regulären PvE-Gegner. Boss- und Legacy-Datensätze bleiben ausgeschlossen. Der Startsektor kann bis zum beim Start erreichten Kampagnenstand vorrücken. Bossauswahl und Referenzbegegnungen bleiben für den Lauf fest. Nur bereits besiegte Kampagnenarchetypen kommen in den Pool. Bei Altprofilen kann ein belegter freigeschalteter zweiter Sektor den ersten Abschluss nachweisen.

Lauf-ID, Regelversion, NG+, Startsektor, sortierte Referenzen und Ausrüstung werden gespeichert. SHA-256 über kanonisches JSON liefert einen Startwert. Getrennte deterministische Zufallsfolgen für normale Wellen und Bosszyklen verhindern gegenseitige Beeinflussung. Bei mehreren Bosskandidaten wird eine direkte Wiederholung übersprungen. Wiederaufnahme und Variantenwechsel dürfen keine neue Auslosung für bereits festgelegte Wellen erzeugen.

### Herausforderungen

Die sechs bisherigen Identitäten bleiben als Konzept erhalten. Die konkrete Stärke und Verfügbarkeit wird später validiert. Eine Wahl gilt für den nächsten Abschnitt, wird gespeichert und stapelt sich nicht mit anderen Herausforderungen. Standard bleibt wählbar.

| Herausforderung | Risiko und Vorteil |
| --- | --- |
| Sturmflotte | Mehr kleinere Gegner und dichterer Spawn. Flächenwirkung hilft gegen die geringere Einzelhülle. |
| Panzerverband | Weniger Ziele mit höherer Einzelhülle. Einzelzielwaffen und Modulschaden gewinnen an Bedeutung. |
| Fernfeuer | Vorhersagbarer Schwerpunkt auf Projektilgegnern. Passende Abwehr lässt sich gezielt einsetzen. |
| Nahkampfdruck | Mehr Kontaktrollen und überlappende Nahkampffenster. Fernfeuerdruck sinkt. |
| Wechselverband | Aufeinanderfolgende, vorhersehbare Gegnergruppen. Zeit zum Neuorientieren bei höherem Abstimmungsbedarf. |
| Bossdruck | Kürzere normale Abschnitte und anspruchsvollere Bossbegegnungen. |

Fehlt die benötigte Rolle, bleibt die Herausforderung mit Begründung gesperrt. Die Optionen sollen unterschiedliche Nexus-Builds und Innenraumkonfigurationen unterstützen. Schutz, Heilung, Schuld, Verbrauch und Abklingzeiten bleiben im bestehenden PvE-Pfad wirksam.

## Belohnungen und Abrechnung

| Anlass | Vorgesehene Belohnung |
| --- | --- |
| Erstmaliger Abschluss jeder Welle | Premiumwährung, vorläufig Juwelen genannt |
| Wiederholbare normale Wellen | Hauptsächlich Credits |
| Etappen und Bosswellen | Primär Credits, Data Cores beziehungsweise Champion-Beschwörungen, gegebenenfalls Premiumwährung |
| Besondere Endless-Meilensteine | Zusätzliche attraktive, einmalige Belohnungen und gegebenenfalls kosmetische Nachweise |

Der erste Abschluss jeder Welle wird dauerhaft pro Profil belegt. Der Abschluss und die Juwelen-Gutschrift werden gemeinsam gespeichert, damit ein Neustart nach einer Welle keine Gutschrift verliert oder verdoppelt. Alternativ kann ein dauerhaft belegter, einmalig abholbarer Anspruch verwendet werden. NG+-Grad, Druckstufe, Herausforderung, Neustart und Regelversion setzen den Erstabschluss nicht zurück. Ein wiederholter Abschnitt gewährt keine zweite Erstabschlussprämie.

Wiederholbare Credits und weitere Etappenbelohnungen werden am Prüfpunkt über einen eindeutigen Schlüssel aus Slot, Lauf-ID und Abschnitt gebucht. Besondere Meilensteine und ihre Abholung besitzen eigene persistente Nachweise. Kampagnen-Kill-, Quest-, XP-, Forschungs- und Idle-Auszahlungen laufen im Endless nicht zusätzlich. Bestehende Summon-Funktionen und Wahrscheinlichkeiten bleiben erhalten, bis ein eigener Beschluss die offenen Dropregeln festlegt.

Logistik behält einen wirtschaftlichen Vorteil bei wiederholbaren Credits. Der Bonus und die wiederholbaren Auszahlungen erhalten gemeinsame persistente Begrenzungen, die über Läufe und Varianten hinweg gelten. Der Bonus zählt zum Gesamtbudget. Die bisherigen Vorschläge für konkrete Budgetgrößen bleiben offen. L3-Idle und L4-Core-Procs erzeugen im Endless keine zusätzlichen dauerhaften Ressourcen. Kampagnen- und Radarboni werden nicht doppelt verrechnet. Die Kampagnenregeln und reguläre Kaufvorteile außerhalb des Modus bleiben bestehen.

Das vereinbarte Pay-to-Progress-Modell bleibt bestehen. Juwelen sind auch durch reguläres Spielen und über reguläre Meilensteine erhältlich. Preise, Mengen, Kaufangebote, Umtausch und Dropwahrscheinlichkeiten sind noch offen. Es werden hier keine Zahlungen oder neuen Spielwerte implementiert.

### Prüfpunktversorgung

Nach dem Boss wird offene Bastionsschuld zuerst beglichen. Ein lebendes Schiff erhält begrenzte Grundreparatur und kann eine verfügbare Versorgung wählen. Vorgesehene Optionen sind Feldreparatur, Wiederherstellung einer verbrauchten Verteidigungsladung, eine temporäre Leihgabe für ausgerüstete Munition, Scan oder Reparaturzelle sowie Kommandopunkte. Kapazitäten, Sperren und Verbrauch bleiben erhalten. Leihgaben gelangen nicht in den dauerhaften Bestand und verfallen am Laufende. Keine Wiederbelebung, kein Zurücksetzen von Cooldowns, Forschungsreserven oder Fähigkeiten. Mengen und Sperrzeiten werden erst im Gesamttest festgelegt.

### Ausfahrt, Sicherheit und Rekorde

Ausfahrt ist nach einem gesicherten Boss-Prüfpunkt möglich. Aufgabe oder Niederlage verwirft den ungesicherten Abschnitt gemäß bisherigem Entwurf. Bereits dauerhaft belegte Erstabschlüsse und abgeholte Meilensteine bleiben erhalten. Ein Prozessabbruch setzt am letzten Prüfpunkt mit identischem Seed und Zustand fort. Geänderte Ausrüstung verhindert die Fortsetzung dieses Prüfstands, eine sichere Ausfahrt bleibt möglich.

Wallet, Abschnittsbeleg, Meilensteinansprüche, Budgets, Rekord und Prüfpunkt werden atomar im aktiven Slot gespeichert. Wiederholte Buchungen bleiben wirkungslos. Der Prüfpunkt enthält Hülle, Munition, Ladungen, Cooldowns, Effekte, Schuld und Versorgungszustand. Schreibfehler lassen den letzten gültigen Stand bestehen. Zeitfenster benötigen Schutz gegen zurückgestellte Uhren. Ohne vertrauenswürdige Serverzeit bleibt lokale Manipulation ein Restrisiko.

Ein Rekord zählt nur vollständig besiegte Wellen, bei Gleichstand die kürzere aktive Zeit. Er bleibt nach Niederlage oder Aufgabe erhalten. Separate Rekorde gelten je Slot, Regelversion, NG+, Inhaltsstand, Startsektor und Druckstufe. Standardläufe und Läufe mit mindestens einer Herausforderung werden getrennt geführt. Risikoentscheidungen bleiben im Laufprotokoll nachvollziehbar.

## Meilensteine

Reguläre Meilensteine können ebenfalls Juwelen vergeben. Das eigenständige Menü gliedert sich in sechs Kategorien

- Kampagne
- Endless
- Schiffsausbau
- Champions
- Spielmodi
- Langzeitziele

Jede Kategorie erhält scrollbare Einträge mit Fortschrittsanzeige, sichtbaren Belohnungen und Abholfunktion. Erfüllte, abholbare und bereits abgeholte Einträge sind eindeutig unterscheidbar. Das Menü erhält eine eigene Oberfläche ohne gewöhnlichen Hauptmenühintergrund. Fortschritt und einmalige Abholung werden profilbezogen geführt; wiederholtes Laden und Abholen darf keine zweite Gutschrift erzeugen. Bestehende belegbare Meilensteine und bereits ausgezahlte Belohnungen bleiben erhalten. Die Behandlung nicht belegbarer Altdaten ist vor einer Migration zu klären.

## Systemanschluss und spätere Prüfung

- [game_modes.py](../game_modes.py) liefert den Moduseintrag. Der spätere Endless-Adapter ergänzt Zugang, Auswahl und Prüfstände.
- [pve_system.py](../pve_system.py), [boss_phases.py](../boss_phases.py) und [boss_progression.py](../boss_progression.py) liefern Kampfpfad, Formen und feste Referenzen. Normale Kampagnenbuchungen werden im Endless abgegrenzt.
- [expedition_system.py](../expedition_system.py) und [expedition_checkpoint.py](../expedition_checkpoint.py) dienen als Vorbilder für Seed, Prüfstände und einmalige Buchung. Expeditionen bleiben ein eigener Modus.
- Arsenal und Drohnenkommando behalten Treffer- und Salvenregeln. Bastion und Überleben behalten Schutz, Heilung und Schuld. Kommandant und Logistik behalten ihre Kampfregeln. Es gilt jeweils nur das aktive Legacy- oder v2-System.
- Hangar, Kommando, Reaktor, Verteidigung, Forschung und Mannschaft behalten ihre Ausrüstungsregeln. Navigation zeigt die nächsten Rollen an. Endless-Siege gewähren keinen Forschungsfortschritt.
- [milestone_system.py](../milestone_system.py) ist der Anschluss für die spätere Kategorien- und Abholoberfläche. [ROADMAP_2_BACKLOG.md](../ROADMAP_2_BACKLOG.md) hält die visuelle Überarbeitung zurückgestellt fest.

Vor Umsetzung werden vollständige Läufe mit frühen, mittleren und maximalen Schiffen, allen sechs Nexus-Richtungen und unterschiedlichen Innenräumen geprüft. Besonders wichtig sind Überlebensgrenzen, Kampfdauer, Einnahmen, die Wirkung von Logistik und Versorgung sowie die außergewöhnliche Anforderung von W1000. Zusätzlich sind verschiedene FPS, NG+-Grade, echte Ausweichbewegungen, Wiederaufnahme, Erstabschlussbelege und doppelte Abholung zu prüfen.

Die früheren Proben unten gelten ausschließlich für die damalige begrenzte Vergleichsvariante. Sie belegen keine unbeschränkte Skalierung, neue Premiumauszahlungen oder vollständige Endless-Läufe. Ihre Zahlen bleiben als historische Messbasis erhalten und sind keine verbindlichen Balancingwerte.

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
