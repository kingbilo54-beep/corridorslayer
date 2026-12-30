# TEC-11 · Entscheidungsvorlage zur Gesamtbalance

## Technischer Abschluss · Produktivstand

**A und C sind aktiv.** Das erste Finale und die NG+-Untergrenze aus A bleiben erhalten. Für die Panzerung gilt bis P15 der bisherige Bonus, P16–18 jeweils ×1,20 und P19–27 jeweils ×1,10 auf den kumulierten Bonus mit Rundung an P18. P27 liefert 488.654 Basis-HP. Kanone 1 startet mit 19,2, bis K4 gilt ×1,22, K5–11 ×1,94, K12–15 ×1,45. Der Grundschaden bei K15 beträgt 15.939,14. Am Nullpunkt auf Hoch gelten ×3 auf Sturmangriff und Phasenstoß. Der Sturm behält seinen bisherigen Faktor ×1,85. Die Sonderregel gilt für beide Formen. Die Bedingungen hängen nur von Begegnung, Grad und NG+ ab.

**Optionale Bruchgalaxie.** NG+0 bleibt abgesehen vom Nullpunkt unverändert. Für Grad n von 1 bis 10 gilt HP ×(1 + 0,06n), Schaden ×(1 + 0,35n) bei Bossen bzw. ×(1 + 0,18n) bei regulären Gegnern. Die Pause zwischen Angriffen wird durch 1 + 0,10n geteilt. Bosskämpfe erhalten einen Rissstoß nach 2 s und danach alle 9 − 0,4n s aktiver Gefechtszeit. Der markierte Kreis mit Radius 68 warnt 2 s auf Mittel bzw. 1,5 s auf Hoch. Ein Kontakt verursacht das Dreifache des jeweiligen Bossbasisschadens vor Abwehr. Der Rissstoß unterbricht weder die Angriffsfolge noch schützt er den Boss. Transformation und Phasenstoß haben Vorrang. Die Karte zeigt die festen Bossfaktoren und den Abstand. Auf NG+10 hat der Astralkentaur auf Hoch 1.320.000 HP je Form und 36.900 Basisschaden.

**Offensive Drohnen.** Ab K12 wächst der reine Drohnenschaden um Faktor 1,65 je Kauf statt 1,20. Zusätzlich gilt für D1-Rang r der Faktor 1 + 0,075 × r × max(0, K−11). Bei K15 und D1 Rang 3 ergibt das ×1,90 zusätzlich zum bisherigen D1-Bonus. Die Steigerung betrifft die offensiven Rollen und den Staffelschlag. Jäger, Bomber und Belagerung behalten ihre Rollenfaktoren, Schussintervalle, Zielwahl und Wirkungsgrenzen. Schutz, Stör und Technik erhalten keine zusätzlichen Schüsse. Die gemeinsame Unterstützungsbasis und Referenzwerte der übrigen Nexus-Bäume bleiben getrennt. K11 und darunter bleiben unverändert.

**Kompatibilität.** Die Werft verwendet die Kampfformeln für aktuelle und nachfolgende Werte. Die Hangarvorschau berücksichtigt die tatsächliche Flottenstärke einschließlich Leihdrohne. Ausrüstung, Guthaben, Freischaltungen, Rekorde und V3-Preise bleiben erhalten. Neue Prüfpunkte speichern die maximale Hülle. Für alte Prüfpunkte ohne Maximalwert rekonstruiert der gemeinsame Ladepfad die frühere Hülle anhand der Ausrüstung und erhält den verbleibenden Anteil. Ein Altprüfpunkt mit 43 % Hülle bleibt nach Wiederaufnahme bei 43 %. Die Signatur, Cooldowns und Abrechnung bleiben gültig. Das gilt für Expeditionen, Endless und die drei endlichen Serien.

### Abnahme · Automatisierte PvE-Proben

30 Hz, Seed 1901, feste Position. Die Einzelproben verwenden denselben Ausrüstungsstand wie Abschnitt 3. R12 nutzt die dort beschriebene gemischte Flotte und das Fünferteam. Die Steuerung reserviert den Schildimpuls für den Sturmangriff bei freiwilliger Präzision. Das sind keine manuellen Spieltests.

| Profil | Hülle | Finale 15/15 NG+0 | Resthülle |
|---|---:|---:|---:|
| R9/K10/P14 | 103.000 | 62,80 s | 78,65 % |
| R10/K11/P18 | 287.684 | 33,80 s | 96,37 % |
| R12/K15/P27 | 857.136 | 14,57 s | 99,86 % |

Alle drei aufgezeichneten R9-Siegprofile aus den V3-Kaufpfaden gewannen beim erneuten Test mit reaktivem Impuls. Ohne Impuls gewann nur das defensive Profil. Das R10-Schiff gewann am Nullpunkt auf Hoch mit Impuls in 62,43 s mit 42,37 % Resthülle. Ohne Impuls verlor es nach 53,37 s. Der reguläre Kampagnenstart mit der separaten R12/P10-Referenz und 6 SP Arsenal ergab 59.894 HP sowie 5.494 und 7.967 normale Treffer nach Panzerung mit K11 bzw. K12. Die Werftvorschau und der tatsächliche Ausrüstungswechsel stimmen überein.

| Nullpunkt Hoch, R12 | Zeit | Resthülle | Präzision | Erfasster Drohnenschaden |
|---|---:|---:|---|---:|
| NG+0 Arsenal 24 SP | 21,23 s | 97,00 % | Ja | 20.672 |
| NG+10 Arsenal 24 SP | 25,70 s | 92,52 % | Ja | 38.761 |
| NG+10 Bastion 24 SP | 36,30 s | 89,73 % | Nein | 93.997 |
| NG+10 Drohnenkommando 24 SP | 34,30 s | 22,59 % | Nein | 162.846 |
| NG+10 gemischt 90 SP | 22,43 s | 100 % | Ja | 75.728 |

