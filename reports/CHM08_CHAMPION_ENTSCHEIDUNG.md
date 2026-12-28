# Champion-System V2 · Entscheidungsvorlage

**Status** Konzept zur Freigabe. Die produktive Registry, Kämpfe, Assets und Spielstände bleiben unverändert. Dieses Dokument ersetzt die Werte- und Poolvorschläge der früheren CHM-08-Vorlage sowie die darauf bezogenen Sandbox-Annahmen. Historische Nachweise CHM-01 bis CHM-10 beschreiben weiterhin den damaligen Stand. Eine produktive Umsetzung erfordert eine gesonderte Freigabe.

## 1. Bestand und Übergang

Die [Registry](../champions/registry.json) enthält Ingenieur, Lyra und Nova. [Katalog](../champions/catalog.json) und [Asset-Manifest](../champions/runtime_v1/manifest.json) enthalten sechs Identitäten. Kuroi, Lunara und Solaris sind bisher Vorschauen. [Beschwörung](../summon_system.py) und [RPG-Konfiguration](../rpg_config.py) verwenden drei Kampfplätze, 4/34 Cores, 60/27/10/3 % für C/R/E/L, zusätzliche Garantien bei 20/60 und einen gemischten Pool mit zwölf historischen Einheiten. Duplikate geben bisher 25 Champion-XP. Die alte Kurve endet bei Level 20. Ausgerüstete Schadensboni addieren sich, Ratenfaktoren multiplizieren sich, HP erhöhen die Schiffshülle. Einmaliger Sammlungsbesitz kann Drohnenschaden erhöhen. Dies kann große Dauerboni erzeugen.

Die Sammlung und Beschwörung nutzen Master und Porträts; der Kampf zeigt die drei aktiven Champions über Ereignisanimationen. Die übrigen Pakete sind für Vorschauen nutzbar. [Bestand](CHM01_BESTAND.md), [Animationen](CHM06_KAMPFANIMATIONEN.md), [Oberflächen](CHM07_OBERFLAECHEN.md) und [Gesamtprüfung](CHM09_GESAMTPRUEFUNG.md) enthalten die bisherigen Prüfungen. Die alte Vorschau ist keine Freigabe der folgenden Werte.

| Identität | Seltenheit im Vorschlag | Aufgabe | Aktive Auswahl |
| --- | --- | --- | --- |
| Ingenieur | R | Hüllenreparatur | Feldreparatur |
| Lyra | E | gezieltes Hauptwaffenfenster | Ziel-Overlay |
| Nova | E | schwerer Einzelziel- und Modultreffer | Plasmastoß |
| Kuroi | R | schnelle Einzelzielfolge mit Salvenanschluss | Klingenfolge |
| Lunara | L | Kontrolle, Flächenwahl, defensives Kommando | Mondsichel, Eklipse, Mondfall |
| Solaris | L | Flächendruck und offensives Kommando | Sonnenurteil, Göttliche Strahlung, Himmelsarsenal |

Nur diese sechs Identitäten werden neu gezogen. Historische Einheiten, unbekannte IDs und bisherige Sammlungsrechte bleiben separat erhalten. Bestehende Belohnungen, Cores und Ausrüstung werden nicht gekürzt. Die historische Sammlung darf nach einer späteren Migration ihre belegten Altboni höchstens einmal erhalten; für neue V2-Figuren entstehen keine zusätzlichen globalen Sammlungsboni. Alt- und V2-Statboni dürfen nie gleichzeitig angewendet werden.

## 2. Mannschaft und Kampfregeln

Maximal ein Kapitän und vier unterschiedliche Kampf-Champions. Nur Lunara oder Solaris dürfen Kapitän sein. Beide dürfen alternativ Kampfplatz belegen, jedoch nie gleichzeitig auf zwei Plätzen stehen. Ein leerer Platz erzeugt keinen Ersatzbonus. Ein Offizier auf Dienstposten bleibt für Kampfplätze gesperrt. Die Auswahl erfolgt außerhalb des Kampfes. Jeder eingesetzte Champion hat genau eine gewählte aktive Fähigkeit und seine eigene passive Fähigkeit. Es gibt höchstens fünf manuelle Kampftasten. Leere oder gesperrte Plätze belegen keine Taste.

Es gibt keine eigenen Champion-HP, kein Sterben und keinen Respawn. Der Kapitän gewährt nur seinen definierten permanenten Bonus und seinen charakteristischen situativen Buff. Die alten globalen Schaden-/Rate-/HP-Pakete der Kampfplätze entfallen im V2-Entwurf. Normale Hauptwaffe, Drohnen und Champion-Effekte bleiben getrennte Schadensquellen.

