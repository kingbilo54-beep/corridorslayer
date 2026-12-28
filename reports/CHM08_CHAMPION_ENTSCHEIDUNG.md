# Champion-System V2 · Überarbeitete Entscheidungsvorlage

**Status** Konzept zur Freigabe. Die produktive Registry, Kampfwerte, Assets und Spielstände bleiben unverändert. Diese Revision ersetzt die vorherigen CHM-08-Werte, Seltenheiten, XP-Kurve und Zeitannahmen. Die [alte Simulation](CHM08_V2_SIMULATION.json) und der [vorherige Modellcode](../tools/champion_v2_model.py) bleiben als historische Vergleichsbasis erhalten. Die [neue Simulation](CHM08_V2_BALANCE_REVISION.json) ist eine mathematische Modellrechnung ohne PvE-Kampfrenderer.

## 1. Rollen und Mannschaft

Ein Kapitän und vier unterschiedliche Kampf-Champions sind maximal einsetzbar. Nur Lunara und Solaris dürfen Kapitän sein. Beide können alternativ Kampfplatz belegen. Kein Champion belegt gleichzeitig zwei Plätze oder einen Offiziersdienstposten. Leere Plätze gewähren keine Boni. Pro Champion ist genau eine aktive Fähigkeit auswählbar. Im Kampf gibt es höchstens fünf manuelle Champion-Tasten. Passive wirken unabhängig von der gewählten aktiven Fähigkeit, sobald sie durch Sterne freigeschaltet sind.

Es gibt keine eigenen Champion-HP und keine Respawns. Champions materialisieren sich beim Einsatz und verschwinden nach ihrer Sequenz. Treffer werden nach Aktivierungs-ID und Trefferindex einmal gezählt. Bei ungültigem Ziel, Phasenimmunität oder Kampfabbruch entfallen offene Treffer. Transformation löscht laufende Treffer und Buff-Auslöser. Die Abklingzeit beginnt nach der Körperanimation. Ein abgebrochener Einsatz verbraucht seine volle Abklingzeit. Effekte lösen keine weiteren Champion-Aktivierungen aus.

| Champion | Alt | Neu | Rolle und aktive Auswahl |
| --- | --- | --- | --- |
| Ingenieur | R | R | Feldreparatur, begrenzte Hüllenheilung |
| Lyra | E | E | Ziel-Overlay, zeitweilig mehr Hauptwaffen-Krit |
| Nova | E | E | Plasmastoß, gezielter Einzelziel- und Modultreffer |
| Kuroi | R | L | Klingenfolge, isolierte Ziele und Anschluss-Salve |
| Lunara | L | L | Mondsichel, Eklipse, Mondfall. Defensives Kommando |
| Solaris | L | L | Sonnenurteil, Göttliche Strahlung, Himmelsarsenal. Offensives Kommando |

Nur Lunara und Solaris erhalten auf dem Kapitänsplatz besondere Boni. Alle sechs Identitäten bleiben im Katalog. Historische Drohnen, unbekannte IDs und belegte Altboni bleiben bei einer späteren Migration erhalten. Alt- und V2-Statboni dürfen nie doppelt wirken.

## 2. Kapitäne und Individualwerte

**Lunara** erhöht die maximale Schiffshülle um 12 % nach den übrigen Hüllenboni. Gegen normale Gegner verlangsamt der erste gültige direkte Hauptwaffen- oder Drohnentreffer alle 10 s ein Ziel um 25 % für 3 s. Gegen Bosse ersetzt ein Schutzimpuls die Verlangsamung. Der erste positive direkte HP-Schaden eines Bossangriffs je 20 s wird nach bestehendem Schutz um 20 % reduziert, höchstens um 4 % der maximalen Hülle. Schäden über Zeit lösen ihn nicht aus. Bei 1.120 Maximalhülle und 80 eingehendem Schaden nach Schutz verhindert ein Impuls 16 HP. Drei passende Treffer in 60 s verhindern höchstens 48 HP. Keine Unverwundbarkeit und keine Stapelung mit Lunaras eigenem Slow.

**Solaris** erhöht ausschließlich direkten Hauptwaffenschaden nach dessen bisheriger Bonusauflösung einmal um Faktor 1,12. Alle 10 s ist eine Hauptsalve um weitere 25 Prozentpunkte direkten Salvenbonus verstärkt. Der Impuls startet nach 10 s, speichert bei Feuerpause keine Ladungen und wirkt einmal pro Salven-ID. Kurois 15 % und Solaris' 25 % addieren sich für dieselbe Salve zu 40 %, sie erzeugen keine zweite Salve. Bei zwei gleich großen Salven/s beträgt die ideale Dauerwirkung 1,12 × (1 + 0,25/20) = 1,134, also rund 13,4 % mehr direkten Hauptwaffenschaden. Drohnen, Fähigkeiten, Flächen- und Zusatzschaden erhalten diesen Kapitänsfaktor nicht.