Die 90-SP-Verteilung ist A36/D24/B12/U6/K6/L6. Ohne aktive Championfähigkeiten endete derselbe 90-SP-Build auf NG+0 mit 99,23 % und auf NG+10 mit 73,53 % Resthülle. Die vier übrigen Gebietsfinale auf Hoch bei NG+10 gewann das 24-SP-Arsenal in 21,27 / 31,87 / 26,90 / 52,03 s. Drei der vier Präzisionsziele gelangen, die Rollabwehr am Glutstrom blieb offen. Der direkte offensive Drohnenwert steigt gegenüber der C-Probe von 504 auf 1.802 bei Arsenal und von 553 auf 3.165 bei Drohnenkommando. Die Erfassung kann Übertreffer enthalten. Ohne aktive Championfähigkeiten sank die Resthülle bei Arsenal von 97,33 % auf NG+0 über 81,32 % auf NG+5 auf 63,61 % auf NG+10. Aktive Heilung kann Verluste ausgleichen. In der Meisterserie gewann Arsenal sieben Kämpfe in 141,77 s, Drohnenkommando in 185,37 s. Beide erreichten fünf Siegel. Drohnenkommando erzielte im Abschnitt W91–100 909.812 direkten Drohnenschaden und 22.560 Flächenschaden gegenüber 1.481.318 Kanonenschaden. Die 740,93 s ergaben 8.778 Credits und zwei Cores. Der Abschnitt begann mit voller Hülle.

**Vollständige Regression.** 1.047 von 1.047 Tests bestanden in 264,95 s mit python -B -m unittest discover -s tests -q und temporärem Datenordner. Der erste Lauf fand die veraltete Annahme durchgehend steigender absoluter Panzerungsgewinne. Der korrigierte Test prüft die drei Abschnitte und die konkreten Grenzwerte.

**Manuelle Beta-Abnahme.** Prüfen, ob Rissstoß und Sturm für verschiedene Positionen und Touch rechtzeitig erkennbar sind. Besonders die Rollabwehr im Glutstrom und das zweite Sturmfenster bei Bastion und Drohnenkommando auf NG+10 prüfen. Die automatisierte Steuerung verfehlte dort die Präzision. Heilung und Schutz beim vollen Nexus, kontinuierliche Versorgung in langen Serien sowie die Wahl zwischen Jäger, Bomber und Belagerung mit Modulen beobachten. R8/R10 und Championzeiten wurden nicht neu simuliert. Die letzten V3-Messungen bleiben die wirtschaftliche Referenz.

[Einzelkämpfe](../tools/tec11_compare.py) · [Serien](../tools/tec11_series.py) · [Kampagnenstart](../tools/playtest_final_curve.py) · [Werftprüfung](../tests/test_shipyard_comparison.py) · [Prüfpunkte](../expedition_checkpoint.py)

## Frühere Entscheidung · NG+-Finale und Vergleich B/C

**A ist produktiv.** Nur der Astralkentaur in 15/15 erhält die beiden NG+-Untergrenzen aus Abschnitt 4. Sein Sturmangriff verwendet ×1,85 in beiden Formen. NG+0 behält 383.126 HP pro Form und 1.919 Basisschaden. Bei NG+1 gelten 386.957,26 und 1.926,676 vor Rundung. Das R10-Profil gewinnt bei NG+1 in 33,83 statt 13,40 s. Der Kampfabschluss bleibt mit 98,41 % Resthülle komfortabel. [Produktiver Pfad](../pve_system.py) · [Regression](../tests/test_astral_centaur_finale.py)

**Empfehlung.** C als nächsten Teststand bevorzugen, B verwerfen. Vor einer produktiven Änderung die Wirkung der Verteidigung auf Hoch und die optionalen Ziele schärfen. Selbst C lässt dem maximalen Schiff noch große Reserven. Eine weitere lineare Kürzung der Hülle würde den Anreiz für teure Panzerungskäufe schmälern. Wirtschaft V3 und die bereits erworbenen Stufen bleiben erhalten.

### Kontrollierte Einzelkämpfe

30 Hz, automatisierte PvE-Proben, Seed 1901, feste Position. A bezeichnet den produktiven Stand einschließlich der Finalkorrektur. B und C ersetzen nur im Prozess die Panzerung und Kanone. In den ausgewiesenen Druckproben kommt für beide Varianten ×3 auf Sturmangriff und Phasenstoß am Nullpunkt auf Hoch hinzu. Alle anderen Serien verwenden ihren regulären Angriffsdruck. Der Vergleich ist historisch. Die Werkzeuge verwenden inzwischen die produktiven Formeln.

C übernimmt B bis P18 und die gesamte B-Kanone. Ab P19 gilt rund(207.237 × 1,10^(P−18)). Der reine Panzerungsbonus erreicht P19 227.961, P23 333.757, P26 444.231 und P27 488.654. Der letzte Kauf bringt weitere 44.423 Basis-HP bzw. 73.238 HP mit L60 und Lunara. Die Werftstufen und die übrigen Ausrüstungsparameter entsprechen Abschnitt 3.

| Profil, 24 SP Arsenal | Hülle A / B / C | Finale NG+0, Zeit A / B / C | Resthülle A / B / C |
|---|---:|---:|---:|
| R9 K10 P14 | 103.000 / 103.000 / 103.000 | 62,80 / 62,80 / 62,80 s | 78,65 / 78,65 / 78,65 % |
| R10 K11 P18 | 660.961 / 287.684 / 287.684 | 33,80 / 33,80 / 33,80 s | 98,42 / 96,37 / 96,37 % |
| R12 K15 P27 | 55.781.899 / 1.814.411 / 857.136 | 12,17 / 14,57 / 14,57 s | 99,997 / 99,936 / 99,864 % |

Zusätzlich drei reale Kaufpfade aus den [V3-Siegprofilen](ECON_V3_BOSS_SNAPSHOTS.json) mit dem [Wiederholungswerkzeug](../tools/economy_v3_boss_probe.py) unter C. Die drei R9-Schiffe haben K10, P9–11 und identische Arsenal- und Logistikränge. Die Kurven greifen an diesen Stufen identisch. Reaktiver Schild 3/3 Siege, sofortiger Einsatz 2/3, ohne Impuls 1/3. Offensiv 50,40 s und 775 HP Rest, defensiv 48,90 s und 7.060 HP, ausgewogen 77,70 s und 5.663 HP. Nur das defensive Profil gewann ohne Impuls, mit 673 HP. Diese Wiederholungen prüfen den ersten Finalsieg, keine vollständigen neuen Wirtschaftsläufe.

**Nullpunkt Hoch** mit Präzision und reaktivem Schild. R10 bei NG+0 mit B/C und Druck ×3 gewann 3/3 in 61,37–62,43 s mit rund 42,36 % Resthülle, ohne Impuls 0/3. A gewann mit Seed 1901 auch ohne Impuls. Auf R12 bei NG+10 gewannen alle folgenden Varianten auch ohne Impuls. Das Präzisionsziel gelang bei jedem dieser 24-SP-Profile nur mit Impuls.

