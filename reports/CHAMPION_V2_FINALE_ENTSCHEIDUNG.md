# Champion V2 – konsolidierte Entscheidungsvorlage

## Geltung und Freigabe

Diese Vorlage ersetzt die Entwurfsentscheidungen in CHM-08 und dessen früheren Revisionen. Historische Berichte bleiben als Nachweise erhalten. Die Wirtschaft V3 bleibt unverändert. Die produktive Champion-Implementierung, persönliche Profile und Originalgrafiken sind von diesem Konzeptauftrag unberührt.

Zur Freigabe stehen die unten festgelegte vollständige Ziehungstabelle einschließlich Credit-Paket, die einmalige Auswahl der Meilenstein-Shards, die gemeinsame EXP-Kurve sowie die vorgeschlagenen Ereignismarken. Die zuletzt überarbeiteten individuellen Kampfwerte und Kapitänsboni sind übernommen. Die tatsächliche Kontaktpose und die Laufzeitintegration müssen im späteren Implementierungsschritt abgenommen werden.

## Mannschaft und Entwicklung

Ein Kapitän und vier unterschiedliche Kampf-Champions können gleichzeitig eingesetzt werden. Nur Lunara und Solaris sind Kapitäne. Ein Offizier kann nicht gleichzeitig einen Kampfplatz belegen. Jeder Champion hat höchstens eine ausgerüstete aktive Fähigkeit. Passive gelten nach Freischaltung unabhängig von der gewählten aktiven Fähigkeit.

| Sterne | Levelgrenze | Gesamtkosten individuelle Shards | Freischaltung |
| ---: | ---: | ---: | --- |
| Fusion, 0 | 40 | 30 | Grundfähigkeit |
| 1 | 50 | 60 | Passive |
| 2 | 60 | 90 | Zweite Fähigkeit bei Lunara und Solaris, sonst Skalierung |
| 3 | 70 | 120 | Skalierung |
| 4 | 75 | 150 | Dritte Fähigkeit bei Lunara und Solaris |
| 5 | 80 | 180 | Letzte Skalierung |

Fusion und jeder Stern kosten einzeln 30 Shards. Ein Volltreffer liefert 30 Shards der Identität, bei Besitz ebenso. Die Fusion erfolgt als ausdrücklicher Kauf; gesammelte Shards und EXP bleiben bis zur Verwendung erhalten.

## Beschwörung

Einzelzug 4 Data Cores, zehn Züge 36. Die Tabelle gilt für normale Züge. Sie umfasst genau 100 %. Der bisher offene Anteil von 22,5 % besteht aus 1 % seltenem Volltreffer und 21,5 % Credit-Paket mit 1.000 Credits. Credits gehen in die bestehende Wallet, haben keine Core-Konversion und werden im Zeitmodell nicht als zusätzliche Core-Einnahme gerechnet. Der Betrag hält den zusätzlichen Credit-Zufluss klein.

| Ergebnis | Seltenheit | Identität und absolute Chance |
| --- | ---: | --- |
| Volltreffer, 30 Shards | R 1 % | Ingenieur 1 % |
| Volltreffer, 30 Shards | E 5 % | Lyra 2,5 %, Nova 2,5 % |
| Volltreffer, 30 Shards | L 1 % | Kuroi, Lunara, Solaris je 0,333333… % |
| Shard-Paket | R 16 % | Ingenieur 16 %, 4 Shards |
| Shard-Paket | E 5,5 % | Lyra, Nova je 2,75 %, 2 Shards |
| Shard-Paket | L 15 % | Kuroi, Lunara, Solaris je 5 %, 5 Shards |
| EXP-Item | 35 % | 240 EXP, frei einem Champion zuweisen |
| Credits | 21,5 % | 1.000 Credits |

Jeder 70. Zug ersetzt die normale Ziehung durch eine legendäre Belohnung. Mit 50 % entsteht ein Volltreffer, mit 50 % ein Paket von 30 individuellen legendären Shards. Jede Identität hat je Zweig 1/6 Wahrscheinlichkeit. Der Zähler zählt profilweit jeden Zug, auch im Zehnerpaket, und wird durch natürliche Volltreffer nicht zurückgesetzt. Die Garantie sichert eine legendäre Identität, eine bestimmte Identität ist nicht garantiert. Die Oberfläche zeigt den Zähler und beide Garantieergebnisse. Der Zähler und die Ziehung werden zusammen mit dem Ressourcenabzug atomar gespeichert.

