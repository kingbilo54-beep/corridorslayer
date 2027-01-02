# Corridor Slayer – Roadmap 2 Backlog

Zurückgestellte Verbesserungen für eine spätere Etappe. Die bestehenden Funktionen und Ansichten bleiben vorerst erhalten.

- Individuelle Drohnenbilder bei der Hangarkonfiguration.
- Sichtbare Raumhintergründe, die erst bei Interaktion durch Konfigurationsfenster bedeckt werden.
- Ein einheitliches Bedienungsprinzip für sämtliche Räume.
- Optischer Feinschliff der Raumgrafiken und Interfaces.

## Spieltest vom 01.01.2027

Alle Punkte sind offen. Die Verweise beziehen sich auf die [Master-Roadmap](MASTER_ROADMAP.md). Die Reihenfolge ist ein Vorschlag für die Bearbeitung.

### Zuerst auf dem Galaxy S22 prüfen

- [ ] **R2-01 · Ruckler im Spiel beseitigen** (TEC-09, TEC-10). Im Spieltest stockt die Darstellung weiterhin. Bildzeiten bei normalen Wellen, vielen Effekten, Bosswechseln und längeren Läufen messen. Dieselben Szenen vor und nach der Korrektur vergleichen. P95 und einzelne lange Frames zusammen mit den sichtbaren Rucklern auswerten. Erst nach flüssigem Praxistest abhaken. [Etappe 1](reports/ROADMAP_2_ETAPPE_01_PERFORMANCE.md) · 0.1.7: isolierter 30-Minuten-Idle-Lauf ohne Absturz, aber 61,3 → 53,8 FPS im Verlauf; Champion- und Boss-Rush-Ruckler und die manuelle Abnahme bleiben offen.
- [ ] **R2-02 · Schrift im gesamten Spiel lesbar machen.** Schrift auf dem Smartphone vergrößern, Leuchten reduzieren und den Kontrast zum Hintergrund sichern. Menüs, Buttons, Werte, Beschreibungen, Kampf und Ergebnisanzeigen auf hellen und dunklen Flächen prüfen. Texte müssen bei normaler Ansicht ohne Zoom lesbar sein, auch bei aktiven Effekten. Auf abgeschnittene Zeilen und Überlappungen achten.

### Bosse

- [ ] **R2-03 · Trefferreaktion nachvollziehbar machen** (BOS-06, BOS-09). Im Spiel bleibt unklar, wann `dmg_taken` ausgelöst wird. Schaden, Lebenspunkte und sichtbare Reaktion bei Einzel- und Dauertreffern, geblockten Treffern, Angriffen und Phasenwechseln vergleichen. Regeln für Auslösung und Vorrang festlegen. Tatsächlicher Schaden muss erkennbar bleiben, auch wenn eine laufende Animation Vorrang hat. Dauerfeuer darf den Boss nicht in einer Trefferschleife festhalten.
- [ ] **R2-04 · Bossanimationen einzeln überarbeiten** (BOS-01 bis BOS-04, BOS-09 bis BOS-11). Pro Boss und Form im echten Kampf Ausrichtung, Größe, Bewegungen, Angriffe, Treffer, Verwandlung und Tod prüfen. Auffälligkeiten je Boss festhalten, korrigieren und Übergänge sowie zeitliche Übereinstimmung von Angriff und Schaden im Spiel abnehmen.

### Spielmodi vereinfachen

- [ ] **R2-05 · Überflüssige Menüs entfernen** (MOD-01 bis MOD-05). Die gemeinsame Moduswahl soll für den Einstieg genügen. Nur erforderliche Entscheidungen vor dem Start zeigen. Details, Rekorde und Einstellungen optional erreichbar halten. Jeden freigeschalteten Modus vom Einstieg bis zur ersten Spielaktion testen.
- [ ] **R2-06 · Endless direkt und automatisch starten** (MOD-01). Einmal Endless auswählen. Der Lauf startet sofort und geht ohne weitere Eingaben von Welle zu Welle weiter. Keine Pflichtmenüs oder Bestätigungen zwischen Wellen. Pause und freiwilliger Abbruch bleiben möglich.
- [ ] **R2-07 · Boss Rush durchgehend auf einem Hintergrund spielen** (MOD-02). Den Hintergrund einmal pro Lauf wählen und über die gesamte Bossfolge beibehalten. Der nächste Boss erscheint ohne Menü, sichtbare Ladepause oder Bildsprung. Eine vollständige Serie auf dem Gerät prüfen.

### Konto und Spielstand

- [ ] **R2-08 · Anmeldung per E-Mail oder Google und Spielstandbindung** (ONL-01 bis ONL-03, ONL-05). Beide Anmeldewege im Spiel anbieten und den vorhandenen lokalen Spielstand mit dem Konto verknüpfen. Nach Abmeldung und erneuter Anmeldung auf einem zweiten Gerät müssen Fortschritt, Ausrüstung und Ressourcen wiederherstellbar sein. Beide Wege testen. Bei abweichenden lokalen und gespeicherten Spielständen keinen Fortschritt ungefragt überschreiben.

