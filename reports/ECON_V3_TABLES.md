# Wirtschaft V3 – Modelltabellen

Alle Werte sind Langzeitmodellwerte. Zeitangaben als P10/Median/P90 in Tagen. Bei >60 ist der Abschluss innerhalb des Horizonts nicht nachgewiesen. Die einzelnen Läufe stehen in ECON_LONG_MODEL.jsonl, die 432 Dreiergruppen in ECON_SCENARIO_SUMMARY.csv.

## 60 Minuten, ausgewogener Ausbau, tägliche Abwesenheit

| Modell | Investition | R8 | R10 | Kampagne | Credits Tag 60 | Cores Tag 60 | Züge Tag 60 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| current | ship | 4/4/4 | 7/7/7 | 3/3/3 | 21670954 | 19 | 2980 |
| current | summon | 4/4/4 | 7/7/7 | 3/3/3 | 22757159 | 13 | 3040 |
| current | balanced | 4/4/4 | 7/7/7 | 3/3/3 | 21462796 | 36 | 2960 |
| A | ship | 6/6/6 | 11/11/11 | 4/4/4 | 7220197 | 7 | 270 |
| A | summon | 6/6/6 | 10/11/11 | 4/4/4 | 7396387 | 13 | 280 |
| A | balanced | 6/6/6 | 11/11/11 | 4/4/4 | 6437241 | 22 | 220 |
| B | ship | 6/6/6 | 12/12/12 | 4/4/4 | 20017020 | 23 | 2910 |
| B | summon | 6/6/6 | 12/12/12 | 4/4/4 | 20804603 | 31 | 2960 |
| B | balanced | 6/6/6 | 12/12/12 | 4/4/4 | 19534472 | 17 | 2890 |
| C | ship | 7/7/7 | 14/14/15 | 4/4/4 | 11742764 | 30 | 350 |
| C | summon | 7/7/7 | 14/14/14 | 4/4/4 | 12179283 | 4 | 380 |
| C | balanced | 7/7/7 | 14/14/14 | 4/4/4 | 10916678 | 34 | 300 |

## Championentwicklung bei ausgewogener Investition

Jeweils vollständige Entwicklung, einschließlich Besitz, fünf Sternen und Level 80. Referenzteam Lunara, Kuroi, Nova, Lyra, Ingenieur. Einzelwerte nutzen dieselbe Shard-Verteilung; Solaris ist eine nicht eingesetzte Vergleichsidentität.

| Modell | Ingenieur | Lyra | Nova | Kuroi | Lunara | Solaris | Team |
| --- | --- | --- | --- | --- | --- | --- | --- |
| current | 21/22/22 | 21/22/22 | 21/22/22 | 21/22/22 | 21/22/22 | 33/33/33 | 21/22/22 |
| A | 32/32/32 | 32/32/32 | 32/32/32 | 32/32/32 | 32/32/32 | 33/33/33 | 32/32/32 |
| B | 22/23/23 | 22/23/23 | 22/23/23 | 22/23/23 | 22/23/23 | 33/33/33 | 22/23/23 |
| C | 31/31/32 | 31/31/32 | 31/31/32 | 31/31/31 | 31/31/31 | 33/33/33 | 31/31/32 |

## Entwicklung nach Prüftag

Ausgewogene Investition, 60 Minuten, tägliche Abwesenheit. Median über drei Seeds.

| Modell | Tag | Rumpf | Sektor/Stufe | Credits | Cores | Züge | Forschung | Käufe |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| current | 1 | 4 | 5/10 | 519 | 34 | 50 | 0 | 34 |
| current | 3 | 7 | 2/1 | 12621 | 18 | 200 | 0 | 61 |
| current | 7 | 10 | 1/10 | 6573 | 35 | 420 | 4 | 89 |
| current | 14 | 11 | 1/13 | 6792 | 36 | 820 | 6 | 107 |
| current | 21 | 11 | 12/1 | 212205 | 28 | 1180 | 8 | 123 |
| current | 30 | 12 | 14/4 | 613368 | 16 | 1550 | 11 | 139 |
| current | 45 | 12 | 10/1 | 9756291 | 33 | 2280 | 11 | 140 |
| current | 60 | 12 | 14/12 | 21462796 | 36 | 2960 | 11 | 140 |
| A | 1 | 3 | 5/5 | 577 | 19 | 10 | 0 | 26 |
| A | 3 | 6 | 14/13 | 13332 | 15 | 40 | 0 | 52 |
| A | 7 | 8 | 11/11 | 25099 | 41 | 70 | 0 | 69 |
| A | 14 | 10 | 12/1 | 42482 | 47 | 90 | 5 | 95 |
| A | 21 | 10 | 7/10 | 31195 | 26 | 140 | 5 | 106 |
| A | 30 | 11 | 10/4 | 40887 | 49 | 140 | 8 | 121 |
| A | 45 | 12 | 6/5 | 578503 | 15 | 170 | 11 | 137 |
| A | 60 | 12 | 11/7 | 6437241 | 22 | 220 | 11 | 139 |
| B | 1 | 4 | 5/10 | 640 | 35 | 50 | 0 | 32 |
| B | 3 | 6 | 15/6 | 14159 | 24 | 170 | 0 | 57 |
| B | 7 | 8 | 13/4 | 23506 | 41 | 400 | 0 | 76 |
| B | 14 | 10 | 13/9 | 155597 | 49 | 760 | 5 | 103 |
| B | 21 | 11 | 8/15 | 112898 | 59 | 1100 | 8 | 119 |
| B | 30 | 12 | 11/7 | 152679 | 27 | 1490 | 11 | 135 |
| B | 45 | 12 | 7/7 | 8037133 | 41 | 2200 | 11 | 140 |
| B | 60 | 12 | 12/6 | 19534472 | 17 | 2890 | 11 | 140 |
| C | 1 | 3 | 5/8 | 1431 | 26 | 10 | 0 | 29 |
| C | 3 | 6 | 14/11 | 13043 | 31 | 40 | 0 | 54 |
| C | 7 | 8 | 11/14 | 4512 | 46 | 80 | 0 | 72 |
| C | 14 | 10 | 12/3 | 36362 | 44 | 130 | 2 | 93 |
| C | 21 | 11 | 7/11 | 70988 | 23 | 160 | 7 | 108 |
| C | 30 | 11 | 10/6 | 789161 | 48 | 190 | 8 | 123 |
| C | 45 | 12 | 6/7 | 2966977 | 27 | 210 | 11 | 139 |
| C | 60 | 12 | 11/8 | 10916678 | 34 | 300 | 11 | 140 |

## Aktive und passive Credits

60 Minuten, ausgewogene Investition, tägliche Abwesenheit, kumuliert bis Tag 60. Median je Quelle über drei Seeds. Quests und Meilensteine separat.

| Modell | Kampf | Offline | Aufgaben/Meilensteine | Offlineanteil gesamt |
| --- | ---: | ---: | ---: | ---: |
| current | 24383631 | 8035427 | 194580 | 24.6 % |
| A | 11220506 | 5909737 | 157840 | 34.2 % |
| B | 23749464 | 7930670 | 191180 | 24.9 % |
| C | 15961023 | 6686837 | 194920 | 29.3 % |