Über vollständige 70er-Zyklen gelten für normale Ergebnisse zusätzlich 69/70 der Tabellenchance. Je legendärer Identität kommen je Zyklus 1/6 Volltreffer und 1/6 Shard-Garantie hinzu. Pro normalem Zug ergeben sich einschließlich Volltreffern 0,94 / 0,805 / 0,35 Shards für eine konkrete R/E/L-Identität. Mit Garantie sind es langfristig etwa 0,927 / 0,794 / 0,488. EXP-Items sind 84 EXP pro normalem Zug im Mittel, über Zyklen 82,8. Credit-Pakete ergeben im Mittel 215 Credits pro normalem Zug. Das Zehnerpaket hat dieselben Einzelchancen, spart aber 4 Cores gegenüber zehn Einzelzügen.

## Einmalige Shard-Meilensteine

Bei 15, 45, 75, 120 und 180 erstmals abgeschlossenen regulären Missionen wird je eine Belohnung freigeschaltet. Eine Mission ist durch Sektor und Stufe identifiziert. Wiederholungen und NG+ erzeugen keinen zweiten Nachweis. Beim Abholen wählt der Spieler genau eine der sechs Identitäten. Die Menge beträgt je nach Seltenheit R 6, E 7 oder L 10 Shards. Ein Meilenstein ist für genau einen Champion verwendbar.

Die Auswahl kann bis zur Bestätigung geändert werden. Nach erfolgreicher gemeinsamer Speicherung von Belohnung und Anspruchskennung bleibt sie unveränderlich. Ein späterer Wechsel betrifft nur noch nicht abgeholte Ansprüche. Die Kennung ist je Profil und Schwelle eindeutig und bleibt bei Neustart, NG+ und Migration erhalten. Bereits fortgeschrittene Profile erhalten belegte, noch offene Ansprüche rückwirkend. Alte belegte Auszahlungen werden übernommen; bei unklarer Auszahlung oder nicht belegbarem Fortschritt bleibt der betreffende Anspruch zur Prüfung offen. Migration und Abholen erzeugen keine zweite Gutschrift.

## EXP und Freischaltungen

Empfehlung ist gemeinsame Kampagnen-EXP. Jede Identität erhält 1/5 der Basis-Missions-EXP als gemeinsames Konto, auch vor der Fusion. Die Division bleibt bei leeren Plätzen konstant. Ein Item wird genau einmal manuell einem Champion zugeordnet. EXP beeinflusst keine Sterne. Gesperrte EXP wird gespeichert und wird beim nächsten Stern nutzbar. Es gibt keine automatische Heilung oder Wiederbelebung durch einen Levelaufstieg.

Die Missions-EXP folgen der bestehenden Kampagnenformel 60 + 12 × Stufe, multipliziert mit 1,5 auf Stufen 5/10 oder 3 auf Stufe 15. Wiederholungen erhalten zusätzlich ×0,4, gerundet wie in rpg_config.campaign_xp. Kein eigener täglicher Bonus. Das Item liefert 240 EXP. Die Kurve ist kumulativ und verwendet die unten genannten Anker. Zwischen zwei Ankern wird linear interpoliert und auf ganze EXP gerundet. Level 1 hat 0 EXP.

| Zieltag der Referenz | Level | Kumulative EXP |
| ---: | ---: | ---: |
| 0 | 1 | 0 |
| 1 | 10 | 1.955 |
| 3 | 20 | 6.015 |
| 7 | 30 | 14.219 |
| 10 | 40 | 19.729 |
| 14 | 50 | 27.062 |
| 18 | 60 | 33.885 |
| 23 | 70 | 42.655 |
| 26 | 75 | 47.854 |
| 30 | 80 | 54.868 |

Die vollständigen 80 Schwellen stehen in [den Modelldaten](CHM_V2_FINAL_MODEL.json) unter xp_thresholds, Index 0 entspricht Level 1. Die Anker sind aus dem Median der V3-Profile bei freiwillig 50 % Core-Budget, gemeinsamem Missionskonto und erwarteter gleichmäßiger Item-Zuteilung an fünf Plätze abgeleitet. Sie lösen keine zeitliche Sperre aus.

