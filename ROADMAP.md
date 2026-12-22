# Roadmap und Projektstand

Historisches Dokument. Die verbindliche Entwicklungsübersicht steht in der [Master-Roadmap](MASTER_ROADMAP.md).

## Aktueller Stand

- Der Spielstart erfolgt über [main.py](main.py). Die Kernsysteme liegen in den Python-Modulen im Projektstamm.
- Der Skilltree v2 enthält sechs Bäume. Katalog und Regeln stehen in [skilltree_v2/](skilltree_v2/). Die Etappenberichte liegen in [reports/](reports/), darunter [Etappe 9a](reports/SKILLTREE_V2_ETAPPE_9A.md).
- [main.py](main.py) initialisiert neue Profile mit v2. Für bestehende Profile prüft [live_profile.py](skilltree_v2/live_profile.py) die Übernahme anhand der vorhandenen Nachweise. Ohne ausreichende Nachweise bleibt die Übernahme gesperrt.
- Die vorhandenen Kampagnen-, Gegner- und Boss-Assets bleiben in ihren jeweiligen Asset-Ordnern. Technische Prüfberichte und Messdaten sind in [reports/](reports/) gesammelt.

## Etappen und aktueller Prüfpunkt

- **Etappe 9b abgeschlossen**. Neue Profile verwenden v2, bestehende Profile können bei ausreichenden Nachweisen übernommen werden. Umsetzung in [main.py](main.py) und [live_profile.py](skilltree_v2/live_profile.py).
- **Aktueller Prüfpunkt S12/5**. Vergleich ohne investierte SP und mit legalem v2-Build im [Messbericht](reports/s12_5/README.md). Das [Messwerkzeug](tools/audit_s12_5_balance.py) und die Rohdaten sind verfügbar.
- Die ursprünglich genannte Liste mit 95 Punkten wurde im Projekt nicht gefunden. Die Zahl 95 ist ein früher genannter Stand. Die verbleibende Anzahl ist ungeprüft.

## Nächste Schritte

1. Historische Kauf- und Profilnachweise für nicht eindeutig migrierbare Altprofile klären. Die Vorschau lässt solche Profile unverändert.
2. Änderungen mit den Tests unter [tests/](tests/) und den passenden Werkzeugen unter [tools/](tools/) prüfen. Die Setup-Anleitung steht in der [README](README.md).
3. Weitere fachliche Arbeiten anhand der jeweiligen Berichte und des tatsächlichen Codes planen.

## Bossanimationen BOS-04 bis BOS-10

- [x] Den vorhandenen V3-Bestand beider Formen auf Bildfolgen und Rücksprünge prüfen.
- [x] Lauf-, Flug- und Schwebefolgen mit eigenen Körperposen und passender Wiedergabe anbinden.
- [x] Leerlauf, Tod und Transformation mit neuen Posen beider Formen beziehungsweise Übergängen ergänzen.
- [x] Gemeinsame Körperanker und vorwärts laufende Einmalanimationen im Renderer prüfen.
- [x] Bewegung und Sequenzen aller zwölf registrierten Bosse mit Pygame rendern und sichten.
- [ ] Die einzelnen Kennungen BOS-04 bis BOS-10 mit der ursprünglichen Aufgabenliste abgleichen. Im vorhandenen Projektstand fehlt ihre Einzelzuordnung.
- [ ] Kurze vorhandene Angriffs- und Trefferfolgen bei Bedarf mit zusätzlichen individuell gezeichneten Zwischenposen ausbauen und im laufenden Spiel beurteilen.

Ergebnisse, Grenzen und Vorschauen stehen im [Prüfbericht](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md).

## Bossprogression

- **BAL-01** Die beobachteten One-Shot-Kämpfe fanden mit einem nahezu maximierten Spielstand statt. Ein Balancingfehler ist bisher nicht nachgewiesen.
- **BAL-03 abgeschlossen** Die zwölf Bossarchetypen werden erstmals in den Sektorfinalen eingeführt. Auf 5/10 erscheinen eingeführte Bosse oder frühe Elitegegner. Die festen Begegnungswerte bleiben erhalten. [Begegnungsübersicht und Prüfung](artifacts/BAL03_BOSSCHRONOLOGIE.md)

- **BAL-02 Analyse abgeschlossen**. Zwölf Rumpfstufen und drei erreichbare Vergleichsprofile sind im [Progressionsbericht](artifacts/BAL_02_04_05.md) dokumentiert. Ein Legacy-Drohnen-DPS-Berechnungsfehler wurde korrigiert.
- **BAL-04 Analyse abgeschlossen, Balanceentscheidung offen**. Repräsentative Bosskämpfe mit und ohne Schild wurden über beide Formen geprüft. Vorschläge für S12/5 und das erste Finale sind im [Bericht](artifacts/BAL_02_04_05.md) beschrieben.
- **BAL-05 Analyse abgeschlossen, Umsetzung offen**. Numerische und tatsächliche Rumpfgewinne wurden getrennt. Der Vorschlag für R11/R12 wartet auf eine Balanceentscheidung. [Berechnung](artifacts/BAL_02_04_05.md)

## Wirtschaft und Fortschrittsdauer

- **BAL-06 abgeschlossen** Einnahmen, Ausgaben und die gezielten Preisänderungen sind im [Umsetzungsbericht](reports/BAL_06_08_UMSETZUNG.md) dokumentiert. Idle und Belohnungen bleiben unverändert.
- **BAL-07 abgeschlossen** Fünf Investitionsstrategien wurden mit drei Seeds verglichen. Rumpf 8–10 sind im Modell erreichbar; die Drei-bis-vier-Tage-Orientierung für Rumpf 3 bleibt offen. [Vergleich](artifacts/BAL0608_refined.json)
- **BAL-08 umgesetzt** Rumpf 11/12 kosten 350.000/900.000 Credits. Langzeitprüfung und verbleibende Grind-Risiken stehen im [Bericht](reports/BAL_06_08_UMSETZUNG.md).

## Schiffskonstruktion

- **SHP-01 Standard abgeschlossen**. [Konstruktionsstandard](reports/SHP_01_SCHIFFSKONSTRUKTION.md) und [Ebenenschema](reports/SHP_01_EBENEN.svg) definieren die modulare Darstellung für zwölf Rümpfe. Grafikproduktion und Renderer-Umstellung bleiben offen.