| R12, 24 SP | A · Zeit / Rest | B + Druck · Zeit / Rest | C + Druck · Zeit / Rest | C + Druck ohne Impuls · Rest |
|---|---:|---:|---:|---:|
| Arsenal | 17,30 s / 99,98 % | 22,13 s / 98,69 % | 22,13 s / 97,22 % | 98,11 % |
| Bastion | 20,00 s / 99,99 % | 28,67 s / 98,29 % | 28,67 s / 96,37 % | 94,48 % |
| Drohnenkommando | 19,03 s / 99,98 % | 29,63 s / 97,65 % | 29,63 s / 95,02 % | 92,88 % |

Die Zeiten unterscheiden sich durch die Länge der offenen Angriffsfenster. Ohne Impuls endet der Arsenal-Kampf vorzeitig ohne Siegel. Bastion verhindert mit C und Druck 243.192 Schaden gegenüber 151.207 bei Arsenal, bleibt wegen der längeren Exposition aber mit weniger Resthülle zurück. Ohne Zusatzdruck lagen die C-Restwerte bei 98,50 % für Arsenal und 98,10 % für Bastion. Ein pauschaler Vergleich der Resthülle würde die Schutzwirkung verdecken.

**Drohnen und Champions getrennt.** Bei R12 bleibt die Drohnenbasis 504, mit Drohnenkommando 553. Beim Nullpunkt mit C und Druck liefert die gemischte Flotte bei Arsenal 8.759, bei Drohnenkommando 20.231 gebuchten Schaden. Das sind rund 396 bzw. 683 pro Kampfsekunde. Die direkten Championkontakte ergeben 159.706 bzw. 269.657. Der gemeinsame K15-Basiswert der offensiven Championfähigkeiten fällt von rund 105.400 auf 32.900. Mehr Zeit und andere Trefferfenster können den niedrigeren Einzelwert überkompensieren. Ohne Zusatzdruck bei C und Arsenal blieb die Siegzeit mit und ohne aktive Championfähigkeiten bei 22,13 s. Mit Fähigkeiten wurden 159.706 Champion- und 1.655.972 Kanonenschaden erfasst, ohne 0 und 1.809.943. Die Summen enthalten mögliche Übertreffer. Keine zusätzliche Kürzung der Championfähigkeiten oder der Drohnen.

### Optionale Herausforderungen und Langzeitproben

Alle fünf Gebietsfinale auf Hoch mit R12, 24 SP Arsenal und Präzision. In C mit Druck am Nullpunkt gelangen alle fünf Ziele bei NG+0 und NG+10. NG+10 erhöht HP um 10 % und Schaden um 4 %. Die gezielte Bedienung war für die Siegel wichtiger als der Grad.

| Gebiet | A NG+10 | C NG+0 | C NG+10 | Rest C NG+10 |
|---|---:|---:|---:|---:|
| Splittergürtel | 16,77 s | 18,53 s | 19,23 s | 100 % |
| Relaisbruch | 22,20 s | 27,03 s | 28,27 s | 99,83 % |
| Ionengrab | 19,67 s | 22,97 s | 23,33 s | 98,70 % |
| Glutstrom | 32,70 s | 42,67 s | 46,30 s | 98,96 % |
| Nullpunkt | 17,30 s | 21,23 s | 22,13 s | 97,22 % |

Bei C ohne Zusatzdruck und ohne gezielte Abwehr, Feuerpause oder Modulwahl verfehlte die Steuerung alle fünf Siegel. Vier Siege, Relaisbruch nach 120 s noch offen. Das 90-SP-Profil mit A36/D24/B12/U6/K6/L6 gewann den Nullpunkt auf NG+10 unter C mit Druck in 20,67 s, 99,13 % Rest und Siegel. Bei A gewann es in 16,63 s ohne Siegel. Der zweite Sturm traf bei 12,93 s, direkt am Ende der Schildsperre. Bei C kam er erst bei 14,37 s und wurde abgewehrt. Das ist ein Timingeffekt, kein genereller Beleg für die Überlegenheit einer Kurve.

Die Serien verwenden durchgehende PvE-Zustände zwischen Begegnungen. Endless ist ein Abschnitt ab W91 mit voller Starthülle, kein Lauf ab W1. Es gelten Standarddruck, S15, NG+0, zwei Prüfpunkte mit Versorgung. Die Meisterserie umfasst alle sieben Bosse, Siegel werden behalten. Bei den Serien sind bereits abgeschlossene Vorstufen vorausgesetzt. Ergebnisse sind je eine Probe pro Kombination.

| R12, 24 SP | A | B | C |
|---|---|---|---|
| Endless W91–110 Arsenal | 1.513,47 s · 100 % Minimum | 1.519,53 s · 100 % | 1.519,53 s · 100 % |
| Endless W91–110 Bastion | 1.618,23 s · 100 % | 1.631,80 s · 99,93 % | 1.631,70 s · 99,86 % |
| Meisterserie Arsenal | 107,97 s · 3/7 Siegel · 99,99 % | 143,00 s · 6/7 · 98,39 % | 143,00 s · 5/7 · 96,58 % |
| Meisterserie Bastion | 127,67 s · 6/7 · 99,96 % | 193,57 s · 7/7 · 96,57 % | 193,23 s · 7/7 · 92,73 % |
| Zitadelle Belagerung, Arsenal | 78,17 s · 3/3 | 78,17 s · 3/3 | 78,17 s · 3/3 |
| Instabilität, Arsenal | 79,90 s · 0/3 Siegel | 79,90 s · 0/3 | 79,90 s · 0/3 |
| Expedition S15 Risiko 2, Arsenal | 107,60 s · 3/3 | 107,57 s · 3/3 | 107,57 s · 3/3 |

Alle Serien endeten siegreich. Zitadelle, Instabilität und Expedition jeweils 100 % Resthülle. Die Endless-Auszahlung lag durchgehend bei 17.648 Credits und vier Cores. In der Meisterserie brachte C mit Bastion zwei zusätzliche Siegel bei 50,23 s längerer Spielzeit. Das ist ein sinnvoller Zielkonflikt. Der offensive Build hat jedoch bisher das geringere Hüllenrisiko. Bei der nächsten Probe gezielt die Abwehrfenster und die Häufigkeit tatsächlich erreichender Angriffe in den Gruppenmodi prüfen. Keine weitere pauschale HP-Erhöhung. Die Zeitziele für R8, R10 und Champions wurden nicht neu simuliert.

**Prüfung.** 75 Regressionstests in neun Modulen bestanden. Finale, Bosschronologie und Referenzkurven, Schadensregeln, Wirtschaft V3, Endgame, Endless und Boss Rush. Die vormals auf NG+0 begrenzte Ausnahme im Chronologietest prüft nun die Untergrenze auch bei NG+3. Die übrigen Begegnungen behalten ihren ursprünglichen Gesamtpool.