| EXP-Variante | Konsequenz |
| --- | --- |
| Individuell | Nur eingesetzte Champions sammeln Missions-EXP. Teamwechsel kosten Fortschritt. |
| Gemeinsam | Alle erhalten den festen Kontoanteil. Späte Teamwechsel bleiben möglich, Items bleiben individuell. |
| Hybrid | Bei erster Einsetzung einmalig 80 % des bisherigen gemeinsamen Kontos, danach individuelle EXP. Erfordert dauerhafte Einsetzungsnachweise. |

Die Gegenrechnung unten verwendet bei individueller und hybrider EXP 50 % Einsatzzeit nach Erwerb, bei allen Varianten dieselbe Item-Zuteilung. Die Werte sind Mediane der Vollentwicklung einschließlich Sternen.

| Champion | Gemeinsam | Individuell | Hybrid |
| --- | ---: | ---: | ---: |
| Ingenieur | 31 | 63 | 56 |
| Lyra | 34 | 63 | 56 |
| Nova | 35 | 63 | 56 |
| Kuroi | 48 | 61 | 58 |
| Lunara | 48 | 61 | 58 |
| Solaris | 48 | 61 | 59 |

## Kampfregeln

B ist der normale Kanonenbasiswert vor Hüllen-, Spielerlevel-, Nexus-, Kapitäns-, Krit- und Zielabwehrboni. Direkter Fähigkeitsschaden ist B × Koeffizient × (1 + 0,006 × (Level−1)) × (1 + 0,08 × Sterne). Bei Level 80 und fünf Sternen ergibt das 2,0636 × den Koeffizienten. Zielabwehr wird einmal im zentralen Schadenspfad angewendet. Hauptwaffen-Krit, Sprengspitze und Durchschlag wirken nicht auf diese Treffer. Heilung und buffs verwenden ihre jeweils unten genannten Regeln. Abklingzeit beginnt nach der Körpersequenz. Abbruch verbraucht die Abklingzeit. Ungültige Ziele, Immunität und Transformation entfernen offene Treffer. Jeder Treffer trägt Aktivierungs-ID und Trefferindex.

### Ingenieur · selten · Reparatur

Feldreparatur heilt am Ende des 2-s-Casts 8 % Maximalhülle, skaliert mit (1 + 0,002 × (Level−1)) × (1 + 0,08 × Sterne). Nur fehlende Hülle zählt. Ab Stern 1 folgen nach erfolgreicher Heilung 2 % Maximalhülle über 2 s, interne Sperre 20 s. Gesamtheilung höchstens 16 % pro Einsatz, kein Wiederbeleben. Cooldown 28 s nach Cast. Reparaturstrahl und Einschlag sind visuell, sie lösen keine zweite Heilung aus.

### Lyra · episch · Hauptwaffen-Krit

Ziel-Overlay beginnt nach 2 s Cast, hält 6 s und erhöht die Hauptwaffen-Kritchance um 8 + 2 × Sterne Prozentpunkte, maximal 18. Cooldown 24 s nach Cast. Ab Stern 1 kommen gegen das fokussierte Ziel 5 Krit-Prozentpunkte hinzu. Bestehende Krit-Obergrenze gilt einmal. Bei fünf Sternen und kontinuierlichem Fokus beträgt die mittlere Erhöhung ideal 5 + 18 × 6/26 = 9,15 Prozentpunkte. Overlay, Krit- und Ziel-FX erzeugen keine Treffer.

### Nova · episch · gezielter Einzelzielschaden

Plasmastoß trifft ein gültiges Einzelziel oder ausgewähltes Bossmodul für 3 B vor Skalierung. Ab Stern 1 erhält der eigene Modultreffer ×1,10. Cooldown 18 s nach 5 s Körpersequenz. Aufstieg 0–1,5 s, Angriff 1,5–3,5 s, Abstieg bis 5 s. Freigabe im Angriffsclip bei 2,5625 s, Frame 17 des 32er-Clips. Der frühere 4,0625-s-Kontakt ist eine Referenz-Flugzeit, kein garantierter Treffer. Schaden entsteht bei tatsächlicher Kollision einmal.

