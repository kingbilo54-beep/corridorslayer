# INT-15 – Mannschaftsquartiere

**Stand** · Implementiert. Die Besatzung verwaltet reguläres Personal und vorhandene Champion-Offiziere. Die Bedienung erfolgt im Quartier außerhalb des Kampfes. Es kommen keine zusätzlichen Kampftasten hinzu.

## Ausbau

| Rang | Rumpf | Kampagnenstand | Credits / Cores | Plätze |
| --- | --- | --- | --- | --- |
| I | R11 | 3 | 70.000 / 16 | Ein Dienstposten für Navigation oder Wartung |
| II | R12 | 4 | 180.000 / 36 | Zwei Dienstposten, zusätzlich Gefechtsleitung und Flottenführung |
| Gesamt | | | **250.000 / 52** | Kostenfreie Umstellung außerhalb des Kampfes |

## Dienstposten

| Aufgabe | Reguläres Personal | Champion-Offizier |
| --- | --- | --- |
| Navigation | Eine vorab erzeugte Zusatzroute pro Expedition | Lyra ergänzt eine sichere Alternative und zeigt zulässige Gegnerfamilien |
| Wartung | Verbraucht bei höchstens 30 % Hülle einmal eine vorhandene Zelle und heilt bis zu 18 % Maximalhülle | Ingenieur heilt bei höchstens 50 % einmal bis zu 35 % Maximalhülle ohne Zellverbrauch |
| Gefechtsleitung | 8 zusätzliche Kommandopunkte bei Gefechtsbeginn | Lyra liefert 30 zusätzliche Startpunkte und verlängert den ersten gültigen offensiven Befehl einmal um 3 Sekunden |
| Flottenführung | Bevorzugt angreifbare Bossmodule bei der Drohnenzielwahl | Nova ergänzt 20 Sekunden lang direkten Drohnenschaden gegen Bosse um bis zu 100 %. Beim ersten Treffer können bis zu zwei Module zusätzlich 20 % ihrer Maximal-HP verlieren |

Die Heilung ist auf fehlende Hülle begrenzt. Ohne Zelle bleibt die reguläre Wartung inaktiv. Die Auslösung erfolgt nach überlebtem Schaden und höchstens einmal je Gefecht. In Expeditionen laufen die Einsatzrechte über alle Wegpunkte weiter. Kommandopunkte bleiben auf 100 begrenzt und regenerieren regulär mit 3 pro Sekunde.

Novas Gesamtbonus ist auf 20 % der beim ersten Bosskontakt erfassten maximalen Boss-HP begrenzt. Die Modulzugabe gilt je Modul höchstens einmal und teilt dieselbe Obergrenze. Nichtoffensive Effekte, Flächenschaden und Hauptwaffen lösen den Bonus nicht aus. Manuelle Zielwahl hat Vorrang.

## Entscheidung und Bestandsschutz

Jeder Posten funktioniert mit regulärem Personal. Ein eigener Champion kann freiwillig zugeordnet werden und verlässt beim Bestätigen seinen bisherigen Kampfplatz. Er behält Besitz, Level und XP. Seine Kampfwerte und aktive Fähigkeit wirken während des Dienstes nicht. Sammlungsboni bleiben erhalten. Ein Champion kann nur einen Dienstposten besetzen. Beim Abziehen wird kein anderer Kampfplatz automatisch überschrieben.

[interior_crew.py](../interior_crew.py) prüft Rollen und Besitz, [module_system.py](../module_system.py) speichert die Zuordnung gemeinsam mit dem Profil. Die Oberfläche zeigt den Entwurf vor der Bestätigung. Bei fehlgeschlagenem Speichern wird die Zuordnung zurückgesetzt. Altprofile beginnen mit leeren Dienstposten.

## Synergien und Grenzen

Drohnen behalten ihre Plätze und Rollen. Nexus, Forschung, Reaktor und Verteidigung verwenden ihre vorhandenen Regeln. Die zusätzlichen Kommandopunkte heben Kosten, Abklingzeiten und die Beschränkung offensiver Befehle auf einen aktiven Effekt nicht auf. Die Offizierswahl kostet die persönlichen Kampfboni und Fähigkeit des betreffenden Champions.

In den [PvE-Vergleichen](INT_14_15_PVE.csv) benötigte die späte Offiziersaufstellung im Finale median 55,78 s bei 81,28 % Resthülle. Die Aufstellung mit allen drei Kampfchampions benötigte 44,23 s bei 78,81 %. Nova lieferte median rund 16.706 Bonusschaden. Im Spire-Vergleich wurden mit Offizieren drei Module über zwei Läufe zerstört, mit regulärer Flottenführung zwei. Die kleine Stichprobe erlaubt keine allgemeine Rangfolge.

In den Expeditionen blieben die getesteten Schiffe bei 100 % Hülle. Automatische Wartung wurde dort nicht ausgelöst. Ihre Funktion und Grenzen sind zusätzlich durch gezielte Tests abgedeckt. Schwächere Profile und reale Bedienung benötigen eine manuelle Spielprüfung.


## Nexus-Synergien

Der zusätzliche [Vergleich](INT_14_15_SYNERGIEN.csv) verwendet 0 oder 18 SP mit je sechs Punkten in Arsenal, Drohnenkommando und Kommandant. Die Ausrüstung, Seeds und automatisierte Steuerung bleiben gleich. Die Offiziere Lyra und Nova belegen zwei Kampfplätze weniger. Die Tabelle zeigt Medianwerte aus zwei Seeds.

| Finale 15/15 | 0 SP, Zeit / Hülle | 18 SP, Zeit / Hülle |
| --- | ---: | ---: |
| Kampfchampions, keine Dienstposten | 44,23 s / 78,81 % | 32,03 s / 90,83 % |
| Reguläre Gefechts- und Flottenführung | 44,23 s / 78,81 % | 32,03 s / 90,83 % |
| Lyra und Nova im Dienst | 55,78 s / 81,28 % | 35,40 s / 89,12 % |

Alle 36 zusätzlichen Vergleichsläufe gewannen. Beim riskanten S15-Einsatz blieb die Hülle in dieser Stichprobe voll. Die Offizierswahl beschleunigte das Finale gegenüber allen Kampfchampions nicht generell. Schwächere Ausrüstung, manuelle Zielwahl und die Nutzung von Wartung bleiben für weitere Spieltests relevant.

Wiederholen mit python -B tools/int14_15_pve.py --synergy-only --output reports/INT_14_15_SYNERGIEN.csv. Die übrigen Messungen sind über den Standardaufruf und mit --baseline-only abrufbar.
