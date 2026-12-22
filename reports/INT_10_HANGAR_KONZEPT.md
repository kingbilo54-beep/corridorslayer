# INT-10 – Konzept für den Interior-Hangar

**Stand** · INT-10 ist umgesetzt. Die Bestandsanalyse und Modellrechnung unten dokumentieren die Konzeptgrundlage. Abschnitt 8 beschreibt die tatsächliche Implementierung und ihre Prüfung.

## 1. Ausgangslage

Der Werft-Hangar bestimmt die reguläre Anzahl und den Schadensfaktor der offensiven Drohnen. Der Interior-Hangar ist seit Interior V2 ab Rumpf R8 auf der Schiffsmap erreichbar. Er besitzt derzeit eine Bildszene und einen Navigationsanker. Eine individuelle Konfiguration und kaufbare Interior-Hangarränge fehlen. Die bisherige Raumszene bleibt als Einstieg geeignet.

| Quelle | Tatsächlicher Stand |
| --- | --- |
| [Werftmodul und Preise](../module_system.py), [Modulgrenzen](../upgrade_unlocks.py) | Hangar beginnt auf 1 und endet auf 15. Die Rumpfmatrix begrenzt den Kauf. Bestehende globale Voraussetzungen und Credits gelten zusätzlich. |
| [Grundregeln](../rpg_config.py) | Ohne v2-Leihdrohne gibt es bei Hangar 1 keine reguläre Drohne. Hangar 2–7 startet 1–6 reguläre Drohnen. Ab Hangar 8 bleibt die Grundzahl bei 6, der Hangar-Schadensfaktor steigt bis 1,32 auf Stufe 15. |
| [Kampfpfad](../pve_system.py) | Sichtbare Drohnen bewegen sich um das Schiff, wählen gültige Ziele und verschießen eigene Projektile. Treffer, Panzerung, Immunität und zerstörbare Module laufen durch die vorhandene Schadensverarbeitung. Der Hauptwaffen-Feuerstopp hält die regulären Drohnen nicht an. |
| [Interior](../fortress_interior.py), [Zugänge](../fortress_room_system.py), [Map](../fortress_map.py) | Hangardeck mit Grundbild, Zugang ab R8 und vorhandenem Außenanker. Bestehende funktionale Raumränge betreffen Kommando, Labor und Fertigung. |
| [Nexus-Katalog](../skilltree_v2/catalog.json), [Stat-Auflösung](../skilltree_v2/arsenal.py), [Flottenlaufzeit](../skilltree_v2/drones.py) | Drohnenkommando D1–D10 verändert Leihdrohne, Stärke, Frequenz, Zahl, Ziele, Formation, Abfangen und Synchronfeuer. Im v2-Profil sind reguläre Drohnen auch ohne D-Skills aktiv. |
| [Legacy-Skills](../skill_tree.py), [Profilanbindung](../main.py) | Legacy bietet Energieleitung, Hangartaktik und Kühlung. Die v2-Anbindung setzt die alten Skill-Modifikatoren zurück und löst v2 separat auf. Die Interior-Idee muss beide Profilarten unterstützen. |

### 1.1 Werft und bestehende Skalierung

Für Hangarstufe H gilt die reguläre Anzahl min(6, max(0, H−1)) für H ≥ 2. Die Werft kann weitere Voraussetzungen und Rabatte anwenden. Der reine Hangar-Schadensfaktor lautet 1 + 0,04 × max(0, min(8, H−7)). H1 und H2 liegen bei Faktor 1,00. Der Faktor erreicht bei H15 den Wert 1,32.

| Rumpf | Maximal kaufbarer Hangar | Reguläre Drohnen bei diesem Hangar | Hangar-Faktor |
| --- | ---: | ---: | ---: |
| R8 | 10 | 6 | 1,12 |
| R9 | 11 | 6 | 1,16 |
| R10 | 12 | 6 | 1,20 |
| R11 | 14 | 6 | 1,28 |
| R12 | 15 | 6 | 1,32 |

Die Werte sind konstruktive Obergrenzen. Freischaltbedingungen und tatsächliche Käufe bestimmen das Profil. Die vorhandenen Hangar-Listenpreise für H1→2, H2→3 und H3→4 betragen 378, 680 und 1.021 Credits vor Rabatten. Die Preisfunktion steht in module_system.py und economy_pricing.py. Der Interior-Hangar soll diese Käufe nicht ersetzen.

### 1.2 Drohnenschaden und Zielwahl

Im Legacy-Pfad ist der Projektilgrundschaden das Produkt aus Unterstützungs-Kanonenschaden, dem Drohnenfaktor aus der Spielerkonfiguration, dem Hangar-Faktor und 1 + Drohnenschadensbonus. Der Reaktor liefert 0,06 je Stufe über 1, die Sammlung ihre einzigartigen passiven Beiträge. Der Legacy-Skill Energieleitung liefert 0,08 je Rang. System-Synergie verstärkt die betroffenen Werftboni beim Aufbau der gear_mods. Hangartaktik ergänzt bis zu zwei Plätze bei regulär aktivem Hangar, insgesamt höchstens sechs. Kühlung verändert das Intervall mit 0,92 hoch Rang, begrenzt durch den Timerfaktor im Kampfpfad.

Der v2-Pfad berechnet unterstützenden Grundschaden über die bestehende separate Support-Kurve. Dieser hängt von der Kanonenstufe, Spieler- und Rumpfboni sowie ausgerüsteten Champion-Schadensbeiträgen ab. In der v2-Auflösung gilt für einen normalen Drohnenschuss vor Trefferboni

    0,5 × Supportschaden × Hangar-Faktor
      × (1 + 0,06 × (Reaktor−1) + Sammlung + 0,05 × D1 + 0,04 × blockierte D4-Plätze)

Die Leihdrohne auf H1 erhält davon 35 %. Ohne D1 gibt es auf H1 keine offensive Drohne. D4 wirkt ab H2 und wandelt nur die durch die Sechsergrenze blockierten Zusatzplätze in Schaden um. Die Einzelintervalle betragen (1,15 + 0,18 × (Index mod 3)) / (1 + Frequenzbonus). D2 liefert 0,05 je Rang, der Frequenzbonus ist auf 0,45 begrenzt. Die bestehende Krit-Chance kommt aus dem Reaktor und möglichen zeitweisen Buffs. V2 nutzt für Drohnen einen doppelten Krit-Trefferschaden.

Im v2-Kampf wird der gültige Zielbestand nach Reichweite und Schutzstatus gefiltert. Fächer verteilt Ziele, Keil bündelt sie am Führungsziel. Manuelle Auswahl, Kommandantenmarkierung und vorhandene Zielregeln beeinflussen die Auswahl. D3 verzögert die Übernahme eines gültigen Ziels um 0,60−0,12 × Rang Sekunden. D6 erhält Fokus beim Zielverlust für 0,75 × Rang Sekunden, regulärer Fokus entsteht nach einer Sekunde. Die konkreten Auswahlpfade liegen in _update_fleet und FleetRuntime.advance_targets.

### 1.3 Nexus und weitere Systeme

| Fähigkeit | Wirkung und Abgrenzung für INT-10 |
| --- | --- |
| D1 Startstaffel | Leihdrohne auf H1, +5 Prozentpunkte in der additiven Schadensgruppe je Rang. Bei H2 ersetzt die reguläre Flotte die Leihe. |
| D2 Taktkühlung | +5 Prozentpunkte Drohnenfrequenz je Rang. Der Schusstakt bleibt unabhängig vom Hauptwaffentimer. |
| D3 Zielprotokoll | Übernimmt gültige ausgewählte oder markierte Ziele nach der Rangfrist. Der Interior-Hangar darf diese Übernahme nicht ersetzen. |
| D4 Hangartaktik | Bis zu zwei Zusatzplätze ab H2, blockierte Plätze geben je +4 Prozentpunkte. Keine weiteren Plätze im Interior vorsehen. |
| D5 Flugformation | Fächer oder Keil, 3 Sekunden Wechselsperre. Keil erhält je Rang +4 Prozentpunkte Situationsbonus bei gemeinsamem Führungsziel und mehreren aktiven Drohnen. |
| D6 Zielgedächtnis | Bewahrt den Fokus zeitlich begrenzt beim Zielwechsel. Die Rolle darf den Fokus nicht selbst erzeugen. |
| D7 Flankendeckung | Im Fächer bis zu ein abfangbares Projektil je 6 Sekunden innerhalb Radius 70 um das Schiff. Strahlen und Kontaktangriffe bleiben gefährlich. |
| D8 Synchronfeuer | Alle 4 Sekunden werden fällige Schüsse innerhalb von 0,30 Sekunden gebündelt. Die folgenden Schusstermine bleiben erhalten. |
| D9 Feuerkonzentration | +10 Prozentpunkte Situationsbonus auf das gültige Fokusziel. Keil, Fokus und Kommandantenmarkierung teilen die Situationsgrenze von 0,45. |
| D10 Staffelschlag | Bei einem gültigen D8-Fenster ein zusätzliches Paket von 0,70 × Referenz-DPS P, mit 8 Sekunden Sperre. Das Paket ist einmal je Staffel ausgelöst und würfelt keinen Krit. |