| Kapitän | Bisheriger Entwurf | Neuer Vorschlag |
| --- | --- | --- |
| Lunara | +6 % Hülle, 15 % Slow für 2 s / 12 s, kein Boss-Schutz | +12 % Hülle, 25 % Slow für 3 s / 10 s, begrenzter Boss-Schutz |
| Solaris | +6 Prozentpunkte im Hauptwaffenpool, +12 % eine Salve / 12 s | ×1,12 direkter Hauptschaden, +25 % eine Salve / 10 s |

Der erhöhte Hüllenwert ist keine sofortige Vollheilung. Beim Wechsel außerhalb des Kampfes bleibt das Hüllenverhältnis erhalten. Lunara hilft gegen Druck und schwere einzelne Bossangriffe. Solaris hilft beim direkten Feuer. Die Wahl hängt von Ziel und Waffenanteil ab. Die angegebenen Werte sind noch nicht in einem echten V2-PvE-Kampf getestet.

## 3. Sterne, Level und Fähigkeiten

| Sterne | Levelgrenze | Gesamtkosten an Shards | Freischaltung |
| ---: | ---: | ---: | --- |
| 0 | 40 | 30 | Fusion, Grundfähigkeit |
| 1 | 50 | 60 | individuelle Passive |
| 2 | 60 | 90 | zweite Fähigkeit für Lunara/Solaris, sonst Stärkung |
| 3 | 70 | 120 | Stärkung der gewählten Fähigkeit |
| 4 | 75 | 150 | dritte Fähigkeit für Lunara/Solaris, sonst Stärkung |
| 5 | 80 | 180 | letzte Stärkung, alle Fähigkeiten verfügbar |

Eine Fusion und jeder der fünf Sterne kosten je 30 individuelle Shards. Vollständiger Champion und Duplikat entsprechen jeweils 30 Shards dieses Champions. Es gibt keine doppelte Gutschrift. Sternkosten und Levelgrenzen bleiben gegenüber dem ersten Entwurf unverändert. Ein Champion hat keine fünf gleichzeitig nutzbaren aktiven Fähigkeiten.

B bezeichnet den normalen Kanonenbasiswert vor Hülle, Spielerlevel, Nexus, Kapitän, Krit und Zielabwehr. Direkter Fähigkeitsschaden ist B × Koeffizient × (1 + 0,006 × (L−1)) × (1 + 0,08 × Sterne). Auf Level 80 mit fünf Sternen ergibt das 2,0636 × den Koeffizienten. Zielabwehr wird einmal im zentralen Schadenspfad angewendet. Krit, Sprengspitze und Durchschlag der Hauptwaffe wirken nicht auf diese Treffer.

| Champion | Grundfähigkeit und Abklingzeit nach Cast | Passive ab Stern 1 | Entwicklung |
| --- | --- | --- | --- |
| Ingenieur | Feldreparatur, 8 % Maximalhülle, 28 s | 2 % Nachheilung über 2 s nach erfolgreicher Heilung, 20 s interne Sperre | Grundheilung × (1+0,002×(L−1)) × (1+0,08×Sterne), gesamte Heilung höchstens 16 % je Einsatz |
| Lyra | Ziel-Overlay, 6 s, +8 bis +18 Krit-Prozentpunkte, 24 s | +5 Krit-Prozentpunkte gegen fokussiertes Ziel | +2 Prozentpunkte je Stern auf das Overlay, nur Hauptwaffe bis zum bestehenden Krit-Limit |
| Nova | Plasmastoß, 3 B auf ein Ziel, 18 s | Eigener Treffer ×1,10 gegen zerstörbare Bossmodule | Alle Schadensanteile × (1+0,08×Sterne) zusätzlich zum Level-Faktor |
| Kuroi | Klingenfolge, 3 × 0,55 B und 1,35 B Abschluss, 18 s | Vier Kontakte auf dasselbe Ziel geben der nächsten Hauptsalve +15 % innerhalb 3 s | Isolierter Abschluss ×1,65, wenn kein weiterer Gegner im Radius 120 steht. Sonst 3 B gesamt. Stern- und Level-Faktor wie Nova |
| Lunara | Mondsichel, 3 × 0,6 B auf ein Ziel, 16 s | Erster eigener Treffer verlangsamt normale Gegner 10 % für 1 s, 10 s interne Sperre | Stern 2 Eklipse, Stern 4 Mondfall. Alle Schadensanteile wachsen mit Sternen und Level |
| Solaris | Sonnenurteil, 2,8 B je Ziel bis zu drei, Radius 100, 24 s | Eigene Flächenfähigkeit ×1,10 je Ziel bei mindestens zwei getroffenen Zielen | Stern 2 Göttliche Strahlung, Stern 4 Himmelsarsenal. Alle Schadensanteile wachsen mit Sternen und Level |