## Frühere Entscheidungsvorlage

**Ursprüngliche Empfehlung.** Zuerst den Rückgang des Finales in NG+ korrigieren. Danach die späte Panzerungs- und Kanonenkurve zusammen mit zwei gezielten Gefahren auf Hoch erproben. Das erste Finale, die frühen Ausbaustufen, die Kaufregeln und die Wirtschaft V3 bleiben in beiden Vorschlägen erhalten. Die zweite Änderung braucht vor einer Übernahme einen Test mit regulären R9-Siegprofilen und eine Prüfung der langen Modi. Die folgenden Abschnitte 1–7 dokumentieren den Stand vor der Umsetzung von A.

## 1 · Hülle und tatsächlich erworbene Leistung

R steht für Rumpf, P für Panzerung, K für Kanone und L für Spielerlevel. Die [Werftgrenzen](../upgrade_unlocks.py) gestatten auf R10 höchstens P18/K11, auf R11 P23/K13 und auf R12 P27/K15. Der [Hüllenpfad](../hull_progression.py) summiert die Kaufgewinne. Für die Referenz ohne weitere flache Boni gilt

- Rumpfbonus = rund(80 × (1,65^(R−1) − 1) / 0,65).
- Panzerungsbonus Palt = rund(100 × (1,60^(P−1) − 1) / 0,60).
- HP = (1.000 + Rumpfbonus + Panzerungsbonus + flache HP) × (1 + 0,008 × (L−1) + additive HP-Boni) × Kapitänsfaktor.
- Bei R12/P27/L60 mit Lunara und Arsenal ergeben (1.000 + 30.251 + 33.803.849) × 1,472 × 1,12 genau 55.781.899,264 HP. Die Panzerung stellt 99,91 % der Basis. Das ist ein legaler Extremwert. Mit P15 wären es 249.241 HP. [Bisheriger Nachweis](VIS_01_09.md)

**Vorschlag B.** Bis P15 gilt Palt, danach Pneu = rund(119.929 × 1,20^(P−15)). Die 20 % beziehen sich auf den kumulierten Bonus. Jeder Kauf bleibt wirksam. Der Übergang 15 → 16 bringt 23.986 statt rund 72.058 Basis-HP. Der letzte Kauf bringt rund 178.216 statt 12,68 Mio. Basis-HP. Die 1,20 ergibt am Ende ungefähr eine Million reine Panzerungs-HP bei zwölf weiteren Käufen.

| Panzerung | Bonus heute | Vorschlag | Veränderung |
|---|---:|---:|---:|
| 15 | 119.929 | 119.929 | 0 % |
| 18 | 491.747 | 207.237 | −58 % |
| 23 | 5.157.917 | 515.673 | −90 % |
| 27 | 33.803.849 | 1.069.299 | −97 % |

Der Rumpf bleibt vor allem Zugang zu Ausrüstung und Räumen. R11 → R12 bringt bei sonst gleichen Werten rund 11.966 Basis-HP. Bei P23 beträgt dieser Sprung im Vorschlag rund 2,2 % statt 0,23 %. Die großen Gewinne kommen weiterhin aus den neu zugänglichen Käufen. Für bestehende Profile bedeutet eine Freigabe weniger effektive HP bei unveränderten Stufen. Das muss in der Werft vorab sichtbar sein. Laufende Kämpfe und gespeicherte Serien sollten ihre bisherige Berechnung bis zum Ende behalten. Bei einer Umstellung außerhalb des Kampfes den Hüllenanteil erhalten, keine Heilung durch erneutes Laden.

## 2 · Waffen, Drohnen und Champions

Die [Kanone](../rpg_config.py) liefert C = 19,2 × 1,22^min(K−1,3) × 1,94^max(K−4,0). Der Vorschlag verwendet C(min(K,11)) × 1,45^max(K−11,0). Die letzten vier Käufe erhöhen den Basiswert zusammen um Faktor 4,42 statt 14,16. K11 bleibt der höchste reguläre R10-Wert.

| Kanone | Basis heute | Vorschlag |
|---|---:|---:|
| 11 | 3.606 | 3.606 |
| 12 | 6.995 | 5.228 |
| 13 | 13.571 | 7.581 |
| 14 | 26.327 | 10.993 |
| 15 | 51.074 | 15.939 |

Im [Nexus](../skilltree_v2/arsenal.py) gilt im Referenzfall G = 1 + 0,03 × (R−1) + 0,006 × (L−1) + additive Championboni. Der Haupttreffer vor Panzerung ist C × (G + 0,10 × A1). Die Grundfrequenz ist (1 + 0,08 × (Antrieb−1)) / 0,704, multipliziert mit den inversen Champion-Intervallfaktoren. Schnellfeuer und temporäre Boni erhöhen die Frequenz im gemeinsamen Bonusrahmen. Bei vollständigen Treffern liefert die Salve den Faktor 1 + 0,35 × A4. Der Erwartungswert für kritische Treffer ist 1 + p × (kritischer Faktor−1), mit p = min(0,65, 0,02 × (Reaktor−1) + 0,03 × A6) und kritischem Faktor min(2,5, 2 + 0,2 × A9). Die theoretische Leistung ist das Produkt aus Haupttreffer, Frequenz, Salven- und Kritfaktor. Reichweite, Übertreffer, Durchschlag, Deckung und Phasenpausen verändern das Ergebnis im Gefecht.

Drohnen verwenden die separate Basis 19,2 × 1,20^(K−1) × G. Der Grundschaden je Jäger ist davon die Hälfte, multipliziert mit [1 + 0,04 × begrenze(Hangar−7, 0, 8)] und [1 + 0,06 × (Reaktor−1) + Sammlung + 0,05 × D1 + 0,04 × blockierte Plätze]. Leihdrohne ×0,35. Die Grundintervalle rotieren zwischen 1,15, 1,33 und 1,51 s. Rollen, Formation und Zielwahl verändern den tatsächlichen Ertrag. Sechs Plätze bleiben die Grenze. Mit der neuen Kanone steigt das relative Gewicht der Drohnen bei K15 um Faktor 3,20, ihr Rohwert bleibt erhalten.