P ist die im Stat-Resolver berechnete Referenz aus Unterstützungs-Kanonenschaden und der dort geschätzten regulären Flotte inklusive Basis-Krit. Die Hauptwaffen-Feuerfrequenz des Referenzschiffs fließt ein. P enthält keine nachträgliche Multiplikation mit D1–D10. Die tatsächliche Paketwirkung hängt von Treffer und Zielschutz ab.

Kommandant K1 markiert Ziele und gibt direkten Treffern einen Situationsbonus. K8 und K10 können zusätzliche, an P gebundene Effekte auslösen. Überleben U2 erzeugt einen getrennten Reparaturimpuls alle 4 Sekunden und benötigt keinen offensiven Hangarplatz. Champions liefern ausgerüstete Schadensbeiträge und eigene Fähigkeiten. Die Sammlung gibt je einzigartigem Besitz abhängig von der Seltenheit 0,5 / 1 / 2 / 4 Prozentpunkte Drohnenschaden. Duplikate erhöhen diesen Bonus nicht. Reaktor und Sammlung liegen für den v2-Drohnenschuss in derselben additiven Gruppe. Die bisherigen Champion-, Reparatur- und Abfangfunktionen bleiben getrennte Systeme.

### 1.4 Rechenweg und Wirkungsgrenzen

Für v2 sei W die Kanonenstufe, U die Rumpfstufe, R die Reaktorstufe, H die Hangarstufe und C der Sammlungsbonus. Der Support-Grundwert S₀ stammt aus der vorhandenen Support-Kurve

    S₀ = Basiskanonenwert × Kanonenfaktor^(W−1) × BAL_PLAYER_DMG
    S = S₀ × (1 + 0,03 × (U−1) + Spieler-Schadensbonus
                 + Summe der ausgerüsteten Champion-Schadensbeiträge)

Der Schadensbeitrag eines Champions ist sein Schadensfaktor minus 1. K2 kann positive Champion-Beiträge zusätzlich skalieren. Die Hauptwaffe verwendet ihre eigene, steilere Basiskurve. Arsenal A1 verstärkt die Hauptwaffe und geht in S nicht ein. Der v2-Drohnenschuss vor Situationsbonus und Krit lautet

    B = 0,5 × S × Hangar-Faktor
        × (1 + 0,06 × (R−1) + C + 0,05 × D1 + 0,04 × blockierte D4-Plätze)

Auf H1 wird B nur bei aktivem D1 als Leihdrohne mit Faktor 0,35 verwendet. Ab H2 ist die Anzahl min(6, H−1 + D4). Blockierte D4-Plätze sind der Anteil des Zusatzwunsches, der die Grenze sechs überschreitet. Beispiel H7 mit D1 Rang 3 und D4 Rang 2 ergibt 1,23 im Klammerausdruck bei ansonsten null Zusatzboni. Es bleiben sechs Drohnen.

Die Reaktor-Krit-Chance beträgt 0,02 × (R−1), gedeckelt bei 0,65. Temporäre Krit-Buffs können hinzukommen. Für einen normalen v2-Treffer gilt bei Krit-Chance c der erwartete Krit-Faktor 1 + c, solange der Treffer den doppelten Schaden erzielt. Situationsboni wirken auf gültige Treffer. D5-Keil, D9-Fokus und K1 werden gemeinsam bei 0,45 gedeckelt.

Die v2-Referenz P entsteht vor D-Boni aus dem Supportwert, der Basis-Feuerfrequenz des Referenzschiffs und den regulären Drohnenintervallen. Sie wird vor der nachträglichen K2-Anpassung berechnet. Mit c als Reaktor-Krit-Chance, f als Basisfrequenz der Hauptwaffe und B₀ als B ohne D1/D4 gilt

    P = (1 + c) × (S × f + Summe über reguläre Drohnen von B₀ / Tᵢ)
    Tᵢ = 1,15 + 0,18 × (Index mod 3)

Die Basisfrequenz f berücksichtigt Antrieb, ausgerüstete Champion-Feuerrate und Basisfeuerintervall. D10 nutzt P als Paketgröße. Der zusätzliche Schuss kann verfehlen und würfelt keinen Krit. D2 und die tatsächlichen Drohnenintervalle ändern die laufende Schussfolge. D8 bündelt fällige Schüsse ohne zusätzliche reguläre Schüsse.

Im Legacy-Pfad wirken die allgemeinen Schadensmodifikatoren einschließlich zeitweiser Effekte auf den Supportwert. Die Drohnenintervalle verwenden Tᵢ × max(0,4, Intervallfaktor). Der Krit-Schadensfaktor kann dort durch Legacy-Skills abweichen. Die reguläre Legacy-Flotte kennt keine v2-Leihdrohne oder v2-Formationslogik. Der vorgeschlagene Interior-Standardmodus muss deshalb ohne v2-Laufzeit funktionieren.

Der Kampfpfad prüft zuerst Zielgültigkeit und Kollision und wendet anschließend den jeweiligen Schutz an. Die operative Trennung der Rollen muss diese Reihenfolge beibehalten. Die v2-Flotte hat eigene Schusstimer. Im regulären Spiel und im Testarena-Pfad sind die jeweiligen Feuer- und Pausenzustände getrennt zu prüfen.


## 2. Zielbild und gemeinsame Regeln

Der Hangar bietet sechs ausrüstbare Drohnentypen mit unterschiedlichen Wirkungen. Die folgenden Werte sind ein prüfbarer Konzeptvorschlag. Sie verändern keine bestehenden Kampfwerte. Die Freigabe und Implementierung bleiben ein eigener Schritt.

Die sechs Plätze sind eine Obergrenze, kein Anspruch auf sechs aktive Drohnen. Die verfügbare Zahl kommt weiterhin aus Werft und gegebenenfalls D4. Ab H2 kann jeder verfügbare Platz mit einem freigeschalteten Typ belegt werden. Eine Schutz-, eine Stör- und eine Technikdrohne sind jeweils höchstens einmal zulässig. Zusammen belegen sie bis zu drei reguläre Plätze. Bomber sind auf drei, Belagerungsdrohnen auf zwei begrenzt. Jäger füllen beliebig viele verbleibende Plätze. Alle Belegungen lassen sich außerhalb des Kampfes kostenfrei ändern.

Auf H1 bleibt die vorhandene Leihdrohne bei D1 eine Jägerdrohne mit 35 % Stärke. Ohne D1 gibt es dort keine aktive Drohne. Beim Wechsel zu H2 wird die Leihe ersetzt. D4 und seine Umwandlung blockierter Plätze bleiben unverändert. Die Typwahl erzeugt weder neue Plätze noch einen Bonus für ungenutzte Plätze. Ohne Nexus-SP stehen die Typen nach ihrem Interior-Ausbau genauso zur Verfügung.

Für die folgenden Vorschläge gilt

- d ist der bestehende Schaden eines regulären v2-Drohnenschusses vor Krit und Situationsbonus aus Abschnitt 1.4. Im Legacy-Pfad wird der entsprechende vorhandene Grundwert verwendet.
- Tᵢ ist das bestehende Intervall des Platzes i. Es wird einmal durch den jeweils gültigen Frequenzfaktor geteilt. Bei v2 gilt der vorhandene D2-/Logistik-Deckel von 0,45.
- Die angegebenen Faktoren beziehen sich auf d. Direkttreffer behalten die vorhandene Panzerungs-, Krit- und Trefferverarbeitung. Neue Flächen- und Unterstützungseffekte besitzen die unten genannten Grenzen.
- Zielwahl berücksichtigt gültige Ziele, Reichweite, Immunität, manuelle Auswahl und die bestehenden Nexus-Regeln. Ein Typ ändert nur die ausdrücklich beschriebene Auswahl oder Wirkung. Die Formationswahl bleibt ein eigenständiges System.