Aktivierung beginnt mit Materialisierung, dann folgen Cast und eindeutig terminierte Ereignisse, anschließend Dematerialisierung. Der Cooldown beginnt nach dem Cast. Effektlaufzeiten können danach weiterlaufen. Ziele werden bei jedem Kontakt erneut geprüft. Bei Tod, Phasenimmunität, ungültigem Ziel oder Kampfabbruch entfällt der jeweilige Treffer. Es entstehen keine Ersatztreffer. Aktionen werden über Aktivierungs-ID und Trefferindex dedupliziert. Kein Effekt löst selbst weitere Champion-Aktivierungen aus. Während einer Transformation werden laufende Treffer und Buff-Auslöser beendet, Cooldowns laufen weiter. Bei Neustart werden alle flüchtigen Zustände verworfen.

### Kapitäne

- **Lunara** erhöht die maximale Schiffshülle um 6 % des vor dem Kapitänsbonus berechneten Werts. Der erste gültige direkte Hauptwaffen- oder Drohnentreffer pro 12 s verlangsamt einen normalen Gegner um 15 % für 2 s. Kein Boss-Slow, keine Stapelung mit Lunaras passiver oder aktiver Kontrolle. Vorteil bei Gegnergruppen und defensivem Spiel. Der Hüllenbonus heilt beim Wechsel nur den zusätzlichen Maximalwert im gleichen Verhältnis der bisherigen Hülle.
- **Solaris** erhöht den Hauptwaffenschadensbonus additiv um 6 Prozentpunkte im Hauptwaffen-Bonuspool. Alle 12 s erhält die nächste gültig abgefeuerte Hauptsalve einmalig +12 % direkten Schaden auf ihre Projektile. Ein Schuss zählt einmal pro Salven-ID. Der Impuls gilt ausschließlich für direkten Hauptwaffenschaden und verstärkt keine Sprengspitze, Drohne oder Champion-Fähigkeit. Erste Bereitschaft nach 12 s, kein Vorrat während einer Feuerpause. Vorteil gegen einzelne Ziele und bei gezieltem Feuer.

Die 6 % von Solaris sind im bestehenden additiven Bonuspool häufig weniger als 6 % effektiver Mehrschaden. Bei zwei Hauptsalven/s und gleich großen Salven ist der Impuls ohne verpasste Ziele höchstens 0,12 / (2 × 12) = 0,5 % zusätzlicher direkter Hauptwaffenschaden vor anderen Modifikatoren. Lunaras Kontrolle hat keinen Nutzen gegen kontrollimmune Bosse. Die Wahl hängt von Hülle, Zieltyp und Ausrüstung ab.

## 3. Level und Sterne

| Sterne | Levelgrenze | Gesamt-XP ab Level 1 | Kumulierte Shards |
| ---: | ---: | ---: | ---: |
| 0 | 40 | 12.056 | 30 |
| 1 | 50 | 19.933 | 60 |
| 2 | 60 | 30.550 | 90 |
| 3 | 70 | 44.307 | 120 |
| 4 | 75 | 52.488 | 150 |
| 5 | 80 | 61.604 | 180 |

Für Level L von 1 bis 79 kostet der nächste Level 60 + 8 × (L−1) + floor((L−1)² / 5) XP. Gesamt-XP ist die Summe der Übergangskosten. XP und Sterne sind unabhängig. Überschüssige XP bleiben gespeichert, bis der nächste Stern den Deckel öffnet. Ein Stern verbraucht 30 individuelle Shards. Die erste Fusion verbraucht 30. Ein vollständiger neuer Champion und jedes Duplikat entsprechen jeweils 30 Shards dieses Champions. Insgesamt sechs Exemplare beziehungsweise 180 Shards bis fünf Sterne. Keine doppelte Gutschrift von Volltreffer und Shards.

Vorgeschlagene Missions-XP je eingesetztem Champion sind 80 + 12 × (Sektor−1) + 4 × (Stufe−1); Stufe 15 erhält ×1,5, Wiederholungen ×0,5 mit Abrundung. Die fünf eingesetzten Champions erhalten jeweils denselben Betrag, ohne Aufteilung. Nur erfolgreiche Abschlüsse zahlen einmal, keine XP bei Abbruch oder Niederlage. Ein EXP-Item gibt 250 XP an einen gewählten Champion. Beschwörungs-Items landen im Inventar. Gegner-Drops bleiben einer eigenen späteren Lootentscheidung vorbehalten. Keine XP durch bloße Offline-Zeit.

Beispiele ohne Items und ohne Sternblockade bis zum jeweiligen Ziel. Level 80 benötigt bei 1/1 mit 80 XP 771 Siege, bei 8/15 mit 330 XP 187 und bei 15/15 mit 456 XP 136. Bei angenommenen 3, 5 und 8 Minuten je Mission sind das rund 38,6, 15,6 und 18,1 aktive Stunden. Dies sind konstante Modellmissionen, keine gemessenen Kampagnenzeiten. Der volle Bedarf entspricht 247 Items à 250 XP. Ein Item kann jeweils nur einem Champion zugutekommen. Missionen geben jedem eingesetzten Champion XP, Items nur einem.