[Champion V2](../champion_combat_v2.py) verwendet für offensive Fähigkeiten C × (1 + 0,006 × (Championlevel−1)) × (1 + 0,08 × Sterne). Auf 80/5 sind das 2,0636 × C. Kurois isolierte Folge mit drei Kontakten und Abschluss ergibt (3 × 0,55 + 1,35 × 1,65) × diese Basis. Die K15-Basis für Fähigkeiten sinkt von rund 105.400 auf 32.900. Das ist bereits eine starke indirekte Korrektur. Keine zweite Kürzung der Champions. Ingenieurs Grundheilung bei 80/5 beträgt 0,08 × 1,158 × 1,4 = 12,97 % der Hülle vor weiteren Effekten. Auf dem Maxprofil sinkt sie von rund 7,23 Mio. auf 235.000 HP. Prozentheilung bleibt stark, wenn der Gegner kaum Schaden verursacht.

## 3 · Vergleich im PvE-Pfad

**Messungen der ersten Entscheidungsvorlage.** Das Werkzeug wurde für die Folgeprüfung aktualisiert. Automatisierte isolierte Bosskämpfe bei 30 Hz, Seed 1901, feste Position, normale Zielwahl, reaktiver Schildimpuls. Das Werkzeug ersetzt die Kurven nur innerhalb des einzelnen Versuchs. Keine persönlichen Profile, keine Freischaltungen oder Belohnungsbuchungen. Die Ausrüstung liegt innerhalb der Rumpfgrenzen. Die Profile sind nachgebildete Ausbaustände, keine Behauptung über den exakten Kauftag. Die späten Proben setzen bereits erworbene Freischaltungen voraus.

| Schiff | L | K / P | Antrieb / Schild / Reaktor / Hangar / Radar / Reparatur | SP |
|---|---:|---|---|---:|
| R3 | 6 | 4 / 6 | 5 / 4 / 4 / 4 / 5 / 6 | 6 Arsenal |
| R8 | 24 | 9 / 13 | 10 / 10 / 9 / 10 / 10 / 11 | 24 Arsenal |
| R9 | 32 | 10 / 14 | 10 / 11 / 9 / 10 / 10 / 11 | 24 Arsenal |
| R10 | 40 | 11 / 18 | 12 / 12 / 11 / 12 / 12 / 13 | 24 Arsenal |
| R12 | 60 | 15 / 27 | 15 / 15 / 15 / 15 / 15 / 15 | 24 Arsenal |

Bis R10 ohne zusätzliche Champions und Innenraumeffekte. R12 mit Lunara, Ingenieur, Lyra, Nova und Kuroi auf 80/5, je einer Drohne pro Rolle, Fokusfeuer, Totaloffensive und Letzter Bastion, Energie 3/3/2 und kinetischer sowie Strahlabwehr. Die Gegenprobe ändert nur den Nexus-Baum oder den Schildimpuls. Die 24 SP sind bewusst gleich budgetiert. Das ist maximaler Werftausbau, kein maximaler SP-Einsatz. Arsenal nutzt bei 6 SP A1 und A2 je Rang 2 sowie A4 Rang 1. Bei 24 SP sind A1–A6 auf Rang 2 sowie A7 und A8 auf Rang 1.

| Schiff | HP heute → B | Haupttreffer roh heute → B | Drohnenbasis | Geschätzter Haupt-DPS heute → B |
|---|---:|---:|---:|---:|
| R3 | 2.905 | 45 | 21 | ca. 133 |
| R8 | 61.238 | 1.483 | 92 | ca. 8.266 |
| R9 | 103.000 | 3.022 | 117 | ca. 16.845 |
| R10 | 660.961 → 287.684 | 6.144 | 172 | ca. 38.660 |
| R12 | 55.781.899 → 1.814.411 | 96.223 → 30.029 | 504 | ca. 726.090 → 226.600 |

Bei reinem Jägerbeschuss mit Grundintervallen und kritischen Treffern ergeben sich in der Reihenfolge der Tabelle rund 52, 489, 620, 941 und 2.947 Drohnen-DPS. Das letzte Ergebnis ist ein Vergleich mit sechs Jägern. Im Versuch ist die Flotte gemischt. DPS ist eine Rechnung mit idealem Trefferbild vor Panzerung und ohne aktive Fenster. Die Rohwerte sind Stat-Ausgaben. Im tatsächlichen Kampf zählen Zeit bis zum Sieg und gebuchte Hüllenverluste. Die Quellenzähler können Übertreffer enthalten. Beispielsweise lieferte R3 in 110,67 s 9.992 Kanonen- und 4.131 Drohnenschaden. R10 lieferte im ersten Finale 752.353 und 18.318. Auf Hoch mit R12 stiegen die erfassten Championkontakte bei längerer Kampfdauer von 52.487 auf 159.706 Schaden, obwohl die Einzelbasis sank. Das zeigt, warum eine reine DPS-Hochrechnung bei kurzen Kämpfen irreführt.

| Begegnung | Profil | Boss-HP je Form heute → Probe | Zeit in s | Resthülle |
|---|---|---:|---:|---:|
| 1/15 | R3 | 14.118 | 110,67 | 97,43 % |
| 8/15 | R8 | 22.027 | 21,47 | 99,78 % |
| 11/15 | R9 | 67.719 | 15,13 | 98,90 % |
| 15/15 NG+0 | R10 | 383.126 | 33,80 | 98,42 → 96,37 % |
| 15/15 NG+1 | R10 | 56.055 → 386.957 | 13,40 → 33,83 | 99,92 → 96,35 % |
| 15/15 NG+0 | R12 | 383.126 | 12,17 → 14,57 | 100,00 → 99,94 % |
| 15/15 NG+1 | R12 | 56.055 → 386.957 | 10,93 → 14,57 | 100,00 → 99,94 % |
| Nullpunkt Hoch, Präzision | R10 | 825.000 | 62,43 | 83,39 → 42,37 % |
| Nullpunkt Hoch, Präzision | R12 | 825.000 | 17,30 → 21,23 | 99,99 → 98,58 % |

Alle Zeilen sind Siege, die Zeit enthält den Phasenwechsel. Die Probe kombiniert A und B sowie auf Hoch die unter Punkt 4 beschriebene Angriffsänderung. R3 kämpft länger als R8, verliert aber kaum Hülle. Mehr HP würden hier vor allem die Dauer erhöhen. Der bereits starke R9-Schnappschuss ist vom ersten realen R9-Sieg zu unterscheiden. Die [V3-Läufe](ECON_V3_FINAL.md) mit dem ersten erfolgreichen Schiff ergaben bei 11/15 7/9 ohne und 9/9 mit reaktivem Schild. Bei 15/15 waren es 1/9 ohne, 3/9 bei sofortigem Einsatz und 9/9 bei reaktivem Einsatz. Das erste Fehlprofil verlor selbst mit Reaktion alle neun Versuche. Deshalb bleibt NG+0 unverändert.