### 2.1 Sechs Drohnentypen

| Typ | Mechanik und Takt | Stärke | Schwäche |
| --- | --- | --- | --- |
| Jäger | Ein Projektil mit 1,00 × d alle Tᵢ. Bestehende Zielwahl und Projektilbewegung. | Verlässlicher Einzelschaden, kurze Nachladezeit, Standard für Altprofile. | Keine Fläche oder Unterstützung. |
| Bomber | Ein Projektil mit 0,60 × d alle 1,45 × Tᵢ. Bei einem echten Treffer entstehen bis zu zwei Nebentreffer mit je 0,55 × d im Radius 90 um den Einschlag. | Dichte Gruppen, bis zu 1,70 × d je Einschlag vor Schutz. | Gegen ein Einzelziel nur 0,60 × d je Schuss. Nebentreffer können entfallen. |
| Belagerung | Ein schweres Projektil mit 2,20 × d alle 2,20 × Tᵢ. Auf einem tatsächlich getroffenen, angreifbaren Bossmodul zusätzlich Faktor 1,40. Bei freier Zielwahl werden solche Module bevorzugt. | Hoher Modulschaden und große Einzelimpulse. | Langsamer Takt, höhere Übertreffer- und Verfehlungsgefahr. Kein Bonus auf den Bosskörper. |
| Schutz | Bei einem sonst tatsächlich verbleibenden Hüllentreffer entsteht einmal eine Barriere von 6 % der maximalen Spielerhülle. Sie hält höchstens 2 s oder bis sie verbraucht ist. Aktivierungsabstand 8 s. | Kann einen Teil eines schweren Treffers oder einer kurzen Folge aufnehmen. | Kein Angriff, keine Heilung. Greift bei vollständig abgewehrtem Schaden nicht. |
| Stör | Ein schadensloser Impuls verschiebt den Beginn der nächsten noch nicht angekündigten, geeigneten Attacke einmal um 2,0 s bei Normalgegnern oder 1,2 s bei Bossen. Schusstakt 14 s. | Ein gezielt späterer Angriff schafft Zeit zum Ausweichen oder für den Schildimpuls. | Keine Unterbrechung laufender Angriffe. Ziele ohne geeigneten Wartetimer bleiben unbeeinflusst. |
| Technik | Manuell gewählter Systemimpuls für Schild, verfügbares Ausweichen oder begrenzte Reparatur. Eine Systemladung pro Einsatz, 16 s gemeinsame Sperre. | Belohnt erfolgreiche manuelle Entscheidungen und ermöglicht eine passende Unterstützung für die Situation. | Kein Angriff, begrenzte Ladungen und Reparatur. Kein Ersatz für freigeschaltete Fähigkeiten. |

Jäger, Bomber und Belagerung nutzen eigene, vorhandene Schusstimer. Für die spätere Darstellung sind unterschiedliche Silhouetten und Schussbilder vorgesehen. Der Jäger erhält eine kurze gerichtete Spur, der Bomber einen sichtbaren Einschlagradius, die Belagerungsdrohne einen breiten langsamen Impuls. Schutz zeigt die begrenzte Barriere, Stör den verschobenen Angriffszeitpunkt und seine Zielsperre. Technik zeigt die gewählte Verbindung zum Schild-, Antriebs- oder Reparatursystem. Die Grafiken entstehen in einer eigenen Etappe.

### 2.2 Treffer, Schutz und Abklingzeiten

**Bomber:** Die Fläche wird genau einmal am ersten gültigen Einschlag ausgelöst. Das Hauptziel und jedes weitere Ziel können pro Einschlag höchstens einmal getroffen werden. Bei mehreren Bossmodulen zählen Körper und Module für die Flächenbegrenzung als derselbe Boss. Ein separat gezielt getroffenes, gültiges Modul bleibt nach den bestehenden Regeln angreifbar. Die zwei Nebenziele werden nach Abstand gewählt. Nebentreffer würfeln keinen Krit, erhalten keinen D5-/D9-/K1-Situationsbonus und lösen weder eine weitere Explosion noch K8, K10 oder D10 aus. Ein Fehlschuss erzeugt keine Fläche. Die Sprengspitze des Arsenals bleibt auf die Hauptwaffe beschränkt.

**Belagerung:** Der gewählte Bonus beträgt 40 % des Rohschadens bei einem direkten Treffer auf ein lebendes, angreifbares Bossmodul. Das ergibt 3,08 × d je Modulschuss bei 2,20 × Tᵢ. Körper, normale Gegner und zusätzliche Effekte erhalten keinen Bonus. Die vorhandene Modulpanzerung, Immunität, Phasenregeln und Krit-Verarbeitung gelten weiter. Ein Treffer wird entweder dem Modul oder dem Körper zugeordnet. Der Modulbonus erzeugt keinen zweiten Treffer und wirkt nicht auf K8, K10 oder D10. Bei fehlendem geeigneten Modul gilt die normale Zielwahl. Bereits unterwegs befindliche Projektile behalten ihre Trefferidentität.

**Alternative Panzerungsdurchdringung:** Geprüft wurde eine Reduktion der ausdrücklich ausgewiesenen Modul-Schadensreduktion um 25 % ihres Werts. Bei Modul-DR 0,20 / 0,60 / 0,80 ergeben sich bei identischem Grundtakt für Jäger 0,80 / 0,40 / 0,20 × d je Tᵢ, für die Durchdringungsvariante 0,85 / 0,55 / 0,40 × d je Tᵢ und für den 40-%-Modulbonus 1,12 / 0,56 / 0,28 × d je Tᵢ. Die Durchdringung wäre bei hoher Modul-DR stärker und würde bei niedriger DR wenig helfen. Der Modulbonus wird gewählt, weil sein Nutzen an zerstörbare Module gebunden und leichter vorhersehbar ist. Bosskörper- und Schildreduktion werden nicht umgangen. Bei einem Modul ohne eigene DR gilt weiterhin die vorhandene Rückfallregel auf die Boss-DR. Die Werte sind Modellwerte ohne Krits, Situationsboni oder Übertreffer.

**Schutz:** Die Barriere wird erst nach vorhandener Schadensreduktion und bereits greifender Abwehr für den verbleibenden Hüllenschaden geprüft. Sie nimmt von diesem Rest höchstens ihre verbleibende Kapazität auf. Keine Stapelung, Auffüllung, Reflexion oder Umwandlung in Heilung. Die Sperre beginnt bei Aktivierung. Ohne verbleibenden Schaden wird weder die Barriere noch ihre Sperre ausgelöst. Die Reihenfolge mit bestehenden Schild- und Bastionseffekten ist vor Implementierung durch einen gemeinsamen Schadenspfad zu prüfen. Obergrenze im dauerhaften Idealfall 0,06 × maximale Hülle / 8 s. Das sind 0,75 % der maximalen Hülle pro Sekunde.

**Stör:** Reichweite wie bei der vorhandenen Drohne, vorgeschlagene Impulsgeschwindigkeit 600 px/s. Der Schusstakt von 14 s beginnt beim Abschuss, auch bei einem Fehlschuss. Der Impuls verursacht keinen Schaden. Beim Einschlag werden Ziel, Phase und Sperre erneut geprüft. Bei einem gültigen Treffer wird genau ein bestehender Wartetimer bis zum nächsten noch nicht angekündigten Angriff um 2,0 s beziehungsweise bei einem Boss um 1,2 s verlängert. Es wird kein Angriff neu ausgewählt. Die Zuordnung geeigneter Timer muss pro Gegner und Phase ausdrücklich geprüft werden. Fehlt ein solcher Timer, wird kein Impuls gestartet. Vorwarnung, Ausführung, Transformation, Immunitätsfenster und laufende Erholung nach EMP bleiben unverändert.

