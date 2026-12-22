# Rumpfabhängige Kaufregeln

## Umsetzung

Die [freigegebene SHP-01-Matrix](SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md) wird in [upgrade_unlocks.py](../upgrade_unlocks.py) geprüft. Alle 96 Grenzen für zwölf Rümpfe und acht Außenmodule sowie die elf Rumpfkaufbedingungen sind hinterlegt.

- Ein Modul benötigt für seine nächste Zielstufe den kleinsten passenden Rumpf und die bisherigen globalen Voraussetzungen. Preise und Ressourcenberechnung bleiben unverändert.
- Ein Rumpfkauf benötigt die festgelegte Kanonenstufe, sofern vorgesehen, und mindestens eine der sieben Modulalternativen. Spielerlevel, Missionen, Sektoren und Kerne gelten weiterhin.
- Bereits erworbene Stufen bleiben beim Laden erhalten und wirken weiter. Bei einem überhöhten Altprofil wird nur der nächste Kauf gegen die Rumpfgrenze geprüft. Der Rumpfkauf bleibt möglich.
- Vorschau, Anforderungsdialog und Kauf verwenden dasselbe Angebot. Gesperrte Angebote lassen sich in der Werft öffnen. Der Dialog zeigt die sieben Alternativen mit ihrem jeweiligen Stand.

## Prüfung

Die [Grenz- und Profiltests](../tests/test_hull_module_compatibility.py) prüfen alle 96 Rumpf-Modul-Grenzen, alle 77 Wahlalternativen, die feste Kanonenanforderung, Kaufblockaden und unveränderte Altprofile. Die strukturelle Prüfung aller 96 Modulgrenzen und elf Rumpfbedingungen gegen die freigegebene Tabelle ergab Übereinstimmung. Alle benötigten Modulstufen liegen innerhalb der vorherigen Rumpfgrenze.

Die Alternative Panzerung 16 für Rumpf 12 benötigt weiterhin Spielerlevel 32 und 160 Missionen. Die übrigen Alternativen können an der R12-Schwelle erfüllt werden. Die Erreichbarkeitsprüfung verwendet für den vollständigen Kaufpfad ausreichende Ressourcen und prüft zusätzlich die regulären Fortschrittsschwellen.

Die folgenden Aufnahmen stammen aus dem Pygame-Werftrenderer mit temporären, vorbereiteten Profilen.

- [R1, verfügbares Antriebsupgrade](../artifacts/HULL_COMPATIBILITY/visual/R01_antrieb_verfuegbar.png)
- [R1, gesperrte Kanone](../artifacts/HULL_COMPATIBILITY/visual/R01_kanone_gesperrt.png)
- [R6, Rumpfkauf mit fehlender Modulwahl](../artifacts/HULL_COMPATIBILITY/visual/R06_rumpf_modulwahl.png)
- [R11, verfügbares Rumpfupgrade](../artifacts/HULL_COMPATIBILITY/visual/R11_rumpf_verfuegbar.png)
- [R3, überhöhtes Altprofil](../artifacts/HULL_COMPATIBILITY/visual/R03_altprofil_K08.png)

Reproduktion mit 'python -B tools/hull_compatibility_visual.py' und 'python -B tools/hull_compatibility_suite.py'.

Die vollständige Suite bestand mit **715 von 715 Tests** in 71 Modulen. Es gab keine Fehler oder übersprungenen Tests. Das Protokoll liegt in [suite_summary.json](../artifacts/HULL_COMPATIBILITY/suite_summary.json).

Kampfwerte, Preise, Nexus, Interior-Funktionen und vorhandene Spielstände bleiben unverändert.