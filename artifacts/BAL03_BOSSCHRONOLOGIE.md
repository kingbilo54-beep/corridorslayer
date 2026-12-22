# BAL-03 · Chronologische Bossprogression

## Begegnungen

Die Tabelle beschreibt den regulären Durchlauf in Missionsreihenfolge. **Neu** kennzeichnet die erste Bossbegegnung mit dem Archetyp. Alle übrigen Bossbegegnungen sind Wiederbegegnungen. Elitegegner verwenden vorhandene normale Gegnerarchetypen.

| Sektor | 5 | 10 | 15 |
| --- | --- | --- | --- |
| 1 | Elite · Lancer | Elite · Interceptor | **Neu · Drache** |
| 2 | Elite · Husk | Drache | **Neu · Astralkentaur** |
| 3 | Drache | Astralkentaur | **Neu · Colossal Armadillo Turtle** |
| 4 | Drache | Astralkentaur | **Neu · Corrupted Gryphon** |
| 5 | Colossal Armadillo Turtle | Corrupted Gryphon | **Neu · Dreadmaw Behemoth** |
| 6 | Astralkentaur | Colossal Armadillo Turtle | **Neu · Obsidian Mantis** |
| 7 | Dreadmaw Behemoth | Obsidian Mantis | **Neu · Primordial Serpent** |
| 8 | Corrupted Gryphon | Obsidian Mantis | **Neu · Void Lurker** |
| 9 | Obsidian Mantis | Dreadmaw Behemoth | **Neu · Shadow Weave** |
| 10 | Void Lurker | Astralkentaur | **Neu · Spire Walker** |
| 11 | Colossal Armadillo Turtle | Shadow Weave | **Neu · Brute** |
| 12 | Corrupted Gryphon | Primordial Serpent | **Neu · Interceptor** |
| 13 | Astralkentaur | Obsidian Mantis | Colossal Armadillo Turtle |
| 14 | Shadow Weave | Spire Walker | Obsidian Mantis |
| 15 | Primordial Serpent | Dreadmaw Behemoth | Astralkentaur |

Damit ergeben sich zwölf Einführungen, 30 Wiederbegegnungen mit Bossen und drei frühe Elitebegegnungen. Die Einführung des Boss-Interceptor in 12/15 verwendet den Boss-Archetyp. Der normale Interceptor in 1/10 ist ein Elitegegner aus dem normalen Gegnerkatalog.

## Umsetzung und Kompatibilität

- [Kampagnenkatalog](../campaign_system.py) legt die Reihenfolge und die drei Elitebegegnungen fest. [PvE](../pve_system.py) startet an diesen Stellen den entsprechenden Elitegegner oder den zugewiesenen Boss. Die Gegner verwenden ihre vorhandenen individuellen Verhaltensweisen.
- [Feste Begegnungsdaten](../boss_progression_data.json) behalten die bisherigen numerischen Werte je Platz und NG+-Grad. Bei geänderter Formzahl verteilt PvE das bisherige gesamte rohe HP-Budget auf die Formen des neuen Archetyps. Individuelle Panzerung, Angriffe und Phasen können die tatsächlich empfundene Gefahr verändern. Die Sonderwerte für 15/15 auf NG+0 bleiben erhalten.
- Die Auswahl hängt von Sektor und Mission ab. Wiederholungen und NG+ verwenden dieselbe Reihenfolge und die bestehenden NG+-Werte. Bereits gespeicherter Fortschritt wird nicht umgeschrieben. Ein alter Spielstand enthält keine lückenlose Historie der tatsächlich besiegten Archetypen. Bei einer Wiederholung kann deshalb eine Begegnung für diesen Spielstand neu sein. Die chronologische Garantie gilt für einen vollständigen Durchlauf nach der neuen Zuordnung.
- Die Vorschau in der Festung, die Testarena und kampagnenbezogene Messwerkzeuge berücksichtigen die geänderte Zuordnung. Boss-spezifische Auswertungen überspringen die drei Elitebegegnungen.

## Prüfung

Die neuen Regressionstests prüfen die 45 Plätze, die erste Einführung jedes Archetyps, die tatsächlich erzeugten Gegner, feste HP-Budgets und NG+ sowie das lesende Laden einer temporären Altspeicherdatei. Ein zusätzlicher PvE-Test schloss 1/5, 1/10 und 2/5 jeweils mit genau einem Eliteabschuss ab. `python -B tools/check_campaign.py` bestand alle sieben Prüfgruppen.

Die vollständige Testsuite bestand mit temporärem Datenverzeichnis und Headless-SDL **671 von 671 Tests**. Der erste Lauf fand eine fehlende Angriffsangabe in der Intel-Anzeige für den Drachen. Nach der Korrektur bestanden der betroffene Test und die gesamte Suite. Das [Testprotokoll](BAL03_tests_verified.log) enthält den abschließenden Lauf.
