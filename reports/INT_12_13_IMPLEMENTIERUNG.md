# INT-12 und INT-13 – Implementierung und Prüfung

## Umfang

Reaktor und Verteidigungsleitstand sind im regulären Interior und im PvE-Pfad integriert. [Konzept](INT_12_13_REAKTOR_VERTEIDIGUNG_KONZEPT.md) enthält Formeln, Preise und Einsatzgrenzen. Es wurden keine vorhandenen Profile umgeschrieben. Fehlende Einstellungen erhalten beim Laden zulässige Vorgaben. Raumkäufe und Konfigurationen werden erst nach erfolgreicher Speicherung übernommen.

- [interior_energy.py](../interior_energy.py) enthält Budget, Transfer, Schutzkonten und Reserve.
- [interior_energy_ui.py](../interior_energy_ui.py) bietet Raumkonfiguration und kompakte Kampfsteuerung. Pygame-Vorschauen zeigen [Reaktor](../artifacts/INT12_13/reaktor.png), [Verteidigung](../artifacts/INT12_13/verteidigung.png) und [Kampfsteuerung](../artifacts/INT12_13/kampfsteuerung.png). Wiederholen mit `python -B tools/int12_13_previews.py`.
- [pve_system.py](../pve_system.py) wendet Energie und Schutz einmal an den jeweiligen Quellen beziehungsweise im zentralen Schadenspfad an. Selbstkosten und fällige Bastionsschulden bleiben ausgenommen.
- [interior_research.py](../interior_research.py) und [research_combat.py](../research_combat.py) prüfen F08/F11 und teilen eine einmalige Reserve. F11 spart auf Wunsch einmal 20 Kommandopunkte bei zulässigen Befehlen. Notfallprotokoll, Totaloffensive und Letzte Bastion sind ausgeschlossen.
- [module_system.py](../module_system.py), [fortress_room_system.py](../fortress_room_system.py) und [main.py](../main.py) verbinden Kauf, Profil, Navigation und Bedienung.

## Vergleichskämpfe

Automatisierte Läufe im regulären PvE-Update bei 30 FPS, Seeds 1729 und 1901. S15/14 und S15/15 verwenden das feste Referenzprofil des vorhandenen Forschungswerkzeugs. Der volle Vergleich verwendet 90 SP verteilt auf Arsenal 36, Drohnenkommando 24, Bastion 12, Überleben 6, Kommandant 6 und Logistik 6. Innerhalb jedes Vergleichs bleiben Ausrüstung, Seed, Schildimpuls-Regel und Kommandosteuerung gleich. Dynamisch werden bei 10 s und 24 s Transfers versucht. Die dynamische Variante nutzt zusätzlich F11 mit Kommandoreserve. Die offensive Variante verwendet 4/4/0, die defensive 2/2/4, die dynamische 3/3/2. Baseline ohne beide neuen Räume. Die folgenden Werte sind Mediane aus jeweils zwei Siegen.

| S15/15, volle Nexus-Builds, Jägerflotte | Zeit | Resthülle | Gebuchter eingehender Schaden |
| --- | ---: | ---: | ---: |
| Basis | 29,32 s | 86,62 % | 11.294,56 |
| Offensiv | 26,59 s | 86,75 % | 10.655,80 |
| Defensiv | 29,32 s | 88,79 % | 9.939,22 |
| Dynamisch | 25,14 s | 90,21 % | 8.456,56 |

| S15/15, ohne Nexus, Mischflotte | Zeit | Resthülle | Gebuchter eingehender Schaden |
| --- | ---: | ---: | ---: |
| Basis | 54,10 s | 75,28 % | 14.930,01 |
| Offensiv | 48,78 s | 71,25 % | 17.152,76 |
| Defensiv | 54,10 s | 78,39 % | 13.138,40 |
| Dynamisch | 47,95 s | 72,81 % | 16.244,37 |