## 4 · Bossdruck und Abwehr

**Vorschlag A, inzwischen umgesetzt.** Die [Finalausnahme](../pve_system.py) gilt nur für NG+0. Das [Referenzsystem](../boss_progression.py) liefert danach wesentlich kleinere Werte. Für den Astralkentaur in 15/15 ab NG+1 den jeweiligen Tabellenwert mit der fortgeschriebenen NG+0-Untergrenze vergleichen. Pro Form HP = max(Tabelle, 383.126 × (1 + 0,01a + 0,002b)), Basisschaden = max(Tabelle, 1.919 × (1 + 0,004a + 0,0005b)), mit a = min(NG,20) und b = max(0,NG−20). Sturmangriff ×1,85 in beiden Formen beibehalten. Andere Begegnungen bleiben unverändert.

| NG+ | HP je Form heute → A | Basisschaden heute → A |
|---|---:|---:|
| 0 | 383.126 | 1.919 |
| 1 | 56.055 → 386.957 | 443 → 1.927 |
| 10 | 62.234 → 421.439 | 542 → 1.996 |
| 20 | 83.332 → 459.751 | 726 → 2.073 |
| 50 | 137.445 → 482.739 | 881 → 2.101 |

Im separaten A-Lauf mit unveränderten Schiffsformeln stieg die NG+1-Zeit bei R10 von 13,40 auf 33,83 s und bei R12 von 10,93 auf 12,17 s. Beide gewannen mit 98,41 % beziehungsweise 99,997 % Resthülle. Die reine Korrektur der Umkehr stellt die Reihenfolge wieder her. Sie löst den geringen Hüllendruck beim Maximalausbau kaum.

Die Basisschäden der Proben 1/15, 8/15 und 11/15 liegen bei 62,49, 180,10 und 281,99. Im Kampagnenfinale steigt die Wiederholungsbasis von 7.931 auf 10.310 bei NG+1, obwohl der Boss heute deutlich schwächer ist. A ändert die Vergütung pro Sieg nicht.

Die [Angriffsklassen](../enemy_damage_balance.py) unterscheiden Kontakt und Strahl ×1,125, Bodenfläche ×1,25 und reguläre Projektile ×1. Die zweite Form erhält grundsätzlich ×1,15 ×1,20 = ×1,38 mit individuellen Ausnahmen. Salven und Strahlen sind über die tatsächlich getroffenen Kontakte zu summieren. Der normale Schild reduziert um min(45 %, 3 % × (Schild−1)). Der aktive Impuls lässt für 1,15 s noch 25 % des verbleibenden Schadens durch, normalerweise alle 5 s. Bei R10 sind nach passivem Schild 67 % übrig. Ein Sturmangriff im ersten Finale ergibt rechnerisch rund 2.676 beziehungsweise 3.693 vor weiteren Schutzsystemen. Mit Impuls bleiben rund 669 beziehungsweise 923.

**Vorschlag B auf Hoch.** Die [Bruchgalaxie](END_01_08_IMPLEMENTIERUNG.md) bietet bereits 1,5 s Warnung für den Phasenstoß, einen geschützten Übergang und reservierte Präzisionsfenster. Mittel bleibt unverändert. Nur am Nullpunkt auf Hoch den Sturmangriff und den angekündigten Phasenstoß ×3 prüfen. Keine zusätzliche HP. Die dortige Basis beträgt 8.200, die Form hat 825.000 HP. Optionale NG-Grade erhöhen HP um 1 % und Schaden um 0,4 % pro Grad. Der R10-Sturmangriff nach passiver Reduktion steigt in Form 1 von 11.434 auf 34.303 und in Form 2 von 15.779 auf 47.338. Das sind 11,9 % und 16,5 % der neuen R10-Hülle. Der aktive Schild reduziert auf rund 8.576 und 11.835. Das sind Einzelkontaktrechnungen, keine gemessenen Nettoverluste.

Bei R10 mit Präzision gewannen mit Impuls alle drei Seeds 1901–1903 in 61,37–62,43 s mit 42,36–42,37 % Resthülle. Ohne Impuls drei Niederlagen in 52,73–53,47 s. Heute gewann Seed 1901 auch ohne Impuls in 58,67 s mit 75,40 %. Der Faktor 3 wurde gemeinsam mit der Hüllenkorrektur getestet. Er ist kein isolierter Nachweis für die Wirkung jeder Teiländerung.

**Offener Punkt R12.** Selbst der verstärkte Angriff kostet vor weiterem Schutz nur rund 2,1 % der neuen Maximalhülle in Form 2. Ein weiterer globaler Faktor würde R10 unverhältnismäßig bestrafen. Als nächste Probe für freiwillige Präzision zwei getrennte, sichtbare Ziele pro Form vorsehen. Erst das Relaisfenster nutzen, dann den Sturmangriff abwehren. Eine verfehlte Aufgabe kostet das Siegel, der normale Sieg bleibt möglich. Zwei Fenster mit mindestens 5 s Abstand erlauben gezielten Schildgebrauch ohne Pflichtgerät. Diese zusätzliche Aufgabe ist eine Empfehlung ohne Messwert. Kein automatischer Konter gegen das ausgerüstete Schiff.

## 5 · Spezialisierungen und Spielmodi

**Neue Maximalproben auf Hoch mit B**, jeweils 24 SP und identischer Ausrüstung. Schaden ist der kumulierte Hüllenverlust vor Heilung. Ohne Impuls gewannen alle sechs, aber keiner erfüllte das Präzisionsziel. Mit Impuls erfüllten es alle. Die unterschiedliche Kampfdauer verändert die Zahl der Kontakte.

| Nexus | Zeit mit Impuls | Verlust ohne → mit Impuls | Rest mit Impuls |
|---|---:|---:|---:|
| Arsenal | 21,23 s | 15.751 → 25.995 | 98,58 % |
| Drohnenkommando | 27,77 s | 59.205 → 18.226 | 99,03 % |
| Bastion | 27,80 s | 51.551 → 10.156 | 99,53 % |
| Überleben | 27,80 s | 59.205 → 11.663 | 100 % |
| Kommandant | 27,50 s | 59.205 → 11.663 | 99,39 % |
| Logistik | 27,80 s | 59.205 → 11.663 | 99,39 % |