Pro Ziel gilt ab erfolgreicher Störung eine gemeinsame Sperre von 12 s bei Normalgegnern und 18 s bei Bossen. Ein Boss zählt einschließlich aller Module als ein Ziel. Es gibt höchstens eine offene Verzögerung je Ziel. Die Sperre gilt über Formwechsel hinweg. Eine Transformation verwirft eine noch offene Verzögerung und erhält die Zielsperre. Während einer bestehenden EMP-Unterbrechung oder ihrer Zielsperre wirkt Stör nicht. Unterbricht EMP danach denselben Angriff, entfällt eine noch offene Störverzögerung ohne Zusatz zur EMP-Erholung. Stör kann keinen begonnenen Angriff abbrechen, keine EMP-Sperre entfernen und keine zusätzlichen Unterbrechungen auslösen. Bestehende EMP-Freischaltungen bleiben unverändert.

**Technik:** Die Drohne stellt einen manuell auslösbaren Systemimpuls bereit. Der Spieler wählt eine von drei Anwendungen. Ein Einsatz kostet eine Systemladung und startet eine gemeinsame Sperre von 16 s. Der Kampf beginnt mit einer Ladung, maximal zwei können gespeichert werden. Die Ladung wird nur bei wirksamer Anwendung verbraucht. Automatische Eingaben lösen keinen Impuls aus. Kein passiver Schadensbonus und keine zusätzliche Drohne.

| Anwendung | Wirkung und Grenze |
| --- | --- |
| Schildwartung | Verkürzt die laufende Schildimpuls-Abklingzeit um höchstens 1,5 s. Erneute Aktivierung frühestens 3,5 s nach Beginn des vorigen Schildimpulses. Dauer und Schadensreduktion bleiben unverändert. |
| Flugsteuerung | Verkürzt die laufende Ausweich-Abklingzeit um höchstens 2,0 s. Erneutes Ausweichen frühestens 6 s nach Beginn des vorigen Ausweichens. Nur bei bereits verfügbarer Ausweichfähigkeit. Keine Änderung an Bewegung oder Immunitätsfenster. |
| Notinstandsetzung | Stellt bis zu 3 % der maximalen Hülle wieder her. Maximal 6 % durch Technik pro Kampf, begrenzt durch fehlende Hülle. Keine Wiederbelebung. Keine zusätzlichen Heilungs-, Überschuss- oder Kaskadenauslöser. |

Für eine Abklingzeit mit Restzeit r und seit Aktivierung vergangener Zeit t gilt r_neu = max(0, r − Verkürzung, Mindestabstand − t). Ohne wirksame Verkürzung ist die jeweilige Anwendung gesperrt. Eine Aktivierung verlängert keinen Timer. Die Systemladungen und die gemeinsame Sperre bleiben bei einem Phasenwechsel erhalten und werden am Kampfende verworfen. Die Technik setzt keine Fähigkeit zurück und beeinflusst EMP, Champion-Fähigkeiten oder die eigene Sperre nicht.

Eine Ladung entsteht durch einen manuell eingesetzten Schildimpuls mit tatsächlich verhindertem Schaden, ein manuelles Ausweichen mit tatsächlich vermiedenem Treffer oder den ersten direkten Hauptwaffentreffer auf ein vom Spieler gezielt ausgewähltes Ziel innerhalb von 2 s nach der Auswahl. Die Zielbestätigung zählt höchstens einmal je Gegner oder Bossmodul pro Kampf. Ein Schild- oder Ausweichereignis zählt höchstens einmal je Aktivierung. Über alle Quellen gilt mindestens 5 s Abstand zwischen zwei Ladungsgewinnen. Automatische Hilfen, periodischer Schaden, Neben- und Fertigkeitstreffer sowie Ladungen aus Technik selbst zählen nicht. Bei voller Speicherung verfällt nur der neue Ladungsgewinn. Der Spieler kann Schild und Zielauswahl auch ohne Nexus-SP nutzen.

## 3. Fünf Interior-Stufen

Die Stufen setzen den jeweiligen Rumpf und die vorherige Interior-Stufe voraus. Es gibt keine zusätzlichen Pflicht-SP oder Forschungsvoraussetzungen. Die Preise sind vorläufige Einmalpreise für den Raum. Bestehende Werftpreise und Modulstufen bleiben unverändert.

| Stufe | Rumpf | Neue Funktion | Kosten Credits / Cores | Kumuliert | Spätere Außenansicht |
| --- | --- | --- | ---: | ---: | --- |
| I · Einsatzdeck | R8 | Jäger als Standard und Bomber auswählbar | 0 / 0 | 0 / 0 | Hangartor und beleuchtete Startlinie |
| II · Schwerlastbucht | R9 | Belagerung mit eigener Zielwahl für Module | 15.000 / 5 | 15.000 / 5 | Verstärkte Aufnahmen und Zielsensor |
| III · Schutzschleuse | R10 | Schutzdrohne und Anzeige ihrer Restbarriere | 45.000 / 12 | 60.000 / 17 | Abschirmungsleitungen |
| IV · Störleitstelle | R11 | Stördrohne und Anzeige der Ziel-Sperrzeit | 120.000 / 25 | 180.000 / 42 | Zusätzliche Sensoren |
| V · Systemverbund | R12 | Technikdrohne mit Systemimpuls und Ladungsanzeige | 300.000 / 50 | 480.000 / 92 | Wartungs- und Energieleitungen |

Ab R8 ist Stufe I kostenlos verfügbar und schaltet Bomber frei. Unter R8 gilt die bestehende Flotte. Bereits gespeicherte überhöhte Altmodule bleiben wirksam. Die neuen Interior-Stufen ändern die Werftgrenzen nicht. Ein vorübergehend nicht verfügbarer Platz behält seine Belegung gespeichert und erzeugt keine Effekte. Eine Rückkehr des Platzes setzt keine Timer zurück.

Für freie Zielwahl gilt die bestehende Formationslogik. Im Keil führt ein gültiges gemeinsames Ziel, im Fächer können offensive Plätze unterschiedliche Ziele wählen. Manuelle Auswahl und gültige Kommandantenmarkierung behalten ihren Vorrang. D3 verzögert die Übernahme, D6 bewahrt Fokus zeitlich begrenzt. Die Belagerungspräferenz greift nur ohne vorrangige Auswahl. Stör sucht geeignete Ziele ohne eine laufende Markierung oder einen Angriff zu überschreiben.

Der vorhandene Hangar-Anker liegt in den Metadaten unter ship_assets/modular_v1/hull_08 bis hull_12. Die Canvas-Koordinaten sind R8 (811,843), R9 (785,779), R10 (786,710), R11 (706,889) und R12 (809,770). Die geplanten Außenansichten nutzen die Koordinatentransformation des modularen Renderers und der Schiffsmap. Überdeckung und konkrete Masken bleiben der Grafikabnahme vorbehalten.

## 4. Zusammenspiel mit Nexus und Bestand

| System | Vorgesehene Wechselwirkung |
| --- | --- |
| D1 / D4 | Bestehende Leihe und Platzgrenze bleiben. D1-Schadensbonus und blockierte D4-Plätze wirken nur auf offensive Direkttreffer und die daraus abgeleiteten Bomber-Nebentreffer. Unterstützung erhält keinen Schadensbonus. |
| D2 / Logistik L10 | Bestehende Frequenzänderungen einmal auf offensive Takte anwenden, mit dem vorhandenen gemeinsamen Deckel. Schutz, Stör und Technik behalten ihre eigenen Sperrzeiten. L10 setzt keine Drohnentimer zurück. |
| D3 / D6 | Bestehende Zielübernahme und Fokusgedächtnis gelten für offensive Ziele. Die Stördrohne wählt ein eigenes gültiges Ziel mit geeignetem Timer. Zielwechsel erneuern weder Wirkung noch Sperre. |
| D5 / D9 / K1 | Bei Drohnen gilt die bestehende Situationsgruppe mit maximal 45 % für offensive Direkttreffer. Bomber-Nebentreffer und Unterstützungsaktionen erhalten sie nicht. Die Hauptwaffe bleibt unverändert. Keil und Fächer bleiben funktional verschieden. |
| D7 | Abfangen bleibt auf abfangbare Projektile und seinen vorhandenen Takt begrenzt. Vorgeschlagen ist mindestens eine aktive offensive Drohne als Voraussetzung. Die Schutzbarriere fängt keine Projektile ab. Ein Projektil darf nur einmal abgefangen werden. |
| D8 / D10 | D8 bündelt nur fällige offensive Schüsse, ohne weitere Schüsse zu erzeugen. D10 bleibt auf ein Paket je gültiger Staffel mit 8 s Sperre begrenzt. Als Schutz vor einer unveränderten Vollflotten-Referenz bei vielen Unterstützern wird für dieses Paket Pᴅ = P × offensive Plätze / aktive Plätze vorgeschlagen. Bei null offensiven Plätzen entfällt der Auslöser. |
| K2 / K8 / K10 | K2 behält seine bestehende Skalierung ausgerüsteter Champions. K8 und K10 behalten ihre Auslösebedingungen. Bei einem von einer Drohne ausgelösten Paket soll derselbe Faktor offensive Plätze / aktive Plätze einmal gelten. Hauptwaffen-Auslöser bleiben unverändert. Nebentreffer, Schutz und Unterstützung lösen keine Pakete aus. |
| Bäume Bastion und Überleben | Bastion und Schildimpuls verarbeiten Schaden weiterhin über ihre bestehenden Pfade. Technik verkürzt nur auf ausdrückliche Auswahl den Schild- oder Ausweich-Timer oder repariert begrenzt. B4 ändert die bestehende Schild-Abklingzeit, die Technikgrenzen bleiben bestehen. U2-Reparatur und weitere Heilung bleiben getrennt. Schutz erzeugt keine Heilung, keinen Reflexionsschaden und keine zusätzliche Auslösung. |