### Kuroi · legendär · isolierte Klingenfolge

Drei Kontakte à 0,55 B und ein Abschluss à 1,35 B. Steht kein anderer Gegner innerhalb von 120 Einheiten, erhält nur der Abschluss ×1,65. Ab Stern 1 gewähren vier gültige eigene Kontakte am selben Ziel der nächsten Hauptsalve innerhalb von 3 s +15 % direkten Salvenbonus. Kein zusätzlicher Schuss. Kuroi und Solaris addieren ihre einmaligen Salvenboni zu höchstens 40 Prozentpunkten. Cooldown 18 s nach 8,333 s Sequenz. Aufstieg 0–1,5 s, Dash bis 2,5 s, Combo bis 4,5 s, Finisher bis 5,833 s, Rückkehr und Landung bis 8,333 s. Vorgeschlagene Kontakte bei 2,875 / 3,5 / 4,25 / 5,5 s, entsprechend Combo-Frames 9/24/42 und Finisher-Frame 24. Kontakt nur bei tatsächlicher Klingenreichweite. Rückkehr verursacht keinen Schaden.

### Lunara · legendär · Mondkontrolle und Schutzkapitänin

Mondsichel gibt drei Projektile à 0,6 B auf ein Ziel frei, Cooldown 16 s nach 2 s Cast. Vorgeschlagene Frames 12/18/25 bei 16 FPS. Eklipse ab Stern 2 erzeugt bei Frame 24 eine Kugel für 1,4 B auf bis zu drei Ziele im Radius 90, 20 % Verlangsamung für 1,5 s nur bei normalen Gegnern, Cooldown 22 s. Mondfall ab Stern 4 erzeugt ab 2 s vier Einschläge im Abstand 0,25 s à 1,15 B, maximal zwei Treffer je Ziel und zwei Ziele im Radius 85, Cooldown 20 s. Alle Casts dauern 2 s. Ab Stern 1 verlangsamt der erste eigene Treffer einen normalen Gegner um 10 % für 1 s, interne Sperre 10 s.

Als Kapitänin erhöht Lunara die maximale Hülle nach übrigen Hüllenboni um 12 %. Der erste gültige direkte Hauptwaffen- oder Drohnentreffer verlangsamt alle 10 s ein normales Ziel um 25 % für 3 s. Gegen Bosse ersetzt der Schutzimpuls den Slow. Der erste positive direkte HP-Schaden eines Bossangriffs je 20 s wird nach bestehendem Schutz um 20 % reduziert, höchstens um 4 % der maximalen Hülle. Kein Schutz gegen Schaden über Zeit. Eigene Slows stapeln nicht, die stärkere Wirkung gilt. Hüllenverhältnis bleibt beim Kapitänswechsel erhalten.

### Solaris · legendär · Flächenschaden und Angriffskapitän

Sonnenurteil verursacht 2,8 B je Ziel bis zu drei Ziele im Radius 100, Cooldown 24 s nach 2 s Cast, Freigabe Frame 24. Ab Stern 1 erhält eigene Flächenwirkung ×1,10 je Ziel bei mindestens zwei unterschiedlichen getroffenen Zielen. Göttliche Strahlung ab Stern 2 erzeugt drei Kontakte à 1 B bei Frames 20/24/28 auf einem Ziel mit freier Strahllinie, Cooldown 20 s. Himmelsarsenal ab Stern 4 erzeugt sechs Speere à 1 B, maximal zwei je Ziel und drei Ziele im Radius 80, Cooldown 24 s. Gegen zerstörbare Module ×1,60. Freigabe bei Frames 16/18/21/23/26/28; Schaden erst bei Einschlag. Alle Casts dauern 2 s. Ein Boss und seine Module zählen für den Flächen-Passivbonus als ein Ziel.

Als Kapitän erhöht Solaris direkten Hauptwaffenschaden einmal um Faktor 1,12. Alle 10 s erhält eine Hauptsalve +25 Prozentpunkte direkten Salvenbonus. Der erste Impuls folgt nach 10 s, Feuerpause speichert keine Impulse. Keine Wirkung auf Drohnen, Fähigkeiten, Flächen- oder Zusatzschaden.