## 4. Fähigkeiten und individuelle Entwicklung

B ist der Basiswert eines normalen Hauptprojektils aus der Kanonenkurve vor Hülle, Spielerlevel, Nexus, Kapitän, kritischen Treffern und Zielabwehr. Für alle direkten Champion-Treffer gilt B × Fähigkeitskoeffizient × (1 + 0,006 × (L−1)) × (1 + 0,08 × Sterne). Zielpanzerung wird anschließend genau einmal im zentralen Schadenspfad angewendet. Keine zusätzliche Skalierung durch Hauptwaffenrate, Drohnenboni oder kritische Treffer. B folgt der vorhandenen Kanonengrundkurve und kann daher auch ohne neue Champion-Level steigen. Level 80 / fünf Sterne ergibt 2,0636 × den Basis-Koeffizienten. Heilung und Kontrolle folgen eigenen Regeln.

| Champion | Aktiv auf 0 Sternen | Passiv ab Fusion | Weitere Sterne |
| --- | --- | --- | --- |
| Ingenieur | Feldreparatur, 1 s Cast, 28 s CD, 8 % Maximalhülle | Nach erfolgreicher Heilung bis zu 2 % Maximalhülle über 2 s, 20 s interne Sperre | 1–5 erhöhen die Grundheilung mit Faktor 1 + 0,08 × Sterne; Level zusätzlich 1 + 0,002 × (L−1). Gesamtheilung je Einsatz höchstens 16 %. |
| Lyra | Ziel-Overlay, 1 s Cast, 24 s CD, 4 s +8 Prozentpunkte Krit für Hauptwaffe | +5 Prozentpunkte Krit gegen das aktuell fokussierte Ziel | Je Stern +2 Prozentpunkte auf das aktive Overlay, bei 5 Sternen +18. Nur Hauptwaffe, keine Drohnen oder Champions. |
| Nova | Plasmastoß, 2 s Cast, 18 s CD, 3 B auf ein Ziel | Eigener Treffer gegen ein zerstörbares Bossmodul ×1,10 | Je Stern +8 % auf den Fähigkeitskoeffizienten gemäß gemeinsamer Formel. Kein Flächenschaden. |
| Kuroi | Klingenfolge, 2 s Cast, 20 s CD, drei Treffer à 0,5 B und Abschluss 1 B | Nach vier gültigen Treffern einmalig +8 % direkter Schaden für die nächste Hauptsalve innerhalb von 3 s | Je Stern +8 % auf die Trefferkoeffizienten. Verfehlte Treffer gewähren keinen Anschluss. |
| Lunara | Mondsichel, 2 s Cast, 16 s CD, drei Treffer à 0,6 B auf ein Ziel | Erster eigener Treffer verlangsamt normale Gegner um 10 % für 1 s, 10 s interne Sperre | Stern 2 schaltet Eklipse frei, Stern 4 Mondfall. Jede Schadenskomponente wächst gemäß gemeinsamer Formel. |
| Solaris | Sonnenurteil, 2 s Cast, 24 s CD, 2,8 B auf bis zu drei Ziele | Eigene Flächenfähigkeit ×1,10 je Ziel, falls mindestens zwei gültige Ziele getroffen werden | Stern 2 schaltet Göttliche Strahlung frei, Stern 4 Himmelsarsenal. Jede Schadenskomponente wächst gemäß gemeinsamer Formel. |

Ingenieurs Heilung beträgt min(16 %, 8 % × (1 + 0,002 × (L−1)) × (1 + 0,08 × Sterne) + 2 %), sofern die passive Nachheilung tatsächlich auslöst. Nur fehlende Hülle zählt, keine Wiederbelebung. Ist die passive Sperre aktiv, entfällt deren Anteil. Lyra addiert Krit-Chance bis zum vorhandenen Systemlimit. Bereits vorhandene höhere Chance wird durch den neuen Buff nicht reduziert. Kurois Anschlussbonus und Solaris' Kapitänsimpuls werden pro Salve als additive direkte Bonusanteile behandelt, jeweils höchstens einmal.

| Fähigkeit | Weitere Regeln |
| --- | --- |
| Eklipse | 22 s CD, 2 s Cast, 1,4 B je Ziel bis drei Ziele im Radius 90; zusätzlich 20 % Slow für 1,5 s gegen normale Gegner. |
| Mondfall | 20 s CD, 2 s Cast, vier Einschläge à 0,5 B, bis zwei Ziele, höchstens zwei Treffer je Ziel, Radius 85. |
| Göttliche Strahlung | 20 s CD, 2 s Cast, drei Kontakte à 0,8 B auf ein Ziel; nur bei gültiger Strahllinie. |
| Himmelsarsenal | 24 s CD, 2 s Cast, sechs Speere à 0,5 B, höchstens zwei pro Ziel und drei Ziele im Radius 80. |