| Champions / Sammlung / Legacy | Ausgerüstete Schadensbeiträge und Sammlung bleiben im Grundwert. Eigene Champion-Fähigkeiten und bestehende Reparatur- und Abfangeffekte behalten ihre Regeln. Legacy verwendet dieselben Typen mit seinen bisherigen Grundwerten und Timern. Legacy- und v2-Boni werden nicht gleichzeitig verrechnet. |

Die Pᴅ-Begrenzung ist eine neue Konzeptentscheidung für die spätere Umsetzung. Bei einer rein offensiven Flotte bleibt Pᴅ gleich P. Bei drei offensiven von sechs aktiven Plätzen beträgt Pᴅ die Hälfte. Die Hauptwaffe verändert diese Regel nicht. Der Ursprung eines Pakets muss beim Auslösen feststehen, damit Folgeeffekte den Faktor weder umgehen noch doppelt anwenden.

Ein bestehender rechnerischer Spitzenfall bleibt für die Einordnung wichtig. Bei H7, D1 Rang 3, D2 Rang 3, D4 Rang 2, Reaktor 1 und ohne Sammlung ergibt sich der Schadensfaktor 1,23 und der Frequenzfaktor 1,15. Mit D5 Rang 2 im Keil, gültigem D9-Fokus und K1 Rang 3 kommen 0,27 Situationsbonus hinzu. Das ergibt bei durchgehend gültigem Ziel ungefähr 1,80 × den ungeskillten Referenzschaden pro Zeit (1,23 × 1,15 × 1,27). Diese Spitze setzt sechs offensive Drohnen und gleiche Trefferquoten voraus.

A1, A2, A3, A4, A5, A6, A7, A8, A9 und A10 bleiben auf die Hauptwaffe beschränkt. Insbesondere verändern Reichweite, Zusatzprojektile, Durchschlag und Sprengspitze die neuen Drohnentypen nicht. K4 verlängert eine bestehende Markierung nach seinen Regeln. K3, K6, K7 und K9 bleiben bei Ausweichen, EMP und Gegenmanöver. Stör erhält dadurch keine zusätzliche Unterbrechung. B1–B10 behalten ihre vorhandenen Schutz-, Reflexions- und Auslösepfade. U2 verwendet weiter seinen unabhängigen Reparaturtakt, U5 dessen Triage, U8 den eigenen Schadensimpuls. Die Technikdrohne löst diese Effekte nicht aus. L1–L9 behalten ihre Wirtschafts- und Kampfregeln. L10 beeinflusst die offensive Kadenz im vorhandenen Frequenzdeckel. Weder L5 noch andere P-basierte Effekte erhalten durch die neuen Typen zusätzliche Auslöser.

### 4.1 Missbrauchsgrenzen

- Unterstützer belegen reguläre Plätze. Pro Typ gilt eine Einheit, unabhängig von D4. Alle Timer hängen an der Simulationszeit und bleiben bei Umkonfiguration und Raumwechsel erhalten.
- D7 und Schutz werden im bestehenden Schadenspfad in fester Reihenfolge verarbeitet. Ein bereits abgefangenes Projektil erzeugt keinen weiteren Schutzwert.
- Stör verzögert höchstens eine noch nicht angekündigte Attacke je erfolgreichem Impuls. Ein Boss ist ab erfolgreicher Störung mindestens 18 s gegen weitere Störimpulse gesperrt. Die einmalige Verschiebung beträgt höchstens 1,2 s. Die Störlogik verändert keine laufenden Angriffe oder EMP-Sperren.
- Reparatur und Barriere bleiben getrennt. Weder Heilung noch Schutz können über die maximale Hülle hinaus gespeichert werden. Technik hat 16 s gemeinsame Sperre, höchstens zwei Ladungen und ein Reparaturlimit von 6 % pro Kampf.
- Beim Ende eines Kampfes werden temporäre Effekte entfernt. Innerhalb desselben Kampfes dürfen Formations- und Zielwechsel, Slotänderungen oder Feuerpause keine neuen Schüsse, Ladungen oder Sperrzeit-Resets erzeugen.

## 5. Rechnerischer Flottenvergleich

Die Modellrechnung verwendet sechs aktive Plätze, d = 1, Tᵢ = 1,15 / 1,33 / 1,51 s für i mod 3, keine Boni, keine Panzerung, keine Krits und volle Trefferquote. Alle normalen Gegner stehen innerhalb des Bomberradius. Es gibt drei lebende Ziele ohne Übertreffer. Der Einzelboss hat ein Ziel, die separate Modulspalte ein angreifbares Modul als einziges Ziel. Die Position eines Typs in der Buchstabenfolge entspricht dem Platzindex von 0 bis 5. Schutz, Stör und Technik verursachen keinen direkten DPS.

J = Jäger, B = Bomber, L = Belagerung, S = Schutz, D = Stör, T = Technik.

    Gruppe je Platz: J = 1 / Tᵢ, B = 1,70 / (1,45 × Tᵢ), L = 1 / Tᵢ
    Einzelboss:      J = 1 / Tᵢ, B = 0,60 / (1,45 × Tᵢ), L = 1 / Tᵢ
    Bossmodul:       J = 1 / Tᵢ, B = 0,60 / (1,45 × Tᵢ), L = 1,40 / Tᵢ

| Flotte | Gruppen-DPS | Bosskörper-DPS | Bossmodul-DPS | Erste Trefferwelle Gruppe / Körper |
| --- | ---: | ---: | ---: | ---: |
| JJJJJJ | 4,567 | 4,567 | 4,567 | 6,0 / 6,0 |
| JJJJJL | 4,567 | 4,567 | 4,832 | 7,2 / 7,2 |
| JJJJLL | 4,567 | 4,567 | 5,133 | 8,4 / 8,4 |
| JJJBBB | 4,961 | 3,229 | 3,229 | 8,1 / 4,8 |
| JJBBLL | 4,831 | 3,669 | 4,235 | 9,8 / 7,6 |
| JJJJJS | 3,905 | 3,905 | 3,905 | 5,0 / 5,0 |
| JJJJJD | 3,905 | 3,905 | 3,905 | 5,0 / 5,0 |
| JJJJJT | 3,905 | 3,905 | 3,905 | 5,0 / 5,0 |
| JJJSDT | 2,284 | 2,284 | 2,284 | 3,0 / 3,0 |
| JJJLST | 3,153 | 3,153 | 3,501 | 5,2 / 5,2 |
| JJBLSD | 3,267 | 2,765 | 3,113 | 5,9 / 4,8 |
| BBBLLS | 4,299 | 2,566 | 3,215 | 9,5 / 6,2 |



Die erste Trefferwelle ist die Summe je eines Treffers pro offensivem Platz, ohne Flugzeit oder versetzte Startzeiten. Gegen eine dichte Dreiergruppe liegt JJJBBB rund 8,6 % vor sechs Jägern, gegen den Einzelboss rund 29,3 % dahinter. JJJJLL gewinnt im Modell am Bossmodul 12,4 % gegenüber sechs Jägern. Der Vorteil entfällt am Körper und nach der Modulzerstörung. Panzerung, Krits, kurze Öffnungen, Flugzeit und Übertreffer können die tatsächliche Rangfolge verändern.