## Animationen und Ereignisse

Die [Metadaten](../champions) weisen pro Clip Frames und FPS aus. Die Körperdauer ist Frames/FPS. Die Stichproben der tatsächlichen Bildinhalte zeigen die vorgesehenen Körper- und Effektarten. Bei Kuroi wurden zusätzlich Combo- und Finisher-Posen geprüft. Novas Mündung leuchtet im mittleren Angriffsclip auf. Lunaras Mondsichel und Solaris' Strahl nutzen eine anhaltende Geste mit mehreren zeitlich getrennten Effekten. Die Kontaktmarken sind Vorschläge innerhalb der sichtbaren Posen. Exakte Waffen- und Kontaktpunkte müssen im späteren Renderer bestätigt werden.

| Champion | Vorhandene Körpersequenz | Effekt und Ereignis |
| --- | --- | --- |
| Ingenieur | 32/16 = 2 s | Heilung bei 2 s, repair_beam und repair_impact je 24/16 = 1,5 s |
| Lyra | 32/16 = 2 s | Overlay ab 2 s, targeting_overlay/critical_buff jeweils 24/16 = 1,5 s |
| Nova | 24/16 + 32/16 + 24/16 = 5 s | Projektil bei 2,5625 s, Flug und Impact separat |
| Kuroi | 24/16 + 24/24 + 48/24 + 32/24 + 24/24 + 24/16 = 8,333 s | Drei Combo-Kontakte, ein Finisher; slash_effect und execution_effect parallel |
| Lunara | Drei Casts je 32/16 = 2 s | Mondsichel, Kugel und Mondfall mit getrennten Projektil- und Einschlagclips |
| Solaris | Drei Casts je 32/16 = 2 s | Kugel, Strahl und Speere mit separaten Effekten; Kollisionsereignisse je Index |

## Synergien und Grenzen

Arsenal, Krit, Durchschlag und Sprengspitze verstärken Champion-Treffer nicht. Solaris und Lyra wirken auf direkte Hauptwaffe, Kuroi auf eine Salve. Drohnenkommando und Hangar behalten eigene Schadensquellen. Lunara kann auf direkte Drohnentreffer reagieren. Bastion und Überleben verwenden den zentralen Heil- und Schutzpfad. Kommandant kann nur den Grund-Cooldown bis mindestens Faktor 0,75 verkürzen, ohne den Cast zu beschleunigen. Reaktor und Verteidigung wirken einmal im zentralen Pfad. Logistik erzeugt keine zusätzlichen Champion-Beschwörungen. Forschung, Fertigung, Navigation und Mannschaft behalten ihre bestehenden Ressourcen und Offizierskonflikte.

Alle Treffer werden je Aktivierung und Index höchstens einmal gebucht. Flächen treffen höchstens die angegebene Zahl unterschiedlicher Ziele. Bei Bossmodulen wird pro Treffer entweder das gewählte Modul oder die Hülle desselben Bosses getroffen. Ein Projektil muss tatsächlich kollidieren. Phasenwechsel, Tod und Kampfabbruch bereinigen offene Ereignisse und Buffs. Die spätere Implementierung muss diese Regeln im regulären PvE-Pfad prüfen.

Die Sammlung zeigt Porträt, Besitz, Sterne, Level, gespeicherte EXP und Shards. Die Teamansicht kennzeichnet Kapitän, Kampfplätze und Offiziersdienst. Die Auswahl zeigt nur freigeschaltete aktive Fähigkeiten und ihre Kontaktzahl. Die Beschwörungsansicht zeigt Einzelchancen, Zehnerpreis und Garantie-Zähler. Offene Meilensteinansprüche erhalten eine Vorschau mit Auswahl und Bestätigung. Im Kampf bleiben höchstens fünf kompakte Champion-Aktionen sichtbar.

## Validierung der Entwicklung

