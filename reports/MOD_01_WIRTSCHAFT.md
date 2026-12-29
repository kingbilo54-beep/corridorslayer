# MOD-01 – Wirtschaft der Endless-Prüfpunkte

**Ergebnis für S15, Seed 1901.** In 6.999,61 aktiven Sekunden brachte der zusammenhängende Lauf bis W100 ursprünglich 46.200 Credits und 10 Data Cores. Mit derselben Kampfzeit und den neuen Regeln erhält er **71.132 Credits und 16 Cores**. In der gleichen Zeit wären rechnerisch 13 gesicherte Abschnitte W1–10 zu je 527,17 s möglich, selbst ohne Neustartkosten. Sie zahlen vor wie nach der Änderung 60.060 Credits und 12 Cores nach Limit. Der Vorteil des Weiterspielens beträgt damit 18,4 % Credits und 33,3 % Cores. Eine angefangene vierzehnte Runde liefert keinen weiteren gesicherten Abschnitt. Der Vergleich gilt für diesen Seed und erfolgreiche Abschlüsse.

## Produktive Regel

Die [Abrechnung](../endless_system.py) behält B(s) = floor(40 + 25 × (s−1) − 15/16 × max(0,s−7)² + 0,5) bei. Die gespeicherte Basis A enthält pro normaler Welle B, pro Boss 5B. L ist der bestehende Logistikbonus bis 0,15 und H der Herausforderungsbonus 0 oder 0,10. W ist die abgeschlossene Bosswelle.

- **Alt** – floor(A × (1 + L + H)) und 1 Core je Prüfpunkt. Bis W200 ergaben zehn Wellen 14B, danach zwei Gruppen zu 9B.
- **Neu** – floor(A × F(W) × T × (1 + L + H)). Der feste Faktor F verläuft linear zwischen W10 ×1,00, W30 ×1,40, W100 ×1,90 und W500 ×2,70. Zwischenwerte werden auf Tausendstel abgerundet. Ab W500 bleibt F konstant. T ist bis W200 gleich 1, ab W205 gleich 7/9. Damit ergibt ein Fünferabschnitt vor F und Boni 7B. Die zwei häufigeren Sicherungen halbieren die Zahl ungesicherter Wellen. In S15 zahlen W205 und W210 ohne Bonus 4.874 und 4.897 Credits.
- **Data Cores** – je 1 bis W40, 2 von W50 bis W200, danach 1 je fünf Wellen. Das erhält zwei Cores pro zehn Wellen über den Taktwechsel. Frühe Cores bleiben bewusst unverändert. Zwischen W10 und W40 kann der Core-Ertrag je Stunde noch sinken.
- **Bestandsschutz** – offene Abschnitte behalten ihre Basis und erhalten den Faktor genau einmal bei erfolgreicher Sicherung. Bei Abbruch verfällt die ungesicherte Basis. Abgerechnete Beträge werden weder nachgezahlt noch gekürzt. Slot, Lauf-ID und Prüfpunkt sichern die Buchung. Die Anzeige nennt die tatsächlich gutgeschriebenen Beträge und gegebenenfalls das 24-h-Limit.
- Erstabschluss-Juwelen, einmalige Meilensteine, Wirtschaft V3 außerhalb von Endless und Kampfstärke bleiben unverändert. Weder der Faktor noch das Limit hängen vom Spielerbuild ab.

## Vergleich je aktiver Stunde vor weiteren Budgetkürzungen

Automatisierte 30-Hz-Proben im produktiven PvE-Pfad, NG+0, Druck 0, Standard, temporäre Daten. Jeweils volle Hülle am Abschnittsstart, dann Zustände übernommen. W191–210 lief zusammenhängend. Die Spalten verwenden dieselben gemessenen Kampfzeiten. Die schwächere Vergleichskurve verwendet min(1,60, 1 + 0,007 × (W−10)), denselben Takt und dieselben Core-Stufen wie die neue Kurve. Sie bleibt in beiden S7-Proben und in S15 bei Seed 1729 unter W1–10. Die steilere Anfangskurve berücksichtigt die schnell steigende Gegnerzahl.