Arsenal verkürzt das Gefecht, bei erfüllter Präzision dauert es länger als ohne Impuls (18,87 s). Der höhere kumulierte Verlust zeigt keine negative Schildwirkung. Bastion begrenzt die Treffer, Überleben heilt sie aus. Kommandant und Logistik sind hier kaum anhand der Siegzeit unterscheidbar. Die Probe bewertet weder aktive Befehlsfolgen noch den Ertrag. Aus einem Einzelboss folgt keine Rangliste für alle Modi.

| Bereich | Bisherige Messung und Folgerung |
|---|---|
| Kampagne und NG+ | Frühwerte erhalten. Bei 11/15 und 15/15 sind ausreichend ausgebautes Schiff und reaktive Abwehr entscheidend. Nur die NG+-Umkehr korrigieren. |
| Bruchgalaxie | Mittel mit R9/K8 und 24 SP Arsenal in fünf kombinierten Proben gewonnen (13,63–46,03 s). Hoch braucht aktive Ziele. F12 durchdringt mit jedem vierten Haupttreffer den Relaisschutz. F13 neutralisiert einen frontalen Störimpuls im Feld. F14 macht 80 % am Körper und 120 % an Modulen. Diese Entscheidungen erhalten. |
| Endless | Ausdauer, Versorgung und Gegnergruppen entscheiden über die Reichweite. Logistik bei S15 W91–100 48.032 statt 41.675 Credits/h, praktisch gleiche Cores. Nach B je einen zusammenhängenden Lauf mit offensiver und defensiver Flotte ab gleichem Start vergleichen. Einzelwellen reichen dafür nicht. |
| Boss Rush | Bei R12/K12 in der Meisterserie 5–7 war Arsenal mit 96,47 s am schnellsten, aber nur 1/3 Siegel. Bastion hatte 19,15 % Verlust vor Heilung, Überleben und Logistik je 3/3 Siegel. Drohnenkommando erzielte 114.542 Drohnenschaden gegenüber 48.172 bei Arsenal. Zielpriorisierung und Versorgung erhalten. |
| Expeditionen | Risiko und Routenentscheidung als Anreiz erhalten. S15/R12 auf sicherer Route brachte 3.403–3.743 Credits/min gegenüber 3.809–3.957 in den drei regulären Referenzmissionen. Risiko 2 brachte 8.653 in 115,77 s, entsprechend rund 4.485/min bei Erfolg. Der erste ausgezahlte Risikolauf je Sektor gibt einmal einen Core, maximal 15 über alle NG-Grade. [Routenvergleich](INT_14_NAVIGATION_KONZEPT.md) |
| Fortress Defense | Zitadelle auf Belagerung mit allen sechs Bäumen bei 100 % Resthülle. Schutz des Ziels und rechtzeitiges Abfangen priorisieren. Die Hülle allein unterscheidet die Builds hier nicht. |
| Anomalien | Instabilität auf Instabil ebenfalls mit 100 % Resthülle. Mechanikfehler, Zielwechsel und Anpassungen auswerten. Keine pauschale Erhöhung der Gegner-HP. |

Quellen für die Modusvergleiche sind [MOD-08](MOD_08_BUILDVERGLEICH.md), [Endless](MOD_01_WIRTSCHAFT.md), [Boss Rush](MOD_02_BOSS_RUSH_KONZEPT.md), [Modusabschluss](MOD_ABSCHLUSS.md) und [Endgame](END_01_08_KONZEPT.md). Die älteren Vergleiche sind keine erneute Messung mit B.

**Ausrüstung.** Die [Reaktorprobe](INT_12_13_IMPLEMENTIERUNG.md) mit Mischflotte ohne Nexus ergab 54,10 s und 75,28 % Hülle in der Basis, offensiv 48,78 s und 71,25 %, defensiv 54,10 s und 78,39 %. Dynamisch 47,95 s und 72,81 %. Der Wechsel hat Nutzen. F08 und F11 konkurrieren um die einmalige Reserve. Der dynamische Versuch enthält F11, daher ist sein Zeitvorteil kein isolierter Nachweis für Energieverteilung. Für die [Thermallanze](INT_08_09_IMPLEMENTIERUNG.md) stehen bei 36 SP im Finale 50,97 s gegenüber 33,40 s Standard. Zum Ausgleich allein über direkten Schaden wäre rechnerisch Faktor 1,53 nötig, bei unveränderter Trefferzeit. Stattdessen gezielt eine Probe mit ×1,25 auf ununterbrochene Strahlkontakte nach 1 s auf demselben Ziel durchführen, bei Zielwechsel zurücksetzen. Das Strahlrelais zuerst auf echte Kontakte prüfen. Beide Punkte bleiben getrennte Entscheidungen.

## 6 · Ressourcen und Zeitziele

**V3 bleibt unverändert.** [Kampagnenmessungen](ECON_V3_FINAL.md), neun 30-Hz-Läufe, drei Strategien und drei Seeds, je 60 aktive Minuten pro Tag. Der Endpunkt ist Kampagnenabschluss plus R10. Unterschiedliche Laufzeiten erklären unterschiedliche Summen.

| Strategie | R8 | R10 | Erster Abschluss | Credits gesamt | Cores erhalten / verbraucht / frei |
|---|---|---|---|---:|---:|
| Offensiv | Tag 5 | 11 | 7 | 1.806.556 | 513 / 80 / 433 |
| Defensiv | Tag 5 | 12–13 | 8 | 2.052.204 | 541 / 70 / 471 |
| Ausgewogen | Tag 6 | 12–13 | 10–11 | 2.339.589 | 566 / 70 / 496 |

Die Ziele bleiben R8 nach etwa sieben und R10 nach etwa vierzehn Tagen. Die bisherigen Werte liegen teils knapp vor den Korridoren 6–8 und 12–16. Der direkte Ausbau bis R10 bleibt preislich gleich. B betrifft trotzdem P16–18. Deshalb sind die bisherigen Zeiten ein Ausgangswert und kein Nachweis für B. Die nächste Kontrolle soll einen defensiven R10-Lauf mit dem ersten R9-Siegprofil abgleichen.