Vorgeschlagene Ereigniszeiten ab Aktivierung sind für Ingenieur und Lyra 1,0 s, für Nova und Solaris' Sonnenurteil 2,0 s. Kurois Kontakte liegen bei 0,5 / 0,9 / 1,3 / 1,8 s. Mondsichel und Göttliche Strahlung nutzen 0,8 / 1,3 / 1,8 s. Eklipse wirkt bei 2,0 s. Mondfall verteilt vier Einschläge auf 0,7 / 1,0 / 1,4 / 1,9 s. Himmelsarsenal verteilt drei Speerpaare auf 0,8 / 1,4 / 2,0 s. Die Werte sind Zielzeiten für die spätere Synchronisierung mit den vorhandenen Clips. Ein Abbruch verbraucht den Einsatz und startet die volle Abklingzeit. Es gibt keine automatische Wiederholung.

Jeder Treffer darf je Boss und Puls entweder die Hülle oder ein gewähltes Modul treffen. Module geben keinen zusätzlichen kostenlosen Hüllentreffer. Solaris' Mehrzielbonus und Novas Modulbonus gelten nur für die jeweilige Fähigkeit. Kontrolle wird über das stärkste aktive Zeitfenster zusammengeführt und wirkt nie auf kontrollimmune Gegner. Ein Phasenwechsel löscht noch offene Treffer. Für Projektil- und Flächenkontakte gelten tatsächliche Position und Reichweite. Weder markierte noch bereits vernichtete Ziele werden ersetzt, außer eine Fähigkeit verteilt ausdrücklich auf andere gültige Ziele.

## 5. Vorhandene Bilder

Die [Metadaten](../champion_assets.py) und der [Atlas](../champions/runtime_v1/manifest.json) liefern stabile IDs, Raster und Anker. Lunara liegt im Quellordner luna. Master und Porträts dienen Sammlung und Auswahl. Idle wird nur in der Oberfläche verwendet.

| Champion | Vorhandene Aktions- und Effektclips |
| --- | --- |
| Ingenieur | ability, repair_beam, repair_drone, repair_impact |
| Lyra | ability, targeting_overlay, critical_buff, targeting_pulse |
| Nova | ascend, airborne_attack, descend, attack_projectile, attack_impact |
| Kuroi | ascend, dash_forward, attack_combo, finishing_strike, dash_return, descend, slash_effect, execution_effect, attack_impact, aura_effect |
| Lunara | lunar_crescent_cast/projectile/impact, eclipse_cast/sphere/implosion, moonfall_cast/circle/projectile/impact, lunar_aura |
| Solaris | solar_judgment_cast, solar_sphere_charge/projectile, solar_explosion, divine_radiance_cast/beam/rings/impact, heavens_arsenal_cast/formation, celestial_spear_projectile/impact, heavens_arsenal_final_burst, solar_aura |

Die gekürzten Namen mit Schrägstrichen bezeichnen die entsprechenden vollständigen Clipnamen aus dem Manifest. Alle sechs Pakete besitzen zusätzlich summon_effect. Die sichtbare Wirkung folgt den Kontaktmarken, nicht dem Ende einer beliebigen Datei. Die bisherigen Nova-Kontaktzeiten von 4,0625 s sind ein historischer Laufzeitwert. Der vorgeschlagene 2-s-Cast braucht eine gesonderte zeitliche Abnahme oder eine entsprechend angepasste Cast-Dauer vor Umsetzung. Keine Bilddatei wird in dieser Etappe geändert.

## 6. Beschwörung und Messmodell

Einzelziehung kostet 4 Cores, zehn Ziehungen kosten 36. Vorschlag für reguläre Ziehungen außerhalb der Garantie

| Ergebnis | Chance | Inhalt |
| --- | ---: | --- |
| Vollständiger legendärer Champion | 1 % | Lunara oder Solaris gleichverteilt, je 30 individuelle Shards Gegenwert |
| Vollständiger epischer Champion | 5 % | Lyra oder Nova gleichverteilt, je 30 Shards Gegenwert |
| Vollständiger seltener Champion | 24 % | Ingenieur oder Kuroi gleichverteilt, je 30 Shards Gegenwert |
| Individuelle Shards | 40 % | 10 Shards einer gleichverteilt gewählten Identität |
| EXP-Item | 30 % | 250 XP für einen frei gewählten Champion |

Die Summe ist 100 %. Jeder 70. accountweit gezählte Zug ersetzt den normalen Wurf durch einen legendären Treffer. Mit je 50 % wird ein vollständiger legendärer Champion oder ein Paket von 30 individuellen legendären Shards vergeben. Lunara und Solaris sind gleich wahrscheinlich. Der Zähler läuft bei natürlichen legendären Treffern weiter. Zehnerpakete zählen als zehn geordnete Ziehungen. Zähler und Zahlung müssen gemeinsam mit dem Ergebnis gespeichert werden. Kein Neustart oder Slotwechsel erzeugt einen neuen Wurf.

