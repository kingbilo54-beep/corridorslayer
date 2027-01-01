# BAL-01, 09, 11–14 · Automatisierte PvE-Proben

Neun aktive 30-Hz-Läufe mit je 60 Minuten pro Spieltag, Seeds 1901–1903. Das Werkzeug [V3-Validierung](../tools/economy_v3_final_validation.py) verwendet das C2-Modell mit finalen Preisen und simuliert Käufe und Einnahmen. Die Gefechte laufen in PvE. Die Modellrechnung ist keine Aufzeichnung eines manuellen Durchgangs.

| Strategie | Seed | R8 / R9 / R10 (Tag) | Finale (Tag, min) | Siege / Niederlagen / Wiederholungen | Credits gesamt / offline / Rest |
|---|---:|---|---|---|---|
| balanced | 1901 | 5.0/7.01/11.04 | 9.03 / 590 | 663 / 105 / 438 | 2023833 / 349987 / 4551 |
| balanced | 1902 | 5.0/7.0/11.03 | 9.03 / 585 | 653 / 108 / 428 | 2027966 / 342726 / 8684 |
| balanced | 1903 | 5.0/7.01/11.04 | 9.04 / 591 | 662 / 106 / 437 | 2025707 / 350738 / 6425 |
| defense | 1901 | 4.03/6.03/11.03 | 7.00 / 422 | 492 / 68 / 267 | 1289141 / 249059 / 9045 |
| defense | 1902 | 4.03/6.02/11.01 | 7.00 / 422 | 490 / 70 / 265 | 1330738 / 250839 / 9878 |
| defense | 1903 | 4.04/6.04/12.0 | 7.00 / 422 | 491 / 68 / 266 | 1252761 / 224426 / 13165 |
| offense | 1901 | 4.0/5.04/10.01 | 6.02 / 386 | 469 / 64 / 244 | 1192718 / 186095 / 24723 |
| offense | 1902 | 4.0/5.03/10.0 | 6.01 / 373 | 460 / 59 / 235 | 1196066 / 188097 / 28071 |
| offense | 1903 | 4.0/5.03/10.0 | 6.01 / 371 | 455 / 59 / 230 | 1184138 / 205698 / 16143 |

Alle neun Läufe gewinnen das erste Finale mit R9. Die R8- und R10-Zielzeiten werden unterschritten. Die hohen Wiederholungszahlen hängen auch von der automatisierten Einkaufsstrategie ab. Keine Preis- oder Balanceänderung.

### Ausrüstung beim ersten Sieg über S15/15

Die Spalten folgen der Reihenfolge Kanone, Schild, Panzerung, Reaktor, Antrieb, Hangar, Radar, Reparatur. Die Kaufwege umfassen alle regulären Einnahmen und Ausgaben des jeweiligen Modelllaufs. Das Offline-Einkommen ist bereits in den Gesamteinnahmen enthalten.

| Strategie | Seed | Stufen | Offline-Anteil | Siegquote |
|---|---:|---|---:|---:|
| balanced | 1901 | 10/10/11/10/11/11/11/11 | 17.3 % | 86.3 % |
| balanced | 1902 | 10/10/11/10/11/11/11/11 | 16.9 % | 85.8 % |
| balanced | 1903 | 10/10/11/10/11/11/11/11 | 17.3 % | 86.2 % |
| defense | 1901 | 10/10/10/9/9/9/9/10 | 19.3 % | 87.9 % |
| defense | 1902 | 10/10/10/9/9/9/10/10 | 18.8 % | 87.5 % |
| defense | 1903 | 10/10/10/9/9/9/9/10 | 17.9 % | 87.8 % |
| offense | 1901 | 10/9/9/9/10/9/10/9 | 15.6 % | 88.0 % |
| offense | 1902 | 10/9/9/9/10/9/10/9 | 15.7 % | 88.6 % |
| offense | 1903 | 10/9/9/9/10/9/10/9 | 17.4 % | 88.5 % |

## Kontrollierte Zweiphasenproben

[Messskript](../tools/roadmap1_balance.py) mit den drei Seeds, je 24 SP bei R9. MAX ist eine ergänzende Obergrenze. T = Zeitlimit bei 120 s. Angriffe zählen beobachtete Übergänge in die Feuerphase der regulären Sequenz, keine einzelnen Projektiltreffer oder Sonderaktionen. Resthülle und Zeiten sind Mediane über alle drei Läufe.

| Schiff / Baum | Sektor | Schild | W/L/T | Sekunden | Hülle % | Angriffe | Phasen |
|---|---:|---|---|---:|---:|---:|---|
| R9 / A | 15 | True | 3/0/0 | 62.8 | 78.65 | 17 | [1, 2] |
| R9 / A | 15 | False | 3/0/0 | 62.8 | 64.12 | 17 | [1, 2] |
| R9 / D | 15 | True | 0/0/3 | 120.0 | 54.78 | 35 | [1, 2] |
| R9 / D | 15 | False | 0/0/3 | 120.0 | 25.71 | 35 | [1, 2] |
| R9 / B | 15 | True | 0/0/3 | 120.0 | 67.19 | 35 | [1, 2] |
| R9 / B | 15 | False | 0/0/3 | 120.0 | 42.69 | 35 | [1, 2] |
| R9 / U | 15 | True | 0/0/3 | 120.0 | 99.07 | 34 | [1, 2] |
| R9 / U | 15 | False | 0/0/3 | 120.0 | 78.46 | 34 | [1, 2] |
| R9 / K | 15 | True | 1/0/2 | 120.0 | 56.8 | 34 | [1, 2] |
| R9 / K | 15 | False | 1/0/2 | 120.0 | 27.73 | 34 | [1, 2] |
| R9 / L | 15 | True | 0/0/3 | 120.0 | 56.94 | 34 | [1, 2] |
| R9 / L | 15 | False | 0/0/3 | 120.0 | 27.88 | 34 | [1, 2] |
| MAX / A | 1 | True | 3/0/0 | 10.2 | 100.0 | 0 | [1] |
| MAX / A | 11 | True | 3/0/0 | 11.07 | 100.0 | 0 | [1] |
| MAX / A | 15 | True | 3/0/0 | 14.27 | 99.86 | 2 | [1, 2] |

Die drei MAX-Proben gegen S1/15 entleeren die erste Form mit dem ersten direkten Treffer, aber die gesamte Begegnung dauert rund zehn Sekunden. Das ist kein Beleg für einen Fehler der Kampagnenkurve. Im R9-Vergleich ist Arsenal beim Tempo vorne, Überleben hält die Hülle am besten. Der Schildimpuls erhöht die Resthülle deutlich. Zeitlimits sind keine Niederlagen.

[108 Wiederholungen](../tools/economy_v3_boss_probe.py) mit [gespeicherten Kaufständen](ECON_V3_BOSS_SNAPSHOTS.json) aus dem früheren Wirtschaftslauf. Siege je 18 Proben in S11/15 und S15/15 ohne Schild 7/1, früh 9/3, reaktiv 9/9. Die Eingaben enthalten frühe Niederlagen und spätere Siegprofile. Die manuelle Bedienbarkeit bleibt offen.
