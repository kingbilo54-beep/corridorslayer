# BAL-06 bis BAL-08 · Umsetzung der Wirtschaftsprogression

Die produktiven Listenpreise stehen in `economy_pricing.py`. Freischaltungen, Einnahmen und Idle blieben unverändert. Alle Preise und Voraussetzungen je Kauf stehen in [der Preistabelle](../artifacts/BAL0608_implemented_prices.csv).

## Umsetzung

Rumpfpreise 2–12 in Credits: 300, 1.200, 2.500, 5.200, 9.500, 15.500, 26.000, 42.000, 65.000, 350.000, 900.000. Die bisherigen Modulkosten werden bei den Zielstufen 2–6 mit 1,5 / 1,8 / 1,8 / 1,2 / 1,1 multipliziert. Die erste Kanonenstufe 1→2 bleibt beim bisherigen Preis. Ab Zielstufe 7 bleibt die Modulkurve unverändert. Rabatte greifen weiter in der Werft. Es wurden keine zusätzlichen Zugangsbedingungen eingeführt.

## Vergleichsmethode

Neue Profile, 60 aktive Minuten pro Tag, Seeds 1901–1903. Identische PvE-Steuerung, 12 Sekunden Bedienzeit je Kampf, Schildimpuls und verfügbarer Übermodus automatisch. Nach Niederlagen wird eine vorherige normale Mission wiederholt. Skills und Belohnungen werden nach denselben Regeln abgeholt. Die Vergleichsrechnung läuft mit 10 Hz; dadurch können Treffer und Kampfdauern von 30-Hz- oder manuellen Kämpfen abweichen. Keine produktiven Saves, keine zusätzlich gezogenen Champions, Räume oder Verbrauchsgegenstände.

Die Kaufstrategien bevorzugen jeweils ihre Module bis zwei Stufen über dem Rumpf; der Rumpfpfad priorisiert die bestehenden Voraussetzungen. Die Ausgewogen-Variante nimmt zuerst die niedrigsten Modulstufen. Alle Käufe gehen durch die normalen Werftbedingungen. Rumpf ist kein allgemeiner Missionszugang. Die bestehenden spezifischen Modulvoraussetzungen für einen Rumpfkauf bleiben erhalten.

## Kampagnenabschluss

Werte über die drei Seeds. Zeit ist Median aktiver Minuten, Tage sind Kalendertage. Verluste und Wiederholungen sind Spannweiten.

| Preisstand | Strategie | Abschlüsse | Rumpf | Aktive min | Tage | Niederlagen | Wiederholungen | R3 / R7 nach min | Höchstens Kanonenkäufe gleichzeitig* |
|---|---|---:|---|---:|---:|---|---|---|---:|
| Alt | Offensiv | 3/3 | 9 | 241,8 | 5 | 59–68 | 59–68 | 3,7 / 75,6 | 1 |
| Alt | Drohnen | 3/3 | 9 | 273,3 | 5 | 61–87 | 61–87 | 4,5 / 86,4 | 1 |
| Alt | Defensiv | 3/3 | 9 | 271,2 | 5 | 67–79 | 67–79 | 7,3 / 83,7 | 2 |
| Alt | Ausgewogen | 3/3 | 9 | 250,6 | 5 | 56–63 | 56–63 | 7,6 / 76,4 | 1 |
| Alt | Rumpf | 3/3 | 10 | 196,5 | 4 | 36–38 | 36–38 | 3,8 / 50,0 | 1 |
| Neu | Offensiv | 3/3 | 9 | 241,9 | 5 | 66–81 | 66–81 | 18,2 / 114,2 | 1 |
| Neu | Drohnen | 3/3 | 9 | 296,1 | 5 | 88–95 | 88–95 | 18,2 / 120,3 | 1 |
| Neu | Defensiv | 3/3 | 9 | 311,6 | 6 | 81–99 | 81–99 | 30,0 / 134,3 | 2 |
| Neu | Ausgewogen | 3/3 | 9 | 263,3 | 5 | 69–74 | 69–74 | 32,6 / 129,1 | 1 |
| Neu | Rumpf | 3/3 | 10 | 251,0 | 5 | 54–56 | 54–56 | 5,8 / 104,6 | 1 |

* In den ersten 30 Minuten, gleiche auf 0,01 Minuten gerundete Kaufzeit. Ansparen kann mehrere Käufe weiterhin ermöglichen.

## Ausrüstung und Ressourcen je Seed