### 5.1 Opportunitätskosten der Unterstützung

Ein Ersatz des letzten Jägers durch S, D oder T senkt den idealen Einzelschaden von 4,567 auf 3,905 d/s. Das sind 14,5 % weniger DPS und etwa 17,0 % mehr Zeit bis zum Sieg bei gleicher Zielhülle. Drei Unterstützer halbieren in der gezeigten Reihenfolge den direkten DPS. Ein Unterstützer ist besonders wertvoll, wenn sein tatsächlicher Nutzen die längere Gefechtszeit aufwiegt.

- **Schutz:** Höchstens 6 % der maximalen Hülle je 8 s, sofern ein geeigneter Treffer anliegt. Ungenutzte Barriere verfällt.
- **Stör:** Bei einem beispielhaften Angriffstakt von 4 s verschiebt ein erfolgreicher Impuls genau einen Bossangriff auf 5,2 s. Das sind für dieses Intervall 30 % mehr Abstand. Die Sperre von 18 s begrenzt die Anwendung. Die Verzögerung verhindert für sich allein keinen Schaden. Ihr Wert entsteht, wenn das zusätzliche Zeitfenster eine Abwehr erlaubt oder der Kampf vor dem verschobenen Angriff endet.
- **Technik:** Ein Einsatz kann 1,5 s Schild- oder 2,0 s Ausweich-Abklingzeit sparen oder höchstens 3 % Hülle reparieren. Mit 16 s gemeinsamer Sperre können diese Wirkungen nicht gleichzeitig genutzt werden. Die Reparatur endet bei insgesamt 6 % pro Kampf.

Ein Beispiel ohne Flugzeit und Panzerung verwendet 60 × d Zielhülle. Sechs Jäger benötigen rechnerisch 13,14 s, fünf Jäger mit einem Unterstützer 15,36 s. Bei angenommenen 2 % Hüllenschaden pro zusätzlicher Sekunde verursachen die 2,23 s Mehrzeit rund 4,46 % zusätzliche Hüllenbelastung. Eine vollständig genutzte Schutzbarriere von 6 % könnte diese Mehrlast um 1,54 Prozentpunkte übertreffen. Eine einzelne 3-%-Reparatur deckt sie in diesem Beispiel nicht. Eine rechtzeitig verkürzte Abwehr kann dagegen einen schweren Angriff vermeiden. Alle Aussagen hängen von tatsächlich getroffenen, abgewehrten und vermiedenen Angriffen ab.

Zwei illustrative Situationen verwenden dieselben 60 × d und dieselbe Zusatzbelastung von 4,46 % Hülle. Ein ansonsten 8 % Hülle kostender Treffer trifft bei 10,4 s, der Schild wäre erst bei 10,8 s bereit. Verschiebt Stör die noch nicht angekündigte Attacke um 1,2 s und ist der Ablauf danach unverändert, kann der Spieler den Schild rechtzeitig einsetzen. Bei 75 % Reduktion bleiben 2 % Hüllenschaden. Alternativ kann Technik mit vorhandener Ladung und laufender Abklingzeit 1,5 s vor Schildbereitschaft den Schild früh genug für den ursprünglichen Treffer bereitstellen. In beiden Fällen beträgt die mögliche Ersparnis 6 Prozentpunkte Hülle und nach Abzug der angenommenen Mehrlast 1,54 Prozentpunkte. Ohne passende Zeitfenster, Ladung oder gültigen Timer entfällt dieser Vorteil. Die Beispiele setzen voraus, dass der Spieler ohne die jeweilige Drohne den Treffer nicht anderweitig vermeidet.

### 5.2 Nexus und mögliche dominante Kombinationen

Bei H7, D1 Rang 3, D2 Rang 3, D4 Rang 2, Reaktor 1 und ohne Sammlung ergibt sich der bisherige Spitzenfaktor 1,23 × 1,15. Mit D5 Rang 2, D9 und K1 Rang 3 kommen situationsabhängig 1,27 hinzu. Der Modulbonus der Belagerung ergibt bei gültigem Direkttreffer zusammen ungefähr 2,515 × ungeskillten Referenzschaden pro Zeit (1,23 × 1,15 × 1,27 × 1,40). Der Bonus wirkt nur auf Modul-Direkttreffer. Bei maximal 0,45 Situationsbonus beträgt dessen eigener kombinierter Faktor 1,40 × 1,45 = 2,03 vor weiteren Grundwerten. Modulverfügbarkeit und tatsächliche Treffer begrenzen diesen Vorteil.

D8 bündelt nur fällige offensive Schüsse. D10 und von Drohnen ausgelöste K8-/K10-Pakete behalten die Begrenzung Pᴅ = P × offensive Plätze / aktive Plätze. Bei fünf von sechs offensiven Plätzen sind das 83,3 % von P, bei drei von sechs 50 %. Hauptwaffen-Auslöser und andere bestehende Fähigkeiten bleiben getrennt. D7 bleibt Abfangschutz und kombiniert sich nicht zu einem zweiten Abfangereignis. D2 und L10 verändern keine Unterstützer-Sperren. B4 ändert den Ausgangswert für Schildwartung, K3 den verfügbaren Ausweichtakt. U2/U3/U6 und L9 erhalten aus der Technik-Reparatur keine zusätzlichen Auslöser. Bestehende automatische Fähigkeiten erzeugen keine Technik-Ladungen.

Technik kann über tatsächlich früher nutzbare Schilde indirekt weitere bestehende Bastion-Auslöser ermöglichen. B5 und B6 behalten ihre Energie- und Reflexionsgrenzen, B9 sein Präzisionsfenster. Eine nutzbare Technik-Verkürzung von 1,5 s je 16 s ergibt höchstens 6 s eingesparte Schild-Abklingzeit in 60 s bei vier Einsätzen. Das garantiert keine vier zusätzlichen Schilde. Ein früheres manuelles Ausweichen kann mit vorhandenen K-Fähigkeiten zusammenwirken. K10 behält seine bestehenden Bedingungen. Auslösen durch Technik selbst oder zusätzliche Ladungen aus Skillfolgen sind ausgeschlossen.

### 5.3 Abstrakte Ereignissimulation

Eine deterministische Simulation prüft die zeitlichen Folgen der vorgeschlagenen Regeln. Sie verwendet einen isolierten Rechenablauf außerhalb des Spielrenderers und keine echten Kampfdaten. Das ist keine Messung im regulären PvE-Pfad. Die Werte hängen stark von den folgenden Annahmen ab.

- Sechs Plätze, d = 1, keine Krits oder Nexus-Boni, keine Hauptwaffe, volle Trefferquote und keine Flugzeit. Erste Treffer erfolgen nach dem jeweiligen Schussintervall. Die Plätze werden bei Gleichzeitigkeit nach Index abgearbeitet. Übertreffer verfallen.
- Szenario A hat einen Bosskörper mit 60 × d und 25 % DR. Szenario B hat 80 × d Körper mit 25 % DR und ein zuerst angegriffenes Modul mit 16 × d und 55 % Modul-DR. Szenario C hat 100 × d Körper und 30 % DR.
- Der Boss beginnt bei 2 s seinen ersten Angriff. Der Treffer folgt 1 s später. Der nächste Angriff beginnt 4 s nach Beginn des vorigen, in C nach 3,2 s. Ein Treffer kostet in A 13 %, in B 15 % und in C 20 % der maximalen Spielerhülle vor Schild. Sonstige Abwehr, Heilung und Ausweichen bleiben aus.
- Die Simulation schreitet in 0,01 s voran. Der Spieler setzt den Schild 0,2 s vor dem Treffer ein, falls bereit. Er hält 1,15 s, hat 5 s Abklingzeit und reduziert 75 %. Technik verkürzt bei dieser Entscheidung den Timer, wenn höchstens 1,5 s fehlen und mindestens 3,5 s seit der letzten Aktivierung vergangen sind. Ohne solche Gelegenheit nutzt sie Notinstandsetzung bei höchstens 35 % Resthülle und ohne bereits begonnenen Treffer in den nächsten 2 s. Sie verwendet nur Ladungen aus Startbestand und tatsächlich genutztem Schild. Die simulierte Zielauswahl und das Ausweichen erzeugen keine Ladungen.
- Stör versucht ab 0,8 s eine Verzögerung, sobald der nächste Angriff noch mindestens 0,25 s auf seinen Beginn wartet und die Zielsperre abgelaufen ist. Es verschiebt diesen Beginn um 1,2 s. Die Schutzbarriere greift nach dem Schild gemäß den Regeln in Abschnitt 2.2. Bei Ende von Körperhülle oder Spielerhülle stoppt der Lauf.