Ingenieurs Heilung wird nur auf fehlende Hülle angewendet und belebt nicht wieder. Die Nachheilung entfällt bei aktiver interner Sperre. Lyra verlängert gegenüber dem Entwurf 4 auf 6 s. Bei 2 s Cast und 24 s CD sind das maximal 6/26 = 23,1 % Uptime. Auf fünf Sternen ergeben sich ideal +18 × 6/26 + 5 = 9,15 Krit-Prozentpunkte im Mittel gegen das fokussierte Ziel. Die vorhandene Krit-Obergrenze bleibt wirksam.

| Spätere Fähigkeit | Wirkung | Vorteil gegenüber Grundfähigkeit |
| --- | --- | --- |
| Eklipse | 1,4 B bis drei Ziele im Radius 90, 20 % Slow 1,5 s gegen normale Gegner, 22 s CD | Kontrolle und drei Ziele, 0,120 B/s je Ziel bei maximalem Ausbau |
| Mondfall | Vier Einschläge à 1,15 B, maximal zwei je Ziel und zwei Ziele, Radius 85, 20 s CD | 2,3 B je Ziel und 0,216 B/s bei dauerhaftem Kontakt. Mondsichel erreicht 0,206 B/s mit kürzerem Zyklus |
| Göttliche Strahlung | Drei Kontakte à 1,0 B auf ein Ziel, 20 s CD | 0,281 B/s bei freier Strahllinie. Sonnenurteil erreicht 0,222 B/s auf ein Ziel |
| Himmelsarsenal | Sechs Speere à 1,0 B, maximal zwei je Ziel und drei Ziele, Radius 80, 24 s CD, gegen Bossmodule ×1,60 | 0,254 B/s je Modul bei zwei Treffern. Einzelziel außerhalb von Modulen schwächer als Strahl, verteilt aber über mehrere Ziele |

Alle Angaben in B/s sind ideale Level-80-/Fünf-Sterne-Zyklen mit Cast plus CD, vor Zielabwehr. Sonnenurteil erreicht bei drei Zielen einschließlich Passiv 0,733 B/s zusammen. Himmelsarsenal erreicht bei drei normalen Zielen 0,524 B/s zusammen und bei drei Modulen 0,838 B/s. Mehrere Module und die Hülle desselben Bosses werden je Treffer nicht doppelt getroffen. Verfehlte Kontakte reduzieren die realen Werte.

Kurois Klingenfolge erreicht bei isoliertem Ziel 0,304 B/s, ohne Isolation 0,235 B/s. Novas Plasmastoß erreicht mit Modulbonus 0,296 B/s. Der Anschlussbonus von 15 % auf eine einzelne Hauptsalve ist bei zwei Salven/s und etwa 26,33 s Zyklus maximal rund 0,285 % der Hauptsalvenleistung. Kuroi gewinnt vor allem durch Einzelziel-Burst und gezielte Isolation, nicht durch dauerhafte globale Boni.
## 4. Animation und Freigabe

Die [Metadaten](../champions/runtime_v1/manifest.json) liefern tatsächliche Bildzahl und FPS. Die folgenden Zeiten sind aus Frames/FPS der vorhandenen Körperclips abgeleitet. Effekte können parallel laufen und verlängern die Körpersequenz nicht automatisch. Vor produktiver Umsetzung sind Kontaktmarken und Übergänge visuell abzunehmen.

| Champion | Körperclips und geplante Dauer | Kontakt und Grenzen |
| --- | --- | --- |
| Ingenieur | ability 32/16 = 2 s | Heilung am Ende, Nachheilung über 2 s |
| Lyra | ability 32/16 = 2 s | Overlay ab 2 s, 6 s Dauer |
| Nova | ascend 24/16 + airborne_attack 32/16 + descend 24/16 = 5 s | Projektil und Einschlag separat, Kontakt erst bei gültiger Kollision |
| Kuroi | ascend 1,5 s, dash_forward 1 s, attack_combo 2 s, finishing_strike 32/24 s, dash_return 1 s, descend 1,5 s | Summe 8,33 s. Drei Kontakte im Combo-Clip, Abschluss im Finisher. Isolation am Abschluss prüfen |
| Lunara | lunar_crescent_cast, eclipse_cast, moonfall_cast je 32/16 = 2 s | Projektile und Einschläge aus den jeweiligen Clips, Flugzeit getrennt |
| Solaris | solar_judgment_cast, divine_radiance_cast, heavens_arsenal_cast je 32/16 = 2 s | Strahl, Speere und Einschlag separat, Ziele je Kontakt erneut prüfen |

