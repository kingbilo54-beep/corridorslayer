# Bruchgalaxie · END-01 bis END-08

**Einstieg** Nach dem ersten Abschluss von 15/15 auf der Sternenkarte „Bruchgalaxie“ wählen. Gebiet, Schwierigkeit und optionalen NG+-Grad einstellen. Eine gesperrte Mission zeigt beim Antippen den fehlenden Nachweis. Auf Hoch kann vor dem Boss die Präzisionsprüfung aktiviert werden. Offene Shard-Prämien werden auf der Karte einem Champion zugeordnet.

| Etappe | Umsetzung |
|---|---|
| 01–03 | Profilfortschritt mit alternativen Routen, getrennte Grade und feste Werte, getrennte Rekorde pro NG+-Grad |
| 04–05 | Kartenansicht, regulärer PvE-Pfad, fünf neue Spezialgegner mit bestehenden Körpergrafiken, fünf Gebietsbosse |
| 06 | Drei Baupläne aus den Mittelfinalen 1, 3 und 5. Vorhandene Forschung, Fertigung und Ausrüstung |
| 07 | Erstbeute je Grad und Mission, rollierendes Wiederholungsbudget, Wahlprämien, gemeinsamer Speichervorgang |
| 08 | Präzisionsziele, Phasenstoß auf Hoch, Nachweise im Meilensteinmenü und gezielte PvE-Proben |

Die Karte speichert unabhängig von den 225 Kampagnenmissionen. Erstbeute, Präzisionsprämien und Baupläne gelten pro Profil über alle NG+-Varianten hinweg. Die Abrechnung verwendet die bestehende Moduldatei mit RPG-Block. Aktive Abschüsse zählen für passende Quests. Für wiederholte Missionen gibt es keine zusätzlichen Kampagnen-Drops. Bei fehlgeschlagenem Speichern wird die Auszahlung zurückgenommen. Die nächste Aktualisierung versucht die Abrechnung erneut.

**Umsetzung der Kampfregeln.** Der Phasenstoß auf Hoch hat ein angekündigtes Zeitfenster von 1,5 s. Währenddessen ist die zweite Form geschützt. Der Angriff darf auch bei hoher Feuerleistung nicht übersprungen werden. Bei Präzision reservieren die Bosse die erste relevante Gelegenheit. Der Astralkentaur führt in beiden Formen einen Sturmangriff aus. Ein verfehltes Ziel lässt den normalen Sieg weiterhin zu. Der Isolator F13 nutzt das vorhandene Feld mit zwei Einsätzen. Die passive Munition F12 wirkt mit Projektilwaffen. F14 multipliziert nur direkte Hauptwaffentreffer.

## Automatisierte PvE-Proben

Reproduktion mit `python -B tools/probe_endgame.py`. Seed 1901, 30 Hz, einzelne Bosskämpfe, 24 SP je Richtung, identisches Schiff mit R12/K15, Panzerung 27, restliche Module 15, Spielerlevel 60, Lunara und vier Kampfchampions, gemischte Flotte und Standardkanone. Keine Spezialgeräte. Der Steuerungsvergleich nutzt gezielten Schildimpuls gegen den Sturm oder keine aktive Abwehr. Die Proben belegen keine vollständige Kampagnendauer.

| Hoch · Nullpunkt | Siegzeit mit Abwehr | Präzision mit / ohne Abwehr | Siegzeit ohne Abwehr |
|---|---:|---|---:|
| Arsenal | 16,97 s | ja / nein | 14,27 s |
| Drohnenkommando | 19,57 s | ja / nein | 17,70 s |
| Bastion | 19,17 s | ja / nein | 17,70 s |
| Überleben | 19,17 s | ja / nein | 17,70 s |
| Kommandant | 20,00 s | ja / nein | 17,37 s |
| Logistik | 19,17 s | ja / nein | 17,70 s |

Alle zwölf Kämpfe endeten siegreich. Ohne aktive Abwehr verblieben mindestens 99,97 % Hülle. Der Phasenstoß traf jeweils einmal. Die Präzisionsprüfung verlangt aktives Timing. Die Überlebensgefahr bleibt beim Maximalausbau sehr gering. Bei rund 55,8 Millionen Hülle im Referenzschiff fallen einzelne Treffer kaum ins Gewicht. Die vorgesehenen Zahlen bleiben bis zur gesonderten Balanceprüfung bestehen.

Arsenal gewann die vier weiteren Hoch-Prüfungen mit Präzision in 16,77 / 22,20 / 20,30 / 32,13 s. Das Mittel-Finale gelang mit R10/K11, 24 SP Arsenal und ohne Spezialgerät in 33,83 s bei 95,9 % Hülle. Der frühere R9/K10-Versuch verlor. Der reguläre Hoch-Sieg ohne Präzisionsziel dauerte mit R12/K15 14,23 s. Die sechs Richtungen stehen für unterschiedliche Einsatzmöglichkeiten. Eine gleichwertige Leistung über alle Gebiete ist aus dieser Stichprobe nicht ableitbar.

Die fünf Kombinationsmissionen auf Mittel wurden einzeln mit R9/K8 und 24 SP Arsenal im PvE-Pfad gewonnen. Zeiten in Gebietsfolge 46,03 / 34,50 / 13,63 / 25,50 / 33,07 s. In einer temporären Moduldatei blieben der erste Gebietssieg, NG+2, Rekorde und F12 nach erneutem Laden erhalten. Das erneute Finale bei NG+2 ergab 1.800 Credits, 1 Core und keine Juwelen.

**Offen für die Abnahme** Vollständiger Spielweg auf einem regulär aufgebauten Profil, mobile Bedienung, Balance bei maximalem Ausbau und kombinierte Ressourcenerträge aller Modi. Individuelle Gegnergrafiken stehen in [Roadmap 2](../ROADMAP_2_BACKLOG.md). [Freigegebene Vorlage](END_01_08_KONZEPT.md).

## Regression

Vollständiger Lauf mit `python -B -m unittest discover -s tests -q`. 1.010 von 1.011 bestanden. Der Wirtschafts-Inventartest erwartete noch elf Technologien. Nach Korrektur der Erwartung auf 14 bestanden alle 17 Tests aus Wirtschaftsinventar und Endgame im gezielten Nachlauf. Keine produktive Änderung nach dem vollständigen Lauf.