Die [64.800 bisherigen V3-Läufe](ECON_V3_CHAMPION_MODEL.json) bleiben der Ausgangspunkt. Die Ergänzung verwendet dieselben neun automatisierten 30-Hz-Progressionsprofile und modelliert 2.700 gemeinsame Zufallsverläufe mit 300 je Profil. Es handelt sich um Monte-Carlo-Rechnungen, keine neuen PvE-Kämpfe. 50 % des nach Ausgaben und Reserven frei verfügbaren Core-Budgets werden freiwillig für Zehnerpakete verwendet. Reste bleiben erhalten. Die beobachteten NG+-Raten werden nach Tag 60 bis Tag 180 fortgeschrieben. Zusätzliche freiwillige Modulkäufe und spätere Spielmodi können die Budgets verringern. Die Credit-Pakete werden nicht in höhere Core-Einnahmen zurückgerechnet.

Die Eingangskurve verteilt die bis zum Kampagnenabschluss gemessene Missions-EXP und die 225 eindeutigen Missionen näherungsweise über die beobachtete Abschlusszeit. Die Meilensteine folgen dieser Näherung. Die letzten sieben projizierten Tage liefern die Fortschreibungsrate nach Tag 60. Bei voller Budgetnutzung kann der zusätzliche Credit-Zufluss die Kaufreihenfolge verändern. Diese Rückkopplung ist hier nicht simuliert.

Die Einzelwerte sind Gegenrechnungen, bei denen alle fünf Meilensteine auf die jeweils betrachtete Identität gehen. Sie können nicht gleichzeitig für alle Champions ausgeschöpft werden. Die gemeinsame Teamrechnung teilt jede Ziehung und jedes Item genau einmal zu. Die Meilensteine gehen jeweils an das Teammitglied mit den wenigsten Shards, bei Gleichstand bevorzugt an die höhere Seltenheit. Das Beispielteam besteht aus Lunara als Kapitän sowie Lyra, Nova, Kuroi und Solaris. Ingenieur bleibt außen vor.

| Champion | Erhalt P10 / Median / P90 | Level 80 und 5 Sterne P10 / Median / P90 | Zielmedian |
| --- | --- | --- | --- |
| Ingenieur | 3 / 5 / 5 | 29 / 31 / 40 | 30–35 |
| Lyra | 4 / 5 / 6 | 30 / 34 / 57 | 35–45 |
| Nova | 3 / 5 / 6 | 30 / 35 / 55 | 35–45 |
| Kuroi | 2 / 3 / 4 | 33 / 48 / 70 | 45–60 |
| Lunara | 2 / 3 / 4 | 33 / 48 / 70 | 45–60 |
| Solaris | 2 / 3 / 4 | 32 / 48 / 71 | 45–60 |

Das vollständige Fünferteam erreicht Level 80 und fünf Sterne im Median an Tag 79, P10/P90 bei 64/98. Die individuellen Zielmediane werden weitgehend erreicht, Lyra liegt einen Tag darunter. Die Teamdauer ist wegen des gemeinsamen Budgets länger. Eine volle freiwillige Verwendung der freien Cores beschleunigt den Ausbau erheblich, wie die V3-Budgetvarianten zeigen. Es gibt keine tägliche Ausgabesperre.

## Umsetzungsvorbereitung

Nach Freigabe sind zuerst der Datenkatalog, die atomare Ziehung samt Garantie und Meilensteinquittungen sowie die gemeinsame EXP mit Sternbank zu implementieren. Danach folgen Vorschau und verlustfreie Migration, Auswahloberfläche und der zentrale Kampfereignispfad. Bestehende Ressourcen, Ausrüstung, unbekannte Alt-IDs und Fortschritte bleiben erhalten. Bei nicht eindeutig zuordenbaren Daten bleibt die Umstellung gesperrt. Anschließend sind Treffer, Phasenwechsel, Bildraten, UI und Wiederholungs- beziehungsweise Neustartfälle im PvE-Pfad zu prüfen.

Reproduktion mit `python -B tools/champion_v2_decision.py --trials 300` und `python -B -m unittest tests.test_champion_v2_decision tests.test_champion_v2_final_review tests.test_champion_v2_revision tests.test_champion_v2_model`. Die [Wirtschaft V3](ECON_V3_FINAL.md) ist die verbindliche Einkommensgrundlage.

Die 27 relevanten Tests bestanden. Vor der Bearbeitung stimmten lokaler und entfernter Branchstand für Wirtschaft V3 bei `e31b204` überein.