| Flotte | A Siegzeit / Resthülle | B Siegzeit / Resthülle | C Niederlage nach |
| --- | ---: | ---: | ---: |
| JJJJJJ | 18,12 s / 67,5 % | 31,92 s / 25,0 % | 25,40 s |
| JJJJJL | 18,40 s / 67,5 % | 31,92 s / 25,0 % | 25,40 s |
| JJJJLL | 18,40 s / 67,5 % | 31,71 s / 25,0 % | 25,40 s |
| JJJBBB | 25,30 s / 51,3 % | 45,03 s / 2,5 % | 25,40 s |
| JJJJJS | 21,14 s / 74,0 % | 37,24 s / 40,0 % | 31,80 s |
| JJJJJD | 21,14 s / 67,5 % | 37,24 s / 25,0 % | 27,80 s |
| JJJJJT | 21,14 s / 74,0 % | 37,24 s / 43,8 % | 28,60 s |
| JJJSDT | 35,65 s / 67,5 % | 63,25 s / 42,3 % | 37,40 s |
| JJJLST | 26,45 s / 80,5 % | 45,30 s / 58,8 % | 31,80 s |

In B trifft die Belagerung das Modul stärker, spart mit zwei Plätzen durch ganzzahlige Schussfolgen hier nur 0,21 s gegenüber sechs Jägern. In A und B schafft Technik mit fünf Jägern durch zusätzliche nutzbare Schildfenster mehr Resthülle bei längerer Siegzeit. Stör verschiebt in A und B jeweils zwei Angriffe, ohne in diesem Beispiel die Resthülle zu verbessern. In C überlebt Schutz länger, erreicht unter den gewählten Bedingungen aber ebenso wenig einen Sieg. Diese Ergebnisse sind sensitiv gegenüber Angriffstakt, Trefferquote, Steuerung und zusätzlichem Hauptwaffenschaden.

### 5.4 Grenzen der Prüfung

Die Zahlen sind Modellwerte und keine gemessenen Ergebnisse des regulären Spiels. Die Ereignissimulation bildet nur die beschriebenen Annahmen ab. Die neuen Typen, Zielsperren und Systemimpulse sind noch nicht im Spiel implementiert. Die vorhandenen Kampfsimulationen können deren tatsächliche Wirkung deshalb noch nicht belegen. Für eine spätere Prüfung sind gleiche Seeds mit Einzelboss, geöffneten und geschlossenen Modulen, drei bis sechs normalen Gegnern, getrennten Gruppen und kurzen Angriffsfenstern vorgesehen.

Dabei sind 0 SP, Drohnenkommando, Kombinationen mit Kommandant/Bastion/Überleben/Logistik, Legacy und Altprofile zu vergleichen. Zu erfassen sind Quellen-DPS, Modulzerstörungszeit, Übertreffer, tatsächlich verschobene und vermiedene Angriffe, durch Technik gewonnene und verbrauchte Ladungen, gewonnene Abwehrzeit, wirksame Heilung, Resthülle und Kampfdauer. Besonders zu prüfen sind wiederholte EMP-Versuche, Formenwechsel, leere oder volle Ladungen, B4 sowie L10. Keine dieser Modellrechnungen belegt eine universell beste Flotte.



## 6. Wirtschaftliche Einordnung

Die vorläufige Verteilung umfasst 480.000 Credits und 92 Data Cores. Stufe I ist kostenlos. Stufe V bindet 300.000 Credits und 50 Cores. Das entspricht 62,5 % der Credits und 54,3 % der Cores des Vollausbaus. Die übrigen bezahlten Stufen kosten zusammen 180.000 Credits und 42 Cores. Die Wahl der Belegung kostet keine Ressourcen.

Im [Preismodell](../economy_pricing.py) kosten R8 bis R12 26.000 / 42.000 / 65.000 / 350.000 / 900.000 Credits. Der Hangar verlangt auf R8 keinen Zusatzkauf. Die Stufenkosten für II bis V entsprechen etwa 35,7 / 69,2 / 34,3 / 33,3 % des jeweils zugehörigen Rumpfpreises. Ein Spieler kann die Grundtypen Jäger und Bomber sofort auf R8 nutzen. Die Technikdrohne bleibt mit 300.000 Credits und 50 Cores ein eigenständiges Langzeitziel.

Der vorhandene [Wirtschaftslauf](../artifacts/BAL0608_refined.json) mit ausgewogener Strategie und Seed 1901 weist nach Fortschrittsabschnitten folgende Bruttoeinnahmen aus. Der Lauf enthält Wiederholungen und Offline-Erträge. Er enthält keine Interior-Hangar-Käufe.

| Abschnitt | Credits brutto | Cores brutto | Bedeutung |
| --- | ---: | ---: | --- |
| S1–3 | 18.002 | 148 | Frühphase |
| S4–6 | 47.470 | 143 | Kumuliert 65.472 Credits |
| S7–10 | 65.925 | 164 | Kumuliert 131.397 Credits |
| S11–15 | 702.084 | 500 | Einschließlich Wiederholungen und Offline-Erträgen |
| Gesamt | 833.481 | 955 | Historischer Modelllauf ohne Interior-Käufe |

Im selben Lauf wurden 825.999 Credits ausgegeben, am Ende blieben 7.482 Credits und 950 Cores. Der Vollausbau entspricht 57,6 % seiner Bruttoeinnahmen. Bis S10 reicht die Bruttosumme von 131.397 Credits für die kumulierten 60.000 Credits bis Stufe III. Andere Käufe können die Finanzierung dennoch verzögern. Für die kumulierten 180.000 Credits bis IV reicht diese Bruttosumme noch nicht. Die 92 Cores wären in diesem Lauf grundsätzlich durch Einnahmen gedeckt, davon stammt ein großer Teil aus aktiven Belohnungen und Drops. Die passive Obergrenze von fünf Cores pro 24 h würde bei ausschließlich passivem Erwerb mindestens 19 Vergütungsfenster für 92 Cores erfordern. Für die 50 Cores der Stufe V allein wären es mindestens zehn Fenster.

### 6.1 Finanzierungsszenarien

Für eine einfache Sensitivität seien nach allen anderen Käufen 10.000 / 30.000 / 60.000 Credits und 2 / 5 / 10 Cores je aktiver Stunde verfügbar. Diese Überschüsse sind Rechenannahmen und keine gemessenen Einkommensraten. Die Zeiten für beide Ressourcen laufen parallel. Die längere Zeit begrenzt den Kauf.

| Freier Überschuss pro Stunde | Für 480.000 Credits | Für 92 Cores | Gemeinsames Minimum |
| --- | ---: | ---: | ---: |
| 10.000 Credits / 2 Cores | 48 h | 46 h | 48 h |
| 30.000 Credits / 5 Cores | 16 h | 18,4 h | 18,4 h |
| 60.000 Credits / 10 Cores | 8 h | 9,2 h | 9,2 h |

Rumpfvoraussetzungen und zeitlich schwankende Belohnungen können die tatsächliche Dauer verlängern. Bei rein passiven Cores gelten die täglichen Grenzen zusätzlich. Der vorhandene Lauf enthält keine der vier bezahlten Interior-Stufen. Er belegt daher keine tatsächlichen Kaufzeitpunkte. Eine spätere Wirtschaftssimulation muss die Stufen als konkurrierende Ausgaben einbeziehen und die Zeitpunkte, Modulstände und Restbudgets ausweisen.



## 7. Bestandsschutz und nächste Entscheidungen

Altprofile erhalten ohne Zusatzkauf die Standardbelegung. Gespeicherte Werftstufen und bestehende Drohnenzahlen bleiben erhalten, auch oberhalb neuer Rumpfgrenzen. Leih- und reguläre Drohne werden beim Wechsel zu H2 eindeutig getrennt. Für jede Interior-Stufe und jeden Platz ist später eine profilbezogene Speicherung vorgesehen. Unbekannte oder gesperrte Typen fallen sicher auf Jäger zurück, bis der gespeicherte Typ wieder verfügbar ist. Bestehende Ressourcen werden nicht verändert.