Alternative ist ein Zähler, der nach jedem vollständigen legendären Treffer oder garantierten legendären Paket zurückgesetzt wird. Er garantiert spätestens den 70. Zug seit dem letzten solchen Ereignis und erfüllt damit eine andere Regel als das feste Intervall. Ohne Garantie ist die Wartezeit unbeschränkt. Für das feste Intervall ergeben sich im langen Lauf (69 × 0,01 + 1) / 70 = 2,414 % legendäre Ereignisse einschließlich der garantierten Shards. Beim zurücksetzbaren Zähler beträgt die mittlere Zeit bis zum nächsten legendären Ereignis (1−0,99^70) / 0,01 = rund 50,5 Ziehungen. Die Verteilung auf zwei legendäre Identitäten bleibt zufällig.

Die Simulation nutzt 3 Seeds (1901, 2407, 5101) mit je 4.000 unabhängigen Verläufen pro Variante. Ein vollständiger Treffer zählt 30, ein Shard-Paket 10. Gesucht werden 30 und 180 Shards je konkreter Identität. Die Werte sind gezogene Gesamtzahlen, nicht auf sechs Figuren aufzuteilende Kosten. EXP und fremde Shards werden nicht in Zielshards umgewandelt. Es gibt keine kostenlosen Ereignisse, Startergeschenke oder Zielbanner. Die Perzentile verwenden den unteren Rang der sortierten Stichprobe. Die Kosten berücksichtigen die günstigere Kombination aus Einzel- und Zehnerpaketen bis zum benötigten Zug. Ein gekauftes Paket kann weitere Ergebnisse enthalten.

### Festes Intervall

| Champion | Erste Fusion Ø Züge | Median [P10–P90] | Ø Cores mit Paketen | 5 Sterne Ø Züge | Median [P10–P90] | Ø Cores mit Paketen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ingenieur | 8.05 | 6 [1–18] | 30.54 | 44.34 | 43 [26–65] | 161.45 |
| Lyra | 24.63 | 21 [5–50] | 90.45 | 131.89 | 127 [82–188] | 476.62 |
| Nova | 24.51 | 21 [5–49] | 90.00 | 132.31 | 128 [81–189] | 478.13 |
| Kuroi | 7.93 | 6 [1–17] | 30.14 | 44.19 | 42 [26–64] | 160.92 |
| Lunara | 38.00 | 35 [13–70] | 138.52 | 185.55 | 182 [133–251] | 669.39 |
| Solaris | 37.82 | 35 [12–70] | 137.86 | 185.67 | 182 [133–250] | 669.87 |

### Garantievergleich für Lunara

| Variante | Erste Fusion Ø Züge | 5 Sterne Ø Züge | Median [P10–P90] bis 5 Sterne | Ø Cores mit Paketen bis 5 Sterne |
| --- | ---: | ---: | ---: | ---: |
| Fest alle 70 | 38.00 | 185.55 | 182 [133–251] | 669.39 |
| Nach legendärem Ereignis zurücksetzen | 38.31 | 195.97 | 192 [138–262] | 707.23 |
| Ohne Garantie | 38.68 | 223.18 | 219 [152–300] | 805.24 |

Alle sechs gemeinsam erreichen die erste Fusion im Mittel nach 55.74 Zügen und fünf Sterne nach 221.06 Zügen. Das sind Maxima innerhalb desselben Verlaufs, keine Summe der Einzelmittel. Empfehlung ist das feste Intervall mit sichtbarem Zähler. Ein gezielter legendärer Champion ist dadurch nicht alle 70 Züge garantiert.

Rohdaten [Simulation](CHM08_V2_SIMULATION.json) enthalten Einzelkosten, alle sechs Identitäten und Teamvarianten. Reproduktion mit `python -B -m tools.champion_v2_model --trials 4000 --output reports/CHM08_V2_SIMULATION.json`. Das Modell liegt außerhalb der Spiellogik und verwendet keine Spielstände.

## 7. Teamvergleich und Wirtschaft

Die Teamrechnung ist eine deterministische Obergrenze, kein PvE-Kampflauf. Referenz sind 60 s, B = 50, Hauptwaffe 100 DPS bei zwei Salven/s, Drohnen 40 DPS, 1.000 Hülle, 16 Rohschaden/s und 25 % Schutz. Zielabwehr 20 %, alle Kontakte treffen, alle Fähigkeiten werden sofort bereit verwendet, Level 80 und fünf Sterne. Krit ×2 mit genügend freiem Krit-Spielraum und Fokus auf ein gültiges Ziel. Die Heilung ist eine Obergrenze vor Überheilung und vollständiger Tickprüfung. Kontrolle und Schutz durch verlangsamte Gegner sind nicht als DPS oder verhinderter Schaden bewertet. Die Treffer einer Fähigkeit werden auf ihr Cast-Ende zusammengefasst. Tatsächliche Sichtlinien, Zielwechsel, Bewegung und Bedienzeit fehlen.