### Kampftempo, Endless und Beute

- [ ] **R2-09 · Gegner früher und häufiger erscheinen lassen.** Im normalen Spiel und in Endless die Wartezeit bis zum ersten Gegner, zwischen Gruppen und vor der nächsten Welle verkürzen. Bei identischen Läufen die Zeit ohne angreifbare Gegner vor und nach der Anpassung vergleichen. Nach dem letzten Abschuss soll der Kampf zügig weitergehen. Warnzeiten für Angriffe erhalten.
- [ ] **R2-10 · In Endless mit der Wellenstufe mehr Gegner schicken** (MOD-01). Die Gegnerzahl pro regulärer Welle über den Lauf steigern. Den zusätzlichen Druck durch dichtere Gruppen erzeugen, ohne die Wellen durch weitere Wartezeiten zu strecken. Frühe, mittlere und späte Wellen bei gleichen Startbedingungen vergleichen. Bei hoher Gegnerdichte die Bildzeiten auf dem S22 mitprüfen (R2-01).
- [ ] **R2-11 · Gegnerwerte in Endless mit der Wellenstufe steigern** (MOD-01). Vorhandene Skalierung prüfen und Lebenspunkte sowie Schaden spürbar mit der Welle erhöhen. Für denselben Gegnertyp bei gleichem Startsektor, NG+ und Druck die tatsächlichen Werte in frühen, mittleren und späten Wellen vergleichen. Zusammen mit R2-10 testen, damit die Schwierigkeit nachvollziehbar ansteigt.
- [ ] **R2-12 · Beute am Laufende vergeben und anzeigen** (MOD-01, MOD-06). Am Ende eines Laufs, insbesondere bei Niederlage in Endless, verdiente Beute nach erreichtem Fortschritt ausweisen und gutschreiben. Bestehende Wellenprämien berücksichtigen. Auf dem Ergebnisbildschirm je Beuteart Menge und bereits verbuchte Beträge zeigen. Bei Niederlage und regulärem Ausstieg den tatsächlichen Bestand nach erneutem Laden prüfen. Keine doppelte Auszahlung durch Wiederaufnahme. Beutearten und Mengen noch abstimmen.

### Startbildschirm, Spielwelt und Kampagnenfortschritt

Omniheroes (Spieltest-Screenshot) und Fortress Saga dienen als Referenzen für eine lebendige Spielwelt und kurze Wege. Die bestehende Optik von Corridor Slayer beibehalten, wo sie sich bewährt.

- [ ] **R2-13 · Hintergründe überarbeiten oder ersetzen.** Die vorhandenen Szenen im Spiel mit Schiff, Gegnern und Oberfläche prüfen. Je Motiv entscheiden, ob eine Überarbeitung genügt oder eine neue Illustration nötig ist. Räumliche Tiefe und dezente Bewegung schaffen. Geschosse, Gegner und Texte müssen gut erkennbar bleiben. Auf dem S22 mit R2-01 und R2-02 prüfen.
- [ ] **R2-14 · Idle-Kampf als Startbildschirm** (VIS-01, BAL-07). Beim Öffnen und bei der Rückkehr ins Home ist das eigene Schiff bereits im laufenden Idle-Kampf zu sehen. Den bisherigen visuellen Stil aufgreifen. Die aktuelle Kampagnenstufe lässt sich direkt aus der Szene mit einem Tipp starten. Beim Wechsel zwischen Idle und Kampagne auf doppelte Erträge prüfen.
- [ ] **R2-15 · Aktuelle Stufe und Freischaltung sichtbar machen.** Eine kompakte Route zeigt den aktuellen Sektor, die spielbare Stufe und das nächste Ziel. Nach einem Sieg bewegt sich die Markierung zur neu freigeschalteten Stufe. Diese bleibt nach der kurzen Animation und beim erneuten Öffnen gut erkennbar. Keine zusätzliche Bestätigung zum Weiterspielen.
- [ ] **R2-16 · Kampagnenlänge und Schwierigkeit ab Sektor 4 testen.** Die ersten drei Sektoren als Einstieg beibehalten. Bevorzugte Varianten mit 30 und 40 Stufen je weiterem Sektor gegen die bisherige Länge mit deutlich stärker ansteigender Schwierigkeit testen. Bei gleichem Startprofil Zeit und gewonnene Stufen bis zum ersten notwendigen Upgrade sowie Wiederholungen messen. Ziel sind längere Erfolgsserien, möglichst etwa 30 Siege statt eines Stillstands nach rund 10. Stufenzahl und Kurve bleiben offen.
- [ ] **R2-17 · Kampagnenbeute über die Stufen verteilen** (BAL-07, BAL-09). Für jede Variante aus R2-16 regelmäßige Stufenbelohnungen und lohnende Etappenziele vorsehen. Gesamtertrag je Sektor und Spielstunde, Zeitpunkt des nächsten bezahlbaren Upgrades und Bossbelohnungen vergleichen. Prüfen, ob längere Sektoren Fortschritt spürbar machen, ohne die Wartezeit bis zur nächsten Verbesserung zu strecken.
- [ ] **R2-18 · Raumstation als optionalen Entwurf prüfen.** Eine begehbare oder direkt antippbare Stationsansicht für Champion- und Reliktbeschwörungen sowie weitere passende Orte skizzieren. Den Weg vom Idle-Kampf zur Beschwörung und zurück mit der bisherigen Navigation vergleichen. Keine zusätzliche Menüpflicht (R2-05). Die Umsetzung ist noch offen.