| Profil / Seed | Wellen | Sekunden | Credits/h alt | bis ×1,60 | neu | DC/h alt → neu |
|---|---|---:|---:|---:|---:|---:|
| S1 / 1901 | 1–10 | 389 | 5.180 | 5.180 | 5.180 | 9,25 → 9,25 |
| S7 / 1901 | 1–10 | 484 | 19.773 | 19.773 | 19.773 | 7,43 → 7,43 |
| S7 / 1901 | 41–50 | 653 | 14.655 | 18.754 | 22.594 | 5,51 → 11,02 |
| S7 / 1901 | 91–100 | 787 | 12.164 | 19.462 | 23.111 | 4,57 → 9,15 |
| S7 / 1729 | 1–10 | 479 | 19.977 | 19.977 | 19.977 | 7,51 → 7,51 |
| S7 / 1729 | 91–100 | 773 | 12.389 | 19.823 | 23.540 | 4,66 → 9,32 |
| S15 / 1901 | 1–10 | 527 | 31.550 | 31.550 | 31.550 | 6,83 → 6,83 |
| S15 / 1901 | 41–50 | 634 | 26.224 | 33.564 | 40.438 | 5,68 → 11,35 |
| S15 / 1901 | 91–100 | 758 | 21.934 | 35.095 | 41.675 | 4,75 → 9,50 |
| S15 / 1901, Logistik 36 SP | 91–100 | 757 | 25.282 | 40.447 | 48.032 | 4,76 → 9,52 |
| S15 / 1729 | 1–10 | 459 | 36.257 | 36.257 | 36.257 | 7,85 → 7,85 |
| S15 / 1729 | 91–100 | 791 | 21.023 | 33.636 | 39.943 | 4,55 → 9,10 |
| S15 / 1901 | 191–200 | 760 | 21.883 | 35.013 | 45.954 | 4,74 → 9,47 |
| S15 / 1901 | 201–210 | 812 | 26.347 | 32.787 | 43.339 | 8,87 → 8,87 |
| S15 / 1729 | 201–210 | 809 | 26.429 | 32.889 | 43.474 | 8,90 → 8,90 |
| S15 / 1901 | 491–500 | 893 | 23.956 | 29.812 | 50.211 | 8,07 → 8,07 |

**Risiko.** Die automatisierte Steuerung setzt Fähigkeiten ein und weicht nicht manuell aus. S1 verlor bei W91 nach 57 s und erhielt in allen Varianten null. Bei gleicher Dauer erfolgreicher und verlorener Versuche und sicherem W10 benötigt S15 für mehr Credits/h auf W91–100 bei Seed 1901 mindestens rund 76 % Erfolg, bei 1729 rund 91 % (Rate W10 / Rate W100). Dies sind rechnerische Schwellen, keine gemessenen Siegquoten. W201–210 dauert etwas länger als W191–200 und sichert bereits die Hälfte bei W205. Eine stetige Steigerung für jeden einzelnen Abschnitt oder jedes Schiff ist nicht garantiert.

## Rollierendes Budget pro Slot

Jede Zahlung berücksichtigt alle tatsächlich erhaltenen wiederholbaren Erträge der letzten 86.400 s über Varianten, NG+ und Neustarts hinweg. Mit w = min(W, 500) und d = max(0, w−100) gelten 100.000 + 125 × d Credits und 12 + clamp(floor(w/10)−6, 0, 4) + floor(d/50) Cores. Ein Neustart bei W1 verwendet wieder die unteren Grenzen, mit unverändertem Verbrauch. Die Erweiterung verfällt als Zugriffsmöglichkeit, sobald der Spieler nur noch frühe Abschnitte spielt.

Reine Abrechnungsprobe für S15 innerhalb eines Fensters, ohne Boni. Alle Spalten verwenden dieselbe **neue** Bruttoformel. Ein durchgehender Kampf wurde nur bis W100 gemessen.