Die folgenden Ereignismarken sind Vorschläge innerhalb der vorhandenen Clipdauer. Sekunden zählen ab Aktivierung. Sie benötigen bei der Umsetzung eine Sichtprüfung der konkreten Pose. Projektiltreffer entstehen erst bei Kollision, auch wenn der Körpercast bereits beendet ist.

| Fähigkeit | Vorgeschlagene Ereignismarken |
| --- | --- |
| Feldreparatur / Ziel-Overlay | Wirkung bei 2,0 s. Reparatur-Nachlauf separat über 2 s, Overlay 6 s ab Wirkung |
| Plasmastoß | Nova hebt bis 1,5 s ab, feuert bei 2,5625 s, beendet den Angriff bei 3,5 s und landet bis 5 s. Trefferzeit folgt dem Projektilflug |
| Klingenfolge | Aufstieg 0–1,5 s, Dash 1,5–2,5 s, Combo 2,5–4,5 s mit Kontakten bei 2,75 / 3,5 / 4,25 s, Finisher 4,5–5,833 s mit Kontakt bei 5,4 s, Rückkehr und Landung bis 8,333 s |
| Mondsichel | Cast 0–2 s, drei Freigaben bei 0,75 / 1,15 / 1,55 s, je ein gültiger Projektilkontakt |
| Eklipse | Cast 0–2 s, Kugel bei 1,5 s, Implosion am gültigen Ziel nach Flugzeit. Slow nur auf normale Ziele |
| Mondfall | Cast 0–2 s, Kreis ab 1,25 s, Einschläge ab 2 s mit 0,25 s Abstand und Zielbegrenzung |
| Sonnenurteil | Cast 0–2 s, Freigabe bei 1,5 s, Einschlag nach Flugzeit |
| Göttliche Strahlung | Cast 0–2 s, Kontakte bei 1,25 / 1,5 / 1,75 s nur bei gültiger Strahllinie |
| Himmelsarsenal | Cast 0–2 s, Freigaben ab 1 s im Abstand 0,15 s, Schaden erst am jeweiligen Einschlag |

Jede Fähigkeit benötigt eine eigene Aktivierungs-ID und je Kontakt einen Index. Lunaras passiver Slow und ihr Kapitäns-Slow stapeln sich nicht. Es gilt jeweils die stärkere Wirkung. Gegen Bosse wirken beide Slows nicht. Die zugrunde liegenden Effektclips bleiben unverändert. Angriffsreichweite und Zielwahl sind für jede Fähigkeit explizit zu prüfen. Der Cooldown läuft nach Ende der Körpersequenz. Bei Nova und Kuroi ist die gesamte Sequenz länger als im früheren Entwurf. Die Modellrechnung berücksichtigt diese Zeit. Bei Kuroi darf die Rückkehr keinen zusätzlichen Treffer erzeugen.

## 5. Beschwörung und individuelle Shards

Einzelbeschwörung 4 Cores, zehn Beschwörungen 36. Ein vollständiger Treffer entspricht 30 Shards. Der feste 70. Zug ersetzt die normale Ziehung durch einen legendären Champion oder 30 individuelle legendäre Shards, je zur Hälfte. Die drei legendären Identitäten sind gleich wahrscheinlich. Der Zähler wird durch natürliche Treffer nicht zurückgesetzt. Die Garantie gilt für irgendeinen legendären Champion.

| Ergebnis | Bisher | Neu |
| --- | ---: | ---: |
| Vollständig selten | 24 % für 2 Identitäten | 2,5 % für Ingenieur |
| Vollständig episch | 5 % für 2 Identitäten | 5 % für 2 Identitäten |
| Vollständig legendär | 1 % für 2 Identitäten | 1 % für 3 Identitäten |
| Individuelle Shards | 40 %, je 10, gleichverteilt | 30 %, je 1, nach Seltenheit |
| EXP-Item | 30 %, 250 XP | 61,5 %, 80 XP |

Neue Shard-Chance je konkretem Champion ist 18 % für Ingenieur, 5 % für jeden epischen und 0,667 % für jeden legendären Champion. Die Summe ist 30 %. Der garantierte Zug kommt zusätzlich als Sonderfall anstelle des normalen Wurfs. Die hohe EXP-Item-Häufigkeit ist eine Folge der kleinen einzelnen Shard-Pakete und muss in der UI sichtbar sein.

Für eine gezielte Auswahl vor einer Mission wird zusätzlich eine individuelle Shard-Chance je siegreicher Mission vorgeschlagen. Nur ein Champion ist fokussiert. Die Chance gilt für dessen Seltenheit, unabhängig von Beschwörung und Level. Bei Wahlwechsel ändern sich bereits erworbene Shards nicht.