| Kapitän | Vier Kampfplätze | Ziele | Auswahl Kapitän | DPS nach Abwehr | Heilung max. | Resthülle max. |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Lunara | Ingenieur, Lyra, Nova, Kuroi | 1 | Mondsichel | 151.64 | 449.09 | 789.09 |
| Lunara | Ingenieur, Lyra, Nova, Kuroi | 3 | Mondsichel | 151.64 | 449.09 | 789.09 |
| Lunara | Ingenieur, Lyra, Nova, Kuroi | 3 | Eklipse | 159.07 | 449.09 | 789.09 |
| Lunara | Ingenieur, Lyra, Nova, Kuroi | 3 | Mondfall | 149.99 | 449.09 | 789.09 |
| Solaris | Ingenieur, Lyra, Nova, Kuroi | 1 | Sonnenurteil | 158.50 | 449.09 | 729.09 |
| Solaris | Ingenieur, Lyra, Nova, Kuroi | 3 | Sonnenurteil | 185.07 | 449.09 | 729.09 |
| Solaris | Ingenieur, Lyra, Nova, Kuroi | 3 | Göttliche Strahlung | 156.84 | 449.09 | 729.09 |
| Solaris | Ingenieur, Lyra, Nova, Kuroi | 3 | Himmelsarsenal | 160.56 | 449.09 | 729.09 |

Alle zehn legalen Teams mit beiden Zielzahlen und drei Fähigkeitssätzen stehen in der JSON-Datei. Solaris erhöht im normierten Einzelzielvergleich die offensive Hauptwaffe, Lunara erhöht Hülle und bremst normale Gegner. Gegen kontrollimmune Bosse entfällt Lunaras Verlangsamung. Bei mehreren Zielen wirken Flächenfähigkeiten stärker. Eine Mannschaft ohne Ingenieur erzielt mehr Schaden, verliert im Modell bis zu 449,09 Heilung pro Minute. Diese Obergrenzen beweisen keine dominante Kombination. In echten Gefechten müssen Ziele, Trefferfenster, Immunität und manuelle Bedienung validiert werden.

### Einordnung der Langzeitkosten

Bei beispielhaft 200 erstbeendeten Gegnern je aktiver Stunde ergeben 30 % Basisdrop im Mittel 60 Cores/h vor weiteren Quellen und Ausgaben. Bei Wiederholungen sind es im normalen Kampf 10 %, bei Bossen der Stufe 15 ist ein Core garantiert. Das ist keine garantierte nachhaltige Rate. Quests, Meilensteine, Skills, Raumkäufe und andere Ausgaben verändern das Nettobudget. Idle wird hier nicht zusätzlich angerechnet. Bei 60 frei verfügbaren Cores je aktivem Tag kosten Lunaras erste Fusion im Paketmittel rund 2,31 Tage und fünf Sterne 11,16 Tage. Bei 30 bzw. 120 freien Cores/Tag sind es rund 4,62/1,16 und 22,31/5,58 Tage. Das sind reine Budgetquotienten, keine gemessenen Kalendertage.

R8 nach etwa sieben Tagen und R10 nach etwa vierzehn Tagen bleiben die Zielwerte der Schiffsprogression. Das Ausgeben aller Cores für Beschwörungen kann diese Ziele gefährden. Deshalb zunächst keine zusätzlichen Pflichtkosten für Kampftauglichkeit oder Kapitän. Als gesonderte Entscheidung empfiehlt sich ein einmaliger, frei wählbarer 30-Shard-Kapitänsauftrag bei R8. Der Vorschlag ist in den obigen Ziehungen nicht enthalten und wäre keine zweite Auszahlung für Altbesitz. Vor Freigabe mit realen Kaufstrategien und den bestehenden Raum- und Nexus-Kosten prüfen. Keine täglichen Pflichtaufgaben oder bezahlte exklusive Fähigkeiten.

## 8. Wechselwirkungen und Grenzen