Modulreihenfolge K/A/S/H/R/D/Radar/Rep. Einnahmen und Ausgaben sind Credits bis zum Ende des Laufs, einschließlich letzter Einkaufsphase. Cores werden separat ausgewiesen. Vollständige Ereignisse und Quellen stehen für den [Altstand](../artifacts/BAL0608_strategies.json) und den [neuen Stand](../artifacts/BAL0608_refined.json).

| Preisstand | Strategie | Seed | Rumpf | K/A/S/H/R/D/Radar/Rep | Einnahmen | Ausgaben | Rest Credits / Cores | Offline-Anteil |
|---|---|---:|---:|---|---:|---:|---|---:|
| Alt | Offensiv | 1901 | 9 | 10/10/8/9/9/9/10/9 | 815561 | 781729 | 33832 / 891 | 19,9 % |
| Alt | Offensiv | 1902 | 9 | 11/9/8/9/9/9/10/9 | 838132 | 807206 | 30926 / 996 | 19,3 % |
| Alt | Offensiv | 1903 | 9 | 10/9/8/9/9/9/10/9 | 735410 | 720583 | 14827 / 918 | 14,3 % |
| Alt | Drohnen | 1901 | 9 | 10/9/9/9/10/10/10/9 | 913762 | 899625 | 14137 / 888 | 17,0 % |
| Alt | Drohnen | 1902 | 9 | 10/9/9/9/10/10/10/9 | 912815 | 899625 | 13190 / 1062 | 17,9 % |
| Alt | Drohnen | 1903 | 9 | 10/9/8/9/10/9/10/9 | 796549 | 781729 | 14820 / 832 | 20,3 % |
| Alt | Defensiv | 1901 | 9 | 10/9/9/9/9/9/10/10 | 836994 | 824891 | 12103 / 844 | 19,3 % |
| Alt | Defensiv | 1902 | 9 | 10/9/9/10/9/9/10/9 | 852330 | 845273 | 7057 / 1037 | 19,0 % |
| Alt | Defensiv | 1903 | 9 | 10/9/9/10/9/9/10/10 | 908853 | 899625 | 9228 / 900 | 17,8 % |
| Alt | Ausgewogen | 1901 | 9 | 10/9/9/9/9/9/10/9 | 801534 | 770539 | 30995 / 847 | 18,7 % |
| Alt | Ausgewogen | 1902 | 9 | 10/9/9/9/9/9/10/10 | 831392 | 824891 | 6501 / 1035 | 19,0 % |
| Alt | Ausgewogen | 1903 | 9 | 10/9/9/9/9/9/10/9 | 785869 | 770539 | 15330 / 868 | 19,9 % |
| Alt | Rumpf | 1901 | 10 | 10/8/1/10/9/1/1/1 | 513107 | 505792 | 7315 / 549 | 16,8 % |
| Alt | Rumpf | 1902 | 10 | 10/8/1/10/9/1/1/1 | 511431 | 505792 | 5639 / 564 | 16,8 % |
| Alt | Rumpf | 1903 | 10 | 10/8/1/10/9/1/1/1 | 513433 | 505792 | 7641 / 593 | 16,8 % |
| Neu | Offensiv | 1901 | 9 | 10/10/8/9/9/9/10/9 | 852188 | 837189 | 14999 / 934 | 18,8 % |
| Neu | Offensiv | 1902 | 9 | 11/9/8/8/9/9/9/9 | 793540 | 777941 | 15599 / 889 | 20,1 % |
| Neu | Offensiv | 1903 | 9 | 11/9/8/8/9/9/9/9 | 788108 | 777941 | 10167 / 947 | 20,1 % |
| Neu | Drohnen | 1901 | 9 | 10/9/9/9/10/10/10/9 | 968472 | 955085 | 13387 / 965 | 21,4 % |
| Neu | Drohnen | 1902 | 9 | 10/9/9/9/9/10/10/9 | 909335 | 893939 | 15396 / 1060 | 16,7 % |
| Neu | Drohnen | 1903 | 9 | 10/9/9/9/9/10/10/9 | 902716 | 893939 | 8777 / 939 | 16,5 % |
| Neu | Defensiv | 1901 | 9 | 10/9/9/10/9/9/10/10 | 960591 | 955085 | 5506 / 917 | 17,6 % |
| Neu | Defensiv | 1902 | 9 | 10/9/9/9/9/9/10/10 | 903880 | 880351 | 23529 / 1064 | 18,9 % |
| Neu | Defensiv | 1903 | 9 | 10/9/9/10/9/9/10/9 | 908593 | 900733 | 7860 / 897 | 19,3 % |
| Neu | Ausgewogen | 1901 | 9 | 10/9/9/9/9/9/10/9 | 833481 | 825999 | 7482 / 950 | 19,0 % |
| Neu | Ausgewogen | 1902 | 9 | 10/9/9/9/9/9/10/9 | 832398 | 825999 | 6399 / 1043 | 19,1 % |
| Neu | Ausgewogen | 1903 | 9 | 10/9/9/9/9/9/10/9 | 835932 | 825999 | 9933 / 871 | 18,9 % |
| Neu | Rumpf | 1901 | 10 | 10/8/1/10/9/1/1/1 | 580892 | 572913 | 7979 / 564 | 21,6 % |
| Neu | Rumpf | 1902 | 10 | 10/8/1/10/9/1/1/1 | 586760 | 572913 | 13847 / 622 | 21,4 % |
| Neu | Rumpf | 1903 | 10 | 10/8/1/10/9/1/1/1 | 582728 | 572913 | 9815 / 633 | 22,3 % |