- Aktive Kill-Credits verwenden ×0,45 und wirksame Boni. Nach ×0,85 wird abgerundet und flacher Schrott addiert. Bei Wiederholung folgt ×0,80 mit erneuter Abrundung. Grundwürfe für normale Cores 3,6 %, 1,2 % bei Wiederholung und 3 % für wiederholte Elite-Stufen 5/10. Separater Radarwurf ×0,12. Garantierte Boss-Cores bleiben erhalten. Passiv gilt ×0,20 ×0,85, zwei Stunden Anlaufzeit, höchstens acht vergütete Stunden und fünf Cores pro gemeinsamem 24-h-Fenster. Live-Idle und Offline teilen das Budget.
- R8 kostet 105.000/6, R10 175.000/12, R11 350.000/3 und R12 900.000/4 in Credits/Cores. Alle Rümpfe zusammen 1.757.800/42. Alle Module kosten rund 16,50 Mio. Credits vor Rabatten. P18 → 27 bindet rund 4,94 Mio., K11 → 15 rund 844.000. Eine starke Abflachung verändert den Gegenwert dieser Käufe. Preise erst nach einer Prüfung der Kaufentscheidungen anfassen.
- Hangar 480.000/92, Kommando 400.000/80, Reaktor und Verteidigung 593.000/121, Navigation 365.000/74. Forschung F01–11 und Geräte zusammen 309.800/157, F12–14 zusätzlich 48.000/18. Die vier Raumgruppen und Geräte zusammen beanspruchen 2.195.800 Credits und 542 Cores. Mit Quartieren kommen 250.000/52 hinzu. Das ergibt 2.445.800/594 ohne weitere Raumvoraussetzungen. Das übersteigt den freien Core-Saldo am R10-Endpunkt. Ein Ausbau des gesamten Interiors und gleichzeitiger Champion-Vollausbau sind konkurrierende Ziele.
- [Quests](QST_ABSCHLUSS.md) liefern täglich 840–1.000 Credits, 1 Core und 3–5 Juwelen, wöchentlich 7.450–8.350, 2–3 und 62–74. Über sieben Tage ergeben sich 13.330–15.350 Credits, 9–10 Cores und 83–109 Juwelen bei vollständiger Abholung. Einmalige Sektorziele, Masteries und Meilensteine getrennt zählen. Die historischen V3-Läufe entstanden vor dem vollständigen Questpaket.
- Wiederholbare Budgets pro Profil in Credits/Cores je rollierendem Fenster. Endless 100.000/12 bei W10, 100.000/16 bei W100 und maximal 150.000/24. Boss Rush 60.000/12, Fortress 24.000/4, Anomalien 30.000/5, Bruchgalaxie 30.000/5. Zusammen theoretisch 244.000/42 am Anfang bzw. 294.000/50 am oberen Endless-Limit. Das sind Grenzen, keine garantierten Tageserträge. Expeditionen separat betrachten. Die einmalige Bruchgalaxie-Ausbeute über 60 Siege und alle Präzisionsziele beträgt 200.000/25 plus 65 Juwelen und zehn Shards.
- Der S15-Referenzwert der Kampagne liegt bei 127.161 Credits und 30,02 Cores pro Stunde. Endless W1–100 brachte 71.132/16 in 6.999,61 s, entsprechend rund 36.584/8,23 pro Stunde. Boss Rush III Meister mit R12/K15 erreichte in der damaligen Probe 84.637–108.335 Credits und 25,91 Cores pro Stunde vor Budgetgrenzen. Ein vollständiger Lauf bis zur Grenze hat einen anderen Ertrag als eine Hochrechnung aus wenigen Kämpfen. Keine pauschale Kürzung der fünf Modi.

### Champions und freie Cores

Für freiwillige Beschwörungen zuerst tatsächliche Ausgaben abziehen. Bei 50 % des R10-Rests stehen rechnerisch 216, 235 und 248 Cores zur Verfügung. Das reicht jeweils für sechs Zehnerpakete und damit noch nicht für die feste Garantie bei Ziehung 70. Bei zusätzlicher Reservierung von 175 Cores für Forschung und Geräte bleiben bei gleicher Quote drei, vier und vier Pakete. Diese Rechnung ist ein Budgetbeispiel, keine neue Zeitprognose.

Einzelziehung 4, Zehnerpaket 36 Cores. Fusion und fünf Sterne kosten je 30 individuelle Shards. Die gemeinsame Missions-EXP und Item-EXP laufen parallel zu den Sternen. Level 80 benötigt 54.868 EXP, ein Item liefert 240. Der Vollausbau tritt ein, sobald beide Anforderungen erfüllt sind. Die [Champion-Modellrechnung](CHAMPION_V2_FINALE_ENTSCHEIDUNG.md) mit 50 % Referenzinvestition und gemeinsamem Budget liefert folgende Tageswerte. Die Modellwerte sind keine nachträglich gemessenen PvE-Läufe mit allen aktuellen Modi.

| Champion | P10 / Median / P90 | Zielmedian |
|---|---:|---:|
| Ingenieur | 29 / 31 / 40 | 30–35 |
| Lyra | 30 / 34 / 57 | 35–45 |
| Nova | 30 / 35 / 55 | 35–45 |
| Kuroi | 33 / 48 / 70 | 45–60 |
| Lunara | 33 / 48 / 70 | 45–60 |
| Solaris | 32 / 48 / 71 | 45–60 |
| Fünferteam | 64 / 79 / 98 | Beobachtungswert |

Lyra liegt einen Tag unter dem Ziel. Die Unsicherheit durch neue Ausgaben und Prämien ist größer als diese Abweichung. Keine Änderung der Dropverteilung. Bei der nächsten Kontrolle reale freie Cores nach Kaufzeitpunkt und einmalige Shard-Prämien getrennt erfassen.

## 7 · Freigabekriterien

1. **A** separat prüfen und freigeben, wenn S15/15 ab NG+1 in beiden Formen mindestens die NG+0-Werte erreicht, der Sturmangriff korrekt bleibt und NG+0 unverändert ist.
2. **B** als gemeinsame Vergleichsvariante behalten. Vor Übernahme je ein reguläres R9-Siegprofil, defensives R10-Profil und ein R12-Profil mit vollem Nexus prüfen. Die erste Kampagne muss auf R8–10 erreichbar bleiben. Bei R10 soll der Schild auf Hoch den Ausschlag geben. R12 braucht anspruchsvolle Präzisionsziele und eine Entscheidung über die großen Einbußen bereits gekaufter Stufen.
3. **Modi und Wirtschaft** mit wenigen gepaarten Serien prüfen. Je ein langer Endless-Lauf und eine Meisterserie vor und nach B, ein Durchgang je Gruppenmodus und ein Expeditionsvergleich. Zeit, Hülle vor Heilung, Ziele, Verbrauch und tatsächlich ausgezahlte Ressourcen pro aktiver Stunde protokollieren. Bei Verschiebung der R8/R10-Ziele zuerst Kaufpfad und Niederlagen untersuchen. Keine neue Währung, kein Spieler-DPS als Gegnerparameter und keine Rücksetzung.