| Seltenheit | Missionsdrop | Inhalt | Erwartung bei 20 Siegen |
| --- | ---: | ---: | ---: |
| R | 6 % | 1 Shard | 1,2 Shards |
| E | 3,5 % | 1 Shard | 0,7 Shards |
| L | 1,95 % | 6 Shards | 2,34 Shards |

Die seltenen größeren Pakete für L erhöhen den Ertrag pro Treffer. Das ist bewusst ein Ausgleich für die drei legendären Identitäten und die niedrige Volltrefferchance. Ohne diesen gezielten Missionspfad reicht die reine Beschwörungsökonomie für die gewünschten Zeitkorridore nicht zuverlässig aus. Ein Fokus pro Profil, kein Anspruch auf sechs gleichzeitig fokussierte Drops.

## 6. EXP-Kurve

Vorgeschlagen wird ein gemeinsamer, nicht verbrauchbarer Kampagnen-EXP-Fortschritt für alle sechs Identitäten. Dadurch müssen später erworbene Champions die Kampagne nicht erneut allein für XP wiederholen. Sterne und individuelle EXP-Items bleiben getrennt. Das ersetzt den früheren Vorschlag von XP ausschließlich auf ausgerüsteten Plätzen. Bei der späteren Umsetzung muss jeder erfolgreiche Missionsabschluss genau einmal zählen. XP über einem Sternlimit bleiben erhalten. Ein EXP-Item gibt 80 zusätzliche XP an genau einen gewählten Champion.

Missions-XP sind 80 + 12 × (Sektor−1) + 4 × (Stufe−1). Stufe 15 erhält Faktor 1,5 mit Abrundung. Wiederholung erhält danach Faktor 0,5 mit Abrundung. Die XP-Schwellen sind kumulativ. Zwischen zwei Tabellenankern wird die Gesamt-XP linear über die Level interpoliert und auf ganze XP gerundet. Die Kosten eines Levels sind die Differenz der benachbarten Schwellen. Die vollständige Liste aller 80 Schwellen steht in der Simulationsdatei.

| Zieltag bei 60 min/Tag | Ziellevel | Gesamt-XP |
| ---: | ---: | ---: |

| Zieltag bei 60 min/Tag | Ziellevel | Gesamt-XP |
| ---: | ---: | ---: |
| 1 | 10 | 2.243 |
| 3 | 20 | 8.032 |
| 7 | 30 | 23.251 |
| 10 | 40 | 38.219 |
| 14 | 50 | 53.865 |
| 18 | 60 | 66.084 |
| 23 | 70 | 81.357 |
| 26 | 75 | 90.521 |
| 30 | 80 | 102.740 |

Die alte Formel 60 + 8 × (L−1) + floor((L−1)²/5) je Level kostete insgesamt 61.604 XP bis 80. Die neue Tabelle ersetzt sie. Kalibriert wurde mit 20 erfolgreichen Missionen je 60 Minuten, 20 für Beschwörungen verfügbaren Cores täglich und gleicher Aufteilung der 80-XP-Items auf fünf Plätze. Das sind Modellannahmen und keine gemessenen garantierten Tageserträge. Die Missionsfolge läuft einmal durch 225 Stufen und wiederholt danach S15/14 mit 150 XP. Die fünf Plätze erhalten gemeinsame Missions-XP, Items werden einzeln zugewiesen. Bei anderen Siegraten oder Item-Entscheidungen verschieben sich die Tage. Es gibt keine Tagesgrenze, Login-Serie oder Wartezeit. Die Levelziele setzen die jeweils erforderlichen Sterne voraus.

## 7. Wirtschaft und Zeitmodell

Die Sternkosten bleiben 30 Shards für die Fusion und je 30 für fünf Sterne. Vollständige Duplikate ergeben 30 Shards. Die Zielauswahl für Missionsshards ist ein neuer Vorschlag. Sie gilt für genau einen gewählten Champion und lässt sich auch vor seiner Fusion setzen. Das Modell nimmt an, dass die Auswahl während des gesamten Verlaufs auf derselben Identität liegt. Andere Champions erhalten weiterhin ihre normalen Beschwörungsergebnisse. Ein Fokuswechsel behält bereits verdiente Shards.

Die drei neuen individuellen legendären Volltreffer ergeben zusammen 1 %, die zwei epischen 5 %. Durch die feste Garantie ist die effektive Häufigkeit legendärer Ereignisse (69 × 0,01 + 1)/70 = 2,414 % einschließlich der garantierten Shard-Pakete. Garantierte Ereignisse werden deshalb getrennt von der normalen Dropchance ausgewiesen.