## Meilensteinmenü

- Eigenständige Oberfläche ohne gewöhnlichen Hauptmenühintergrund.
- Kategorien Kampagne, Endless, Schiffsausbau, Champions, Spielmodi und Langzeitziele.
- Scrollbare Einträge mit Fortschrittsanzeige, sichtbaren Belohnungen und Abholfunktion. Erfüllte, abholbare und bereits abgeholte Einträge eindeutig unterscheiden.
- Reguläre Meilensteine können Juwelen vergeben. Einmalige Abholung und bestehende Belege bleiben erhalten. Mengen und Preise bleiben offen.

Siehe [MOD-01-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md) und QST-03 in der Master-Roadmap. Die Oberfläche bleibt eine spätere Aufgabe.

## Champion-Feinschliff

- Kurois Choreografie vollständig überarbeiten.
- Grafische Feinoptimierung aller Champions, bessere Übergänge und zusätzliche kosmetische Animationen.
- Damage-Taken- und Defeat-Animationen nach Entscheidung über eigene Champion-Lebenspunkte entwickeln.
- Abschließende manuelle visuelle Qualitätskontrolle durchführen.

Die sechs Beschwörungsphasen sind als Pygame-Vorschau vorhanden. Übergänge und manuelle Sichtabnahme bleiben im Feinschliff.

Die drei noch nicht freigegebenen Champion-Identitäten benötigen eine Entscheidung zu Seltenheit und Werten.

Champion-Bestandsschutz: Unbekannte historische IDs erst nach belegter Zuordnung umwandeln.

Die Laufzeitatlanten sind vorbereitet. Individuelle Übergänge und manuelle Sichtprüfung bleiben offen.

Die individuelle Kampfchoreografie der drei neuen Rollen bleibt bis zur Wertefreigabe isoliert.

Pygame-Aufnahmen der neuen Sammlung und des HUD liegen vor. Manuelle Sichtabnahme bleibt offen.

[CHM-08 Entscheidungsvorlage](reports/CHM08_CHAMPION_ENTSCHEIDUNG.md) und [isolierte Proben](tools/champion_balance_sandbox.py) halten die offenen Werte der drei neuen Champions getrennt von der produktiven Registry. Kurois Grafikfeinschliff und die manuelle Abnahme bleiben zurückgestellt.


Die [Champion-Gesamtprüfung](reports/CHM09_GESAMTPRUEFUNG.md) enthält gerenderte Beschwörungen, Testchoreografien und Performancewerte. Offen bleiben manuelle Sichtabnahme, Kurois Choreografie-Feinschliff, individuelle kosmetische Animationen sowie Damage-Taken- und Defeat-Animationen bei einer späteren Entscheidung über eigene Champion-HP.

Die [Abschlussübersicht](reports/CHM10_ABSCHLUSS.md) trennt produktive Champions, Testvorschauen und offene Freigaben. Der nächste Schritt ist die Entscheidung über die drei neuen Rollen und die manuelle Sichtabnahme.

## Champion-System V2 · zurückgestellte Erweiterungen

- EXP-Items als Gegnerdrops mit eigenständigem Loot- und Balancing-Konzept ausarbeiten. Dropquellen, Seltenheit und Missbrauchsgrenzen vor Umsetzung prüfen.
- Umschaltbaren Auto-Modus für Champion-Fähigkeiten entwerfen. Manuelle Auswahl bleibt erhalten. Priorität, Zielprüfung und Cooldowns müssen dieselben Regeln wie bei manueller Aktivierung nutzen.

Das [V2-Konzept](reports/CHM08_CHAMPION_ENTSCHEIDUNG.md) ersetzt die früheren Werte- und Poolvorschläge. Die bisherigen Vorschauen bleiben historische Nachweise.

## Spielmodi

- Boss Rush mit eigenen Abzeichen je Route und Grad sowie klareren Markierungen der Generatoren im Kampf.
- Kernintegrität und Feldwechsel mit eigenen Symbolen und einer kontrastreichen Zeitleiste darstellen.
- Rekorde und Phasenzeiten in einer optionalen Ansicht für kleine Touchdisplays aufbereiten (R2-05).

## Bruchgalaxie · Gegnergrafiken

Splitterträger (Carrier), Relais (Hive), Störsender (Eye), Glutwerfer (Shard) und Anker (Crystal) verwenden zunächst die vorhandenen Körper. Individuelle Silhouetten, Warn- und Auslöseposen, Treffer- und Todesanimationen sowie passende Spalt-, Feld-, Stör-, Salven- und Flächen-FX nachproduzieren.