## Rumpf 8 und Langzeitpreise

Der ausgewogene Rumpf-8-Build wurde zusätzlich mit 30 Hz geprüft. Seed 1901 gewann mit Rumpf 8 nach 301,4 aktiven Minuten, mit 98 Niederlagen und 98 Wiederholungen. Der Rumpf war gedeckelt, Module durften regulär weiter ausgebaut werden. Die 10-Hz-Vergleiche mit Rumpf 8 stehen in [den Messdaten](../artifacts/BAL0608_refined_hull8.json). Erfolgreiche Läufe 3/3. Der 30-Hz-Lauf steht [hier](../artifacts/BAL0608_refined_hull8_30hz.json).

| Seed | Rumpf 11 Tag / aktive min | Rumpf 12 Tag / aktive min | NG+ am Ende |
|---|---|---|---:|
| 1901 | 8 / 438,6 | 13 / 745,0 | 4 |
| 1902 | 8 / 437,8 | 13 / 743,5 | 4 |

Langzeitlauf mit priorisiertem Rumpfausbau und regulären NG+-Wiederholungen. [Rohdaten](../artifacts/BAL0608_refined_longterm.json).

## Einordnung und Grenzen

Rumpf 3 bleibt deutlich früher als nach drei bis vier Tagen erreichbar. Das Ziel wäre bei 60 Minuten täglich mit sehr hohen Frühpreisen zu erzwingen und würde die Ausbauwahl einschränken. Kumulierte Erstabschluss-, Quest- und Meilensteinbelohnungen ermöglichen weiterhin einzelne direkt aufeinanderfolgende Käufe. Der erste Kanonenkauf bleibt günstig; die folgenden frühen Stufen kosten mehr. Ein Vergleich ohne diese Ausnahme ist in [der Zwischenvariante](../artifacts/BAL0608_strategies.json) enthalten.

Die Teststeuerung nutzt Schildimpuls und Übermodus automatisch, zielt direkt und wiederholt nach Niederlagen eine vorherige normale Mission. Das erzeugt teils viele Wiederholungen. Höhere Preise erhöhen in mehreren Pfaden die Zahl der Niederlagen. Die Zahlen sind modellabhängig und keine Garantie für manuelles Spiel. Es wurden keine produktiven Spielstände geändert.

## Tests

Vollständige Suite in vier isolierten Gruppen mit insgesamt 674 bestandenen Tests. [Testprotokoll](../artifacts/BAL0608_implementation_tests.log). Die Preis- und Rabattprüfungen decken die Werftkaufpfade ab.

## Reproduktion

```powershell
python -B tools/simulate_bal_06_08_strategies.py --out artifacts/BAL0608_strategies.json
python -B tools/simulate_bal_06_08_strategies.py --modes refined --workers 3 --out artifacts/BAL0608_refined.json
python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies balanced --hull-cap 8 --days 10 --workers 3 --out artifacts/BAL0608_refined_hull8.json
python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies balanced --seeds 1901 --hull-cap 8 --hz 30 --workers 1 --out artifacts/BAL0608_refined_hull8_30hz.json
python -B tools/simulate_bal_06_08_strategies.py --modes refined --strategies hull --seeds 1901 1902 --workers 2 --days 60 --continue-ng --out artifacts/BAL0608_refined_longterm.json
python -B tools/run_bal_06_08_tests.py
python -B tools/report_bal_06_08_strategies.py
```
