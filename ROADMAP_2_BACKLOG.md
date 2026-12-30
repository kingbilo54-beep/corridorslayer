# Corridor Slayer – Roadmap 2 Backlog

Zurückgestellte Verbesserungen für eine spätere Etappe. Die bestehenden Funktionen und Ansichten bleiben vorerst erhalten.

- Individuelle Drohnenbilder bei der Hangarkonfiguration.
- Sichtbare Raumhintergründe, die erst bei Interaktion durch Konfigurationsfenster bedeckt werden.
- Ein einheitliches Bedienungsprinzip für sämtliche Räume.
- Optischer Feinschliff der Raumgrafiken und Interfaces.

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
- Rekorde und Phasenzeiten im Serienmenü für kleine Touchdisplays aufbereiten.

## Bruchgalaxie · Gegnergrafiken

Splitterträger (Carrier), Relais (Hive), Störsender (Eye), Glutwerfer (Shard) und Anker (Crystal) verwenden zunächst die vorhandenen Körper. Individuelle Silhouetten, Warn- und Auslöseposen, Treffer- und Todesanimationen sowie passende Spalt-, Feld-, Stör-, Salven- und Flächen-FX nachproduzieren.