Alle 32 Läufe waren Siege. S15/14 dauerte im Median 41,0 s beziehungsweise 44,4 s und endete jeweils mit 100 % Hülle. Dort fiel kein eingehender Schaden an. Im Finale wurde nur wenig kinetischer Schutz ausgelöst. Strahlverteiler und Stoßanker verhinderten in diesen Stichproben keinen Schaden. Die gezielten Tests prüfen ihre Wirkung im zentralen Schadenspfad einschließlich Zeitgrenzen, Schild und Schuld. Die Ergebnisse reichen für eine technische Prüfung, liefern keine belastbare Schätzung der Schutzwirkung über alle Begegnungen. Unterschiede im Zufallsverlauf können die Endwerte beeinflussen. Die automatische Steuerung ersetzt keine manuelle Spielabnahme.

Rohdaten [volle Nexus-Builds](../artifacts/INT12_13/pve_comparison.csv) und [Mischflotte ohne Nexus](../artifacts/INT12_13/pve_no_nexus_mixed.csv). Wiederholen mit `python -B tools/int12_13_pve.py --nexus full --fleet hunters` und `python -B tools/int12_13_pve.py --nexus none --fleet mixed --output artifacts/INT12_13/pve_no_nexus_mixed.csv`. Das Werkzeug schreibt die angegebenen CSV-Dateien.

## Gezielte Angriffsklassen

[Belastungsläufe](../artifacts/INT12_13/pve_pressure.csv) verwenden echte Angriffe des Carriers und des Void Lurkers bei 30, 60 und 144 FPS. Die Schutzaktivierung erfolgt vor dem Treffer, ohne weitere Schutzschichten.

| Angriff | Ohne Schutz | Mit Schutz | Verhindert |
| --- | ---: | ---: | ---: |
| Carrier-Projektil | 20 | 15 | 5 |
| Void-Strahl | 22,5 | 15,75 | 6,75 |
| Void-Fläche | 25 | 16,25 | 8,75 |

Alle drei Bildraten ergeben dieselbe Schadenssumme. Wiederholen mit `python -B tools/int12_13_pressure.py`.

## Wirtschaft

Alle fünf Raumkäufe kosten zusammen 593.000 Credits und 121 Cores. Forschung und Fertigung von F08/F11 kosten weitere 112.500 Credits und 54 Cores. Ohne bereits vorhandenes F05 kommen 9.300 Credits und 7 Cores hinzu. Ränge bleiben unabhängig erwerbbar.

Die vorhandene [Wirtschaftssimulation](../artifacts/BAL0608_refined.json) umfasst 15 historische Strategie- und Seed-Läufe vor den neuen Räumen. Ihre Bruttoeinnahmen liegen zwischen 580.892 und 968.472 Credits, Median 835.932. Die Raumpreise entsprechen ungefähr 61–102 % dieser Bruttoeinnahmen. Bei den dort gemessenen Bruttoeinnahmen von rund 2.306–3.290 Credits pro aktiver Minute entspräche das rechnerisch 180–257 Minuten. Das sind keine verfügbaren Restbeträge und keine neuen gemessenen Kaufzeitpunkte. Bestehende Ausgaben und alternative Entwicklungswege begrenzen die Aussage. Die Räume sind kostspielige Spätziele. Für den Kampagnenabschluss sind sie keine Voraussetzung.

## Prüfungen

Gezielte Tests decken zulässige Verteilungen, Transfers, Schutzklassen, Zeitgrenzen bei 30/60/144 FPS, gemeinsame Limits, F08/F11, Speicherfehler und Altprofile ab. Die Pygame-Tests zeichnen Konfiguration und Kampfsteuerung bei 960×540, 1280×720 und gedrehten 540×960. Die Tests verwenden isolierte Daten. Die abschließende vollständige Suite bestand 814 von 814 Tests. Die 814 entdeckten Tests wurden zur Begrenzung des Speicherbedarfs in drei isolierten Prozessen mit 237, 290 und 287 Tests ausgeführt. Ein vorheriger Einzellauf fand zwei veraltete Erwartungen für die Raumdaten. Beide wurden korrigiert und gezielt erneut geprüft. Der Standardaufruf lautet `python -B -m unittest discover -s tests -v`.