| System | Vorgesehene Wechselwirkung |
| --- | --- |
| Arsenal | Verbessert die Hauptwaffe. Nur Lyras Krit-Fenster und die ausdrücklich markierten einmaligen Salven greifen auf die Hauptwaffe zu. A3-Reichweite oder Sprengspitze erzeugen keine Champion-Treffer. |
| Drohnenkommando | Formationen, Staffelschlag und Abfangen bleiben Drohnenereignisse. Lunaras Kapitänskontrolle kann auf einen direkten Drohnentreffer reagieren, höchstens einmal je 12 s. Kein zweiter Drohnenschadensbonus. |
| Bastion | Schutz und Schildimpuls behalten ihre eigenen Grenzen. Ingenieur heilt über den zentralen Heilpfad, löst keine zusätzliche Barriere aus. |
| Überleben | Regeneration und Heilung bleiben getrennt. Ingenieur nutzt denselben begrenzten Heilpfad; Überheilung erzeugt keine neuen Ladungen oder rekursiven Ereignisse. |
| Kommandant | Der vorhandene Champion-Faktor und die CD-Verkürzung müssen auf V2 ausdrücklich begrenzt werden. Vorschlag bis zur Einzelprüfung ist nur CD-Faktor mindestens 0,75 auf die Grund-CD, Castzeit unverändert. Kein zweiter Schadensfaktor auf Champion-Fähigkeiten. |
| Logistik | Ressourcen und Staffelschlag/L10 bleiben eigenständig. Keine Shards, Beschwörungen oder Champion-XP durch wiederholte Auslösung von Logistik-Effekten. |
| Waffen und Munition | Ausgerüstete Eigenschaften wirken nur in ihrem bisherigen Pfad. Keine Übernahme von Durchschlag, Crit, Strahlrelais oder Flächeneffekten auf Champion-Treffer. B bleibt an die Grundkanone gebunden. |
| Hangar, Reaktor und Verteidigung | Unterstützungsdrohnen behalten Plätze und Ladungen. Energieverteilung und Schutzsysteme werden einmal im zuständigen Pfad angewendet. Keine zusätzliche Energie aus Champion-Aktivierung. |
| Kommando und Mannschaft | Befehle behalten eigene Punkte und Sperren. Ein Offizier kann nicht gleichzeitig kämpfen. Bestehende Dienstfähigkeiten bleiben erhalten und müssen für weitere Identitäten separat entworfen werden. |
| Forschung und Expeditionen | Forschung öffnet Ausrüstung, keine Champion-Stars. XP gibt es zunächst nur für Kampagnenabschlüsse und Items. Expeditionen, Endless und andere Modi benötigen später gesonderte, begrenzte Belohnungsregeln. |

Die Offiziersfunktion für bisherige Figuren kann nicht ohne neue Regeln auf alle sechs übertragen werden. Das Modell erlaubt deshalb keine Doppelbelegung. In der Praxis können die alten Commander-Regeln stärkere CD-Effekte ergeben als die obige Zielregel. Die genaue Integration erfordert eine Entscheidung über additive Reihenfolge, Krit-Grenzen, vorhandene Altboni und den Ressourcenerhalt.

## 9. Oberflächen

Die Sammlung zeigt Porträt, Besitz, Sterne, Level, XP und Shards. Die Teamansicht hat einen deutlich gekennzeichneten Kapitän und vier Kampfplätze. Auswahl eines Platzes öffnet die Kandidatenliste mit Rollen, Offiziersbindung und Vorschau der gewählten aktiven und passiven Fähigkeit. Sperren nennen die fehlenden Sterne. Vor dem Übernehmen werden Doppelbelegung und Konflikte angezeigt. Die Fähigkeitswahl bleibt pro Champion und Profil gespeichert.

Level- und Sternaufstieg erhalten getrennte Vorschauen mit Kosten, neuen Grenzen und Restbestand. Die Shard-Ansicht zeigt Fusion und Sternkosten. Die Beschwörung zeigt Basisraten, Gruppenverteilung, Paketpreis und den Zähler bis zum nächsten garantierten legendären Ereignis. Ergebnisse benennen vollständige Figuren, Shards und Items einzeln. Im Kampf erscheinen höchstens fünf kompakte, ausreichend große Tasten mit Cooldown und gewähltem Symbol. Keine dauerhaft sichtbaren Figuren. Auf kleinen Displays zwei Zeilen oder eine aufklappbare Leiste mit mindestens 44 logischen Pixeln pro Ziel und Abstand zu Schild- und Waffenpause. Tastatur, Maus und Touch nutzen dieselben Aktionen.

## 10. Technischer Plan und offene Entscheidungen

1. Nach Freigabe versionierten V2-Katalog, reine Stat-Auflösung und getrennte Ereignis-IDs ergänzen. Die bisherige Registry bis zur Umschaltung unverändert lassen. Jede Quelle erhält einen eigenen Schadenspfad und eine einzige zentrale Abwehrprüfung.
2. Eine Vorschau für alte Profile erstellen. Besitz, XP, Ausrüstung, Offizierszuordnung, historische Einheiten, Ressourcen, Pity und alte Rohdaten sichern. Alte Level dürfen nicht still gekappt werden. Eine belegbare XP-Umrechnung und der Umgang mit fehlenden Identitäten brauchen Freigabe. Alte Sammlungsboni separat erfassen und nur einmal anwenden. Unklare Fälle sperren die gesamte Umstellung. Transaktion mit Backup, Quittung und idempotentem Wiederanlauf.
3. Kapitäns- und Kampfplätze mit Validierung und Offizierskonflikten anbinden. Cast-Zustände an vorhandene Metadaten und reale Kontaktzeiten koppeln. Transformation und Kampfabbruch entfernen offene Ereignisse. Cooldowns auf Simulationszeit führen. Mobile Bedienung und hohe Feuerrate testen.
4. Beschwörung und XP als atomare Profiltransaktion mit festem Zähler, deterministischen Grenztests und wiederholsicherer Quittung umsetzen. Keine automatischen produktiven Umwandlungen in dieser Etappe.
5. Mit identischen Seeds im echten PvE alle Einzelrollen, beide Kapitäne, fünf Plätze, Gruppen, Module, Immunität und die sechs Nexus-Bäume prüfen. Tatsächliche Treffer, Heilung, Schutz, Laufzeit und Ressourcenausgaben getrennt messen. Anschließend Fortschrittsziele mit konkurrierenden Käufen prüfen und mobile Sichtabnahme durchführen.