| Bis | Brutto Credits / DC | Mit bisherigem Limit | Neues Limit angewandt |
|---|---:|---:|---:|
| W50 | 30.552 / 6 | 30.552 / 6 | 30.552 / 6 |
| W100 | 71.132 / 16 | 71.132 / 12 | 71.132 / 16 |
| W150 | 116.406 / 26 | 100.000 / 12 | 106.250 / 17 |
| W200 | 163.990 / 36 | 100.000 / 12 | 112.500 / 18 |
| W500 | 497.296 / 96 | 100.000 / 12 | 150.000 / 24 |

Die bisherigen Limits hätten trotz längerer Kämpfe schon vier Cores bis W100 abgeschnitten. Die neuen Grenzen geben tieferen Läufen zusätzlichen Ertrag, begrenzen aber sehr lange Sitzungen weiterhin deutlich. Bei ausgeschöpftem Budget kann ein Prüfpunkt auch null auszahlen. Logistik steigert die S15-Zahlung bei W100 von 8.778 auf 10.094 Credits, solange Platz bleibt. Eine höhere Obergrenze allein für Logistik gibt es nicht.

## Abgleich mit Kampagne und Nachweis

Acht zusätzliche erfolgreiche V3-Wiederholungen von Mission 3 und 15 in S7 und S15 mit beiden Seeds, identischem Radar und ohne Quests. Für eine Vergleichsgröße werden die gemessenen Beträge und Zeiten 9:1 gewichtet. Daraus folgen rund **48.035 Credits/h in S7** und **127.161 in S15**. Allein der garantierte Finalboss-Core ergibt 11,52 bzw. 10,12 DC/h. Mit unabhängigen V3-Würfen ergibt das Modell rund 21,66 bzw. 30,02 DC/h. Pro zehn Missionen wurden gewichtet 37 reguläre Kills und ein Boss angesetzt, also 1 + Radarbonus + 37 × 0,12 × (0,10 + Radarbonus) Cores mit Radarbonus 0,08 bzw. 0,28. Diese Hochrechnung ersetzt keine langfristige Dropstatistik. Die Endless-Proben bleiben unter dieser Kampagnenreferenz.

- [Profile und Steuerung](../tools/probe_mod01_concept.py) – S7 mit R6, K7, Antrieb 7, Radar 5, S15 mit R12 und Modulen 15. Ohne SP außer der ausgewiesenen Logistikprobe. Keine Champion-Beiträge.
- [Vorhandene Zeiten](MOD_01_RUNTIME_VALIDATION.json), [ergänzende Abschnitte](MOD_01_REWARD_PROBES.json) und [W1–100](MOD_01_REWARD_CHAIN.json) enthalten die ursprünglichen Buchungen. Der [Vergleich](MOD_01_REWARD_COMPARISON.json) trennt Nachrechnung und neue Live-Prüfungen. Zeitangaben basieren auf den summierten, je Welle auf Hundertstel gerundeten aktiven Sekunden.
- `python -B tools/validate_endless.py --economy --out vergleich.json` rechnet die archivierten Zeiten mit der produktiven Abrechnung nach und spielt drei Abschnitte sowie die acht Kampagnenproben erneut. Alle drei neuen PvE-Prüfungen ergaben exakt die erwarteten Beträge. S7 W91–100 bei 1729 brachte 5.054 / 2, S15 Logistik W91–100 bei 1901 brachte 10.094 / 2 und S15 W201–210 bei 1729 brachte 9.771 / 2.
- 99 Regressionstests erfolgreich mit `python -B -m unittest test_endless test_economy_v3 test_logistics_v2 test_mode_interior_closure test_save_slots test_progression` bei `PYTHONPATH=tests`, temporärem Datenordner und Dummy-SDL. Offen bleiben manuelle Langzeitabnahme, höhere NG+- und Druckstufen, Build-Balance sowie mobile Speicheroptimierung.