Vor einer Umsetzung sind die Zuordnung geeigneter Angriffswartetimer pro Bossphase, die gemeinsame Stör-/EMP-Sperrlogik und die Technik-Ereignisse zu prüfen. Kampfpfad, Flottenlaufzeit und modularer Schiffsrenderer bleiben die gemeinsamen Anbindungen. Für die Technik werden lediglich typbezogene Zustände, ein manuelles Auswahlereignis und begrenzte Ereigniszuordnungen im bestehenden Kampfpfad benötigt. Legacy und v2 nutzen jeweils ihre bestehenden Werte. Heilung und Abklingzeitänderungen dürfen keine neuen rekursiven Auslöser erzeugen. Insbesondere D10, K8/K10, B4 sowie zusätzliche Bastion-Auslöser durch einen späteren Schildimpuls sind in den vorgesehenen Vergleichstests zu prüfen. Die sechs visuellen Typenmerkmale und die Außenansicht bleiben eine spätere Produktionsaufgabe.

Dieses Dokument enthält die ursprüngliche Bestandsanalyse und Konzeptrechnung. Die folgende Ergänzung dokumentiert die Umsetzung.

## 8. Implementierungsstand

Der Interior-Hangar verwendet fünf profilbezogene Stufen. Rang I ist ab R8 kostenlos verfügbar. Die weiteren Ränge setzen den vorherigen Rang und R9 bis R12 voraus. Die Kosten betragen 15.000/5, 45.000/12, 120.000/25 und 300.000/50 Credits/Cores. Insgesamt sind es 480.000 Credits und 92 Cores.

Die sechs Rollen und ihre Grenzen stehen zentral in [interior_hangar.py](../interior_hangar.py). Bis zu sechs vorhandene Plätze lassen sich außerhalb des Kampfes kostenlos belegen. Bomber sind auf drei, Belagerung auf zwei und die drei Unterstützungsrollen auf je eine Einheit begrenzt. Ein belegter inaktiver Platz kann beim ausdrücklich angezeigten Tausch mit einem aktiven Platz getauscht werden. Die Werftkapazität und die D4-Grenze bleiben maßgeblich. Eine H1-Leihdrohne bleibt Jäger. Altprofile beginnen mit Jägern und behalten alle vorhandenen Module und Ressourcen.

- Bomber lösen höchstens zwei einmalige Nebentreffer innerhalb von 90 Einheiten aus. Belagerung erhält den Bonus nur bei einem tatsächlichen Modul-Direkttreffer.
- Schutz greift nach vorhandener Abwehr auf den verbleibenden Schaden zu. Die Barriere hält höchstens 2 s, umfasst 6 % der maximalen Hülle und hat 8 s Sperre.
- Stör verlängert nur einen geeigneten, noch nicht angekündigten Wartetimer. Gemeinsame Zielsperren und EMP bleiben erhalten. Spire Walker und Dragon besitzen hier keinen eindeutig zugeordneten einzelnen Wartetimer und erhalten keinen Störimpuls.
- Technik bietet manuelle Schildwartung, Flugsteuerung bei freigeschaltetem Ausweichen und Notinstandsetzung. Startbestand eine Ladung, maximal zwei, gemeinsame Sperre 16 s und 5 s Mindestabstand beim Ladungsgewinn. Reparatur ist auf 3 % je Einsatz und 6 % je Kampf begrenzt. Direkte Zielbestätigung zählt höchstens einmal je Ziel innerhalb von 2 s nach manueller Auswahl.
- D8 bündelt nur fällige offensive Schüsse. D10 und von Drohnen ausgelöste K8/K10-Pakete verwenden den offensiven Platzanteil. D7 bleibt an mindestens eine offensive Drohne gebunden. Die Legacy- und v2-Grundwerte bleiben getrennt.

Die profilbezogenen Ränge und Belegungen werden im vorhandenen Modulspielstand gespeichert. Temporäre Ladungen, Sperren, Barrieren und Effekte werden beim neuen Kampf zurückgesetzt und bei Phasenwechseln erhalten. Die Oberfläche nutzt vorhandene Raumgrafiken und vorläufige, farblich und geometrisch unterscheidbare Drohnenzeichen.

### Prüfung

[Vergleichsauswertung](../artifacts/INT10_HANGAR/vergleich_auswertung.md), [PvE-Vergleiche](../artifacts/INT10_HANGAR/pve_vergleiche.csv), [Nexus-Synergien](../artifacts/INT10_HANGAR/pve_synergien.csv), [Modulfokus](../artifacts/INT10_HANGAR/modul_fokus.csv) und [lange Kämpfe](../artifacts/INT10_HANGAR/lange_kaempfe.csv) enthalten die reproduzierbaren Ergebnisse. Die Läufe nutzen temporäre Daten, Seeds 1729 und 1901, 30 Hz und dieselbe Ausrüstung je Szenario. Die kurzen Läufe sind auf 60 s begrenzt. Die langen Läufe prüfen das Finale bis 180 s. Die Modulfokus-Läufe pausieren die Hauptkanone und wählen die Module gezielt aus. Timer-Verlängerungen sind gesetzte Verzögerungen und keine garantierten vermiedenen Treffer.

[Hangar](../artifacts/INT10_HANGAR/hangar.png), [Ausbau und Sperre](../artifacts/INT10_HANGAR/hangar_ausbau.png), [Drohnen im Kampf](../artifacts/INT10_HANGAR/kampf_drohnen.png) und [Systemimpulse](../artifacts/INT10_HANGAR/kampf_technik.png) sind tatsächliche Pygame-Aufnahmen. Automatisierte Gefechte ersetzen keine manuelle Spielabnahme.

Ausführung aus dem Projektstamm mit `python -B tools/int10_hangar_validation.py --seconds 60`, zusätzlich `--synergies`, `--focus` oder `--long --seconds 180`. Die Pygame-Aufnahmen entstehen mit `--capture`. Der Abschlussbericht entsteht mit `python -B tools/int10_hangar_report.py`.

### Beobachtungen aus den PvE-Läufen

Die 280 automatisierten Läufe umfassen 128 Grundvergleiche, 96 Nexus-Vergleiche, 8 Modulfokus-Läufe und 48 längere Finalkämpfe. Verwendet wurden die Seeds 1729 und 1901 bei 30 Hz. Die kurzen Läufe enden nach spätestens 60 s, die langen nach 180 s. In den CSV-Dateien stehen die einzelnen Ergebnisse und die getrennten Schadensquellen. Die gemeldeten Störsekunden sind Timer-Verlängerungen, keine gemessenen vermiedenen Treffer.

| Finale S15/15 | Build | Siege | Mittlere Zeit | Mittlere Resthülle |
| --- | --- | ---: | ---: | ---: |
| 6 Jäger | ohne Nexus-SP | 0/2 | 81,1 s | 0 % |
| 3 Jäger, Schutz, Stör, Technik | ohne Nexus-SP | 0/2 | 113,1 s | 0 % |
| 3 Jäger, Schutz, Stör, Technik | Drohnenkommando 36 SP | 2/2 | 126,1 s | 3,1 % |
| 3 Jäger, Schutz, Stör, Technik | zusätzlich Bastion 36 SP | 2/2 | 125,9 s | 40,8 % |
| 3 Jäger, Schutz, Stör, Technik | zusätzlich Überleben 36 SP | 2/2 | 120,3 s | 75,6 % |

Die gemischte 36-SP-Flotte verhinderte im Mittel 24.021 Hüllenschaden durch Schutz, setzte 5,5 Störimpulse mit insgesamt 6,6 s Timer-Verlängerung und gewann 7,5 Technikladungen. Die Technik reparierte durchschnittlich 2.714 Hülle. Im gezielten Modulfokus fiel das erste Modul ohne Nexus mit sechs Jägern nach 12,0 s und mit vier Jägern und zwei Belagerungsdrohnen nach 10,9 s. Beide Module fielen nach 21,2 beziehungsweise 19,0 s. Die kleine Stichprobe und die feste automatisierte Steuerung erlauben keine allgemeine Rangfolge der Flotten.

Die vollständige Testsuite bestand mit 755 von 755 Tests in 74 Modulen. Darunter sind 24 gezielte Hangar-Tests. Der [Testbericht](../artifacts/INT10_HANGAR/final_suite/suite_summary.json) enthält die Zusammenfassung.