Offen bleiben insbesondere die einmalige R8-Fusion, die genaue Altbesitz- und XP-Konversion, die endgültige Zuordnung weiterer Offiziersdienste, die Strahl- und Projektillaufzeiten sowie die Anpassung vorhandener Animationen an die vorgeschlagenen Cast-Zeiten. Das Modell enthält keine echte Kollisions- oder KI-Simulation. Automatische Aktivierung und EXP-Gegnerdrops bleiben in Roadmap 2 und benötigen eigene Regeln. Vor produktiver Umsetzung sind die Zahlen und die Migrationspolitik freizugeben.

### Quantitative Grenzen

Bei Level 80 und fünf Sternen beträgt der direkte Faktor 2,0636. Mit Castzeit im Zyklus ergeben sich gegen ein Ziel vor Abwehr höchstens 0,310 B/s für Nova, 0,235 B/s für Kuroi, 0,206 B/s für Mondsichel und 0,222 B/s für Sonnenurteil. Nova erreicht am Modul 0,341 B/s. Das sind ideale Dauerwerte bei sofortigem Einsatz. Unterbrechungen und verfehlte Kontakte senken sie. Sonnenurteil erreicht bei drei Zielen zusammen höchstens 0,733 B/s einschließlich des Mehrzielbonus. Für Lyra ergibt das 4-s-Fenster bei 25 s Zyklus maximal 16 % Zeitanteil. Mit +18 Prozentpunkten und dem passiven Fokus sind das im Mittel bis zu 7,88 zusätzliche Krit-Prozentpunkte. Kurois einmaliger Salvenimpuls beträgt bei zwei Salven/s und 22 s Zyklus höchstens etwa 0,18 % der Hauptsalvenleistung.

Mit sechs besessenen Identitäten und einem Offizier können alle fünf Kampfplätze belegt sein. Zwei besetzte Offiziersstellen lassen höchstens vier Kampfplätze zu. Diese Abwägung ist beabsichtigt und muss in der Teamansicht sichtbar sein. Bei nur fünf besessenen Identitäten kostet bereits ein Offizier einen Kampfplatz.

### Prüfstand

Die isolierten Modelltests prüfen Grenzen, Kosten, Garantie, Reproduzierbarkeit, Sternanforderungen, Teambelegung und XP. Die bestehende Champion-Testauswahl mit temporärem Datenverzeichnis bestand mit 30 Tests. Pygame meldete eine bestehende DeprecationWarning in animated_gif.py. Es gab keinen neuen produktiven PvE-Lauf für V2, da keine Spielmechanik umgestellt wurde. Die bisherigen gerenderten Nachweise beziehen sich auf V1 und Vorschauen.

### Offiziers- und Budgetprüfung vor Freigabe

Die bestehende Mannschaftsverwaltung kennt für Ingenieur die einmalige 35-%-Reparatur, für Lyra zusätzliche Kommandopunkte und eine Befehlsverlängerung, für Nova einen zeitlich begrenzten Drohnenbonus gegen Bosse. Diese Dienste konkurrieren mit dem Einsatz als Kampf-Champion. Der neue V2-Entwurf vergibt sie während des Kampfeinsatzes nicht zusätzlich. Insbesondere Novas bestehender Offiziersbonus und ein Champion-Treffer dürfen nicht als dieselbe Schadensquelle doppelt gezählt werden. Weitere Offiziersdienste benötigen eigene Entwürfe.

| Ziel | Ø Tage bei 60 freien Cores/Tag | Median [P10–P90] Tage |
| --- | ---: | ---: |
| Lunara, erste Fusion | 2.31 | 2.13 [0.80–4.20] |
| Lunara, fünf Sterne | 11.16 | 10.93 [8.00–15.07] |
| Solaris, erste Fusion | 2.30 | 2.13 [0.73–4.20] |
| Solaris, fünf Sterne | 11.16 | 10.93 [8.00–15.00] |

Diese Budgettage setzen sämtliche 60 Cores pro Tag für Beschwörungen frei. Tatsächliche Kalendertage hängen von Einkommen, Kaufprioritäten und bereits erworbenen Figuren ab. Das Modell simuliert keine Schiffs- oder Raumkäufe.