Im Mittel je normalem Zug erhält ein bestimmter R-Champion 0,025 × 30 + 0,18 = 0,93 Shards, ein bestimmter E-Champion 0,025 × 30 + 0,05 = 0,80 und ein bestimmter L-Champion 0,003333 × 30 + 0,006667 = 0,106667. Der garantierte Zug liefert einer bestimmten legendären Identität im Mittel 10 Shards. Über 70 Züge sind das für L rund 0,248 Shards je Zug. Die gezielte Missionschance ergänzt bei 20 Siegen täglich im Mittel 1,20 R-, 0,70 E- oder 2,34 L-Shards. Ohne gezielten Pfad ist die legendäre Entwicklung bei knappen Cores deutlich langsamer.

Zehnerpakete kosten 36 Cores. Das Modell spart Restcores und kauft nur ganze Pakete. Die verfügbaren Beschwörungsbudgets von 20, 100 und 200 Cores pro Tag sind Szenarien **nach** konkurrierenden Ausgaben. Sie sind keine zugesagten Einnahmen. Die historische [Progressionsmessung](../artifacts/progression_targets/) erfasste bei 60 Minuten täglich je nach Strategie und Seed bereits vor Ausgaben am ersten Tag 94–198 Cores, Median 172. Das ist eine frühere automatisierte Modellreihe. Am siebten Tag waren nur noch 11 der 15 Läufe in der Auswertung, weil die übrigen bereits beendet waren. Diese Werte dürfen nicht als dauerhaft frei verfügbare Beschwörungsbudgets gelten.

Die aktive Kernvergabe im bestehenden PvE-Pfad ist in [pve_system.py](../pve_system.py) nachvollziehbar. Pro gebuchtem Abschuss gelten bei Erstabschlüssen 30 % und bei Wiederholungen 10 %, auf Stufen 5 und 10 25 % und auf Stufe 15 ein garantierter Core. Ein unabhängiger Bonuswurf nutzt die wirksame Core-Chance, unter anderem aus Radar und Nexus. Spielerlevelaufstiege geben zusätzlich je einen Core. Quests, Meilensteine, Expeditionen und begrenztes Idle-Einkommen ergänzen die Einnahmen. Die Modellbudgets sind Nettowerte für die Beschwörung und setzen keine feste Anzahl Gegner pro Mission voraus.

Die vorhandenen Innenraumränge benötigen zusammen 383 Cores, der Hangar weitere 92. Forschung und einmalige Herstellung aller verfügbaren Rezepte benötigen 112 + 45 = 157 Cores, einschließlich der später freizugebenden Projekte. Damit entstehen 632 Cores vor Schiffskäufen, Reparaturzellen und weiteren Herstellungswünschen. Die Rumpffreischaltungen benötigen zusammen 14 Cores. Nexus-V2-Skills verwenden SP, ein Reset kostet 24 + 3 × investierte SP Cores. Der tatsächliche Bedarf hängt von den gewählten Räumen, Rezepten und Resets ab. Die Simulation zieht keine konkreten Raumkäufe ab und modelliert diese Konkurrenz über das verfügbare Budget. Zusätzliche Ausgaben, fehlende Kaufmittel oder eine andere Priorisierung können die Zeiten verlängern. R8 nach sieben und R10 nach vierzehn Tagen bleiben unveränderte Schiffsziele. Diese Champion-Rechnung validiert die beiden Schiffsziele nicht erneut.

## 8. Modellvergleich

Die Tabellen zeigen Tage ab einem neuen Profil für **eine** fokussierte Identität. Je Zelle stehen Mittelwert und Median mit P10–P90. Es wurden drei Seeds mit je 1.000 unabhängigen Verläufen pro Szenario verwendet. Die Zahl der Siege schwankt gleichverteilt zwischen 16 und 24 pro Tag. Erstabschluss-XP folgen der Kampagnenreihenfolge, danach folgen Wiederholungen. Die Berechnung wurde mit Python 3.14.6 ausgeführt. Andere Python-Versionen können wegen der Binomial-Zufallsfunktion andere Einzelstichproben erzeugen. Die Modellrechnung verwendet keine echten Spielstände und keinen PvE-Kampfrenderer. Sie nimmt erfolgreiche Missionen an und misst keine Siegquote oder tatsächliche Spielzeit.

### Vorher und nachher bei 20 verfügbaren Cores pro Tag

Tage als Mittelwert · Median [P10–P90]. Die alte Zuordnung folgt der damaligen Seltenheit. Kuroi wechselt von R zu L. Die Tabellen vergleichen deshalb Seltenheitsklassen, keine unveränderte Identität. Die alte Spalte erfasst nur Shards, die letzte neue Spalte zusätzlich Level 80. Die alten XP-Regeln und die neue Kampagnen-XP sind nicht als identischer Zeitpfad zu interpretieren.

| Klasse | Erste Fusion alt | Erste Fusion neu | 5 Sterne alt | 5 Sterne neu | Neu: Level 80 und 5 Sterne |
| --- | ---: | ---: | ---: | ---: | ---: |
| R | 2,69 · 2 [2–4] | 7,37 · 6 [2–13] | 9,20 · 9 [6–13] | 31,34 · 30 [20–44] | 34,79 · 31 [30–44] |
| E | 5,63 · 6 [2–9] | 8,26 · 6 [2–18] | 25,00 · 24 [17–35] | 38,65 · 36 [24–58] | 40,38 · 36 [30–58] |
| L | 8,01 · 8 [4–13] | 11,23 · 11 [5–18] | 34,27 · 33 [26–45] | 51,66 · 51 [37–69] | 51,79 · 51 [37–69] |


Die Zielkorridore für die Gesamtentwicklung liegen bei 30–35 Tagen für R, 35–45 für E und 45–60 für L. Im 20-Core-Szenario liegen die Mittelwerte darin. Die Streuung ist erheblich. Die Sterne bestimmen den Median weitgehend bei E und L. Bei R trägt auch Level 80 bei.

### Budget- und Kampagnensensitivität

| Freie Cores/Tag | R vollständig | E vollständig | L vollständig |
| ---: | ---: | ---: | ---: |
| 20 | 34,79 · 31 [30–44] | 40,38 · 36 [30–58] | 51,79 · 51 [37–69] |
| 100 | 28,55 · 29 [28–29] | 28,55 · 29 [28–29] | 29,21 · 29 [28–31] |
| 200 | 26,43 · 26 [26–27] | 26,44 · 26 [26–27] | 26,41 · 26 [26–27] |


Bei hohen freien Budgets wird das Zeitband unterschritten. Bei 100 Cores erreichen R, E und L fünf Sterne im Mittel nach 7,80 / 9,20 / 21,57 Tagen, bei 200 nach 4,21 / 4,91 / 12,64 Tagen. Dann begrenzt meist EXP die Gesamtzeit und die gewünschte langfristige Sternbegrenzung entfällt. Diese Werte zeigen einen Zielkonflikt zwischen frei verfügbaren Cores und den Zeitbändern. Die Vorschau enthält keine künstliche Zeit- oder Tagesgrenze.

Bei 100 freien Cores und nur 10 Siegen pro Stunde beträgt die Gesamtzeit im Mittel für R / E / L 52,34 / 52,31 / 52,34 Tage. Bei 50 Siegen sind es 12,33 / 12,55 / 15,92 Tage. Die Ziele sind daher Richtwerte für ein bestimmtes Spieltempo. Ohne investierte Cores erreicht E innerhalb des 180-Tage-Horizonts in keinem der 3.000 Läufe fünf Sterne. Die JSON-Datei kennzeichnet solche zensierten Verläufe.

### Fähigkeiten im rechnerischen Vergleich

Die folgenden Werte verwenden Level 80, fünf Sterne, vollständigen Kontakt und die Cast-Zeiten aus Abschnitt 4. B/s bezeichnet Basis-Kanonenschaden pro Sekunde vor Abwehr. Die Rechnung teilt den Schaden durch Cast plus Cooldown. Sie misst keinen tatsächlichen PvE-Schaden.

| Vergleich | Bisher | Neu |
| --- | ---: | ---: |
| Kuroi Einzelziel isoliert | 0,235 B/s | 0,304 B/s |
| Kuroi ohne Isolation | 0,235 B/s | 0,235 B/s |
| Nova gegen Modul | 0,341 B/s | 0,296 B/s |
| Lyra, ideale Krit-Prozentpunkte im Mittel gegen Fokus | 7,88 | 9,15 |
| Lunara, Boss-Schutz im Beispiel mit drei Treffern | 0 HP | 48 HP |
| Solaris, idealer Faktor für direkten Hauptwaffenschaden | 1,065 | 1,134 |

Bei Lyra sind 5 passive Prozentpunkte und das aktive Fenster eingerechnet. Die alte Solaris-Zahl verwendet zwei Salven pro Sekunde und den alten additiven Bonus ohne weitere Bonussumme. Die neue Zahl setzt ebenfalls zwei Salven pro Sekunde voraus. Tatsächlicher Nutzen hängt von Trefferquote, Phasen, Verfügbarkeit und vorhandenen Schutzmechaniken ab. Die angegebenen Fähigkeiten sind Konzeptwerte. Novas längere Sequenz reduziert den idealen Modul-Dauerschaden um rund 13 %. Die höhere Trefferzahl von Kuroi hilft nur bei vollständig ausgeführter Kombo. Der isolierte Vorteil entfällt bei benachbarten Gegnern.

## 9. Wechselwirkungen und Grenzen

| System | Vorgeschlagene Regel |
| --- | --- |
| Arsenal | Nur Hauptwaffe und ausdrücklich markierte Salven erhalten Lyras, Kurois und Solaris' Boni. Sprengspitze und Durchschlag lösen keine Champion-Fähigkeiten aus |
| Drohnenkommando und Hangar | Drohnen bleiben eigene Quellen. Lunara kann auf einen direkten Drohnentreffer reagieren. Keine zweite Drohnenschadensskalierung |
| Bastion und Überleben | Ingenieur nutzt den zentralen Heilpfad, nur fehlende Hülle zählt. Lunara prüft Boss-Schutz nach bestehenden Schutzmechanismen |
| Kommandant | Als Vorschlag nur Grund-Cooldown mit Faktor mindestens 0,75 verkürzen. Cast bleibt unverändert. Kein zweiter Schadensfaktor |
| Logistik | Keine Shards oder Beschwörungen aus wiederholten Logistik-Auslösern |
| Waffen, Munition und Zusatzgeräte | Keine Übernahme von Krit, Durchschlag oder Flächeneffekten auf Champion-Treffer |
| Reaktor und Verteidigung | Energie und Schutz werden im jeweiligen zentralen Pfad genau einmal berücksichtigt |
| Kommandozentrale und Mannschaft | Eigene Ressourcen und Sperren bleiben erhalten. Ein eingesetzter Offizier kann nicht gleichzeitig kämpfen |
| Forschung und Expeditionen | Forschung öffnet Ausrüstung. Weitere Modi benötigen eigene begrenzte Belohnungsregeln |

## 10. Oberfläche und späterer Übergang

Die Sammlung zeigt Porträt, Besitz, Sterne, Level, XP und Shards. Die Teamansicht kennzeichnet Kapitän, vier Kampfplätze und Offizierskonflikte. Pro Champion ist eine aktive Fähigkeit auswählbar. Vorschau und Bestätigung zeigen Kosten und freigeschaltete Fähigkeiten. Die Beschwörung zeigt Basisraten, Seltenheitsverteilung, Paketpreis und Garantiezähler. Im Kampf bleiben höchstens fünf kompakte Champion-Tasten sichtbar. Touch-Ziele sollen mindestens 44 logische Pixel groß sein.

Eine spätere Migration benötigt eine Vorschau und Sicherung von Besitz, XP, Ausrüstung, Offiziersdiensten, historischen Einheiten, Ressourcen und Garantiezähler. Unbekannte IDs und nicht eindeutig umrechenbare XP bleiben erhalten und blockieren die automatische Umstellung. Alte Sammlungsboni dürfen höchstens einmal wirken. V2 ersetzt den alten Statpfad atomar. Eine Quittung verhindert eine zweite Gutschrift. Die Umrechnung vorhandener XP und die Zuordnung historischer Figuren sind noch freizugeben.

## 11. Entscheidung und offene Prüfungen

Die neue Seltenheitsverteilung, Sternfreischaltung und die XP-Kurve stehen zur Entscheidung. Der 20-Core-Fall trifft die Zeitziele rechnerisch. Die verfügbaren historischen Wirtschaftsreihen belegen kein dauerhaftes Budget von 20 Cores. Vor der Freigabe müssen reale Ausgaben und die gewünschte Freiheit beim Beschwören geklärt werden. Bei hohen freien Budgets sind die Sternziele deutlich früher erreichbar. Eine Begrenzung von Volltreffern, eine andere Duplikatverwertung oder zusätzliche aktive Sternziele wären eigenständige Designentscheidungen. Sie sind hier nicht eingerechnet.

Der fokussierte Missionsdrop und die gemeinsame Kampagnen-EXP sind neue Konzeptvorschläge. Ihre tatsächliche Bedienung, die Angriffsanker, alle Effekte bei Phasenwechseln und der Schutz bei hohen Schadensraten benötigen nach einer Implementierungsfreigabe echte PvE- und Sichttests. Die Animationen wurden nur anhand vorhandener Metadaten zeitlich bewertet. Es wurden keine Assets oder Spielstände verändert.

Reproduktion mit python -B -m tools.champion_v2_revision --trials 1000 --output reports/CHM08_V2_BALANCE_REVISION.json und python -B -m unittest tests.test_champion_v2_revision tests.test_champion_v2_model.

**Prüfung** Die Champion-Testauswahl bestand mit 37 Tests in einem isolierten Datenverzeichnis. Eine bestehende DeprecationWarning in animated_gif.py blieb sichtbar. Die neuen V2-Werte wurden ausschließlich im Modell geprüft.
