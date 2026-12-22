# BAL-06 bis BAL-08 · Wirtschaft und Fortschrittsdauer

**Ergebnis.** Rumpf 3 ist aktuell schon am ersten Tag erreichbar. Der Preisvorschlag verteilt die Kosten stärker auf spätere Rümpfe; die Zeitvorgabe für Rumpf 3 wird weiterhin verfehlt. Die Werte sind ausschließlich im Messwerkzeug wirksam. Die Produktionswirtschaft bleibt unverändert.

## Vorgehen und Grenzen

Neues Profil mit 0 Credits, Modulen auf Stufe 1, legalen Kauf- und Skillvoraussetzungen. Der PvE-Updatepfad läuft mit 30 Hz, direktem Zielen, automatischem Schildimpuls und verfügbarem Arsenal-Übermodus am Boss. Das Modell kauft zuerst erreichbare Rumpfvoraussetzungen und Rümpfe, ergänzt bezahlbare Module und nutzt Arsenal sowie Logistik. Belohnungen werden sofort abgeholt. Nach Niederlagen wird eine bereits geschaffte normale Mission wiederholt. Nach dem Finale werden die Missionen der Reihe nach in NG+ erneut gespielt.

Für Auswahl und Menüs werden 12 aktive Sekunden je Kampf angesetzt. Die restliche Tageszeit ist offline; Live-Idle wird nicht zusätzlich gutgeschrieben. Die simulierten Questtage wechseln um 00:00 UTC, beginnend am Montag 5. Januar 2026. Reale Zeitzonen und Spielerentscheidungen können abweichen. Ein Kampf darf über einen Spieltag hinaus fortgesetzt werden. Keine manuelle Zielauswahl, keine gezogenen Champions, keine Raumkäufe, keine Verbrauchsobjekte und keine zusätzlichen Schiffschallenges. Deshalb sind die Ergebnisse Szenarien und keine garantierten Spielzeiten.

Seed 1901 und dieselbe Seed-Regel pro Mission und Versuch. Preise und Wiederholungsfaktor werden nur im Messprozess überlagert. Ein Wallet-Abgleich prüft Credits und Cores nach jedem Lauf. Start und Freischaltungen verwenden keine produktiven Spielstände.

Reproduktion im Projektstamm

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -B tools/audit_bal_06_08.py --days 60 --minutes 30 60 120 --modes current late balanced --out artifacts/BAL0608_comparison.json
python -B tools/build_bal_06_08_tables.py
python -B tools/report_bal_06_08.py
```

## Dauer bis zum jeweiligen Rumpf

Je Feld **Kalendertag / aktive Minuten** ab neuem Profil. Tag 1 beginnt bei 0 Minuten. Ein Strich bedeutet, dass der Rumpf bis zur Grenze von 60 Tagen nicht erreicht wurde.

| Rumpf | 30 min/Tag aktuell | 30 min/Tag Vorschlag | 60 min/Tag aktuell | 60 min/Tag Vorschlag | 120 min/Tag aktuell | 120 min/Tag Vorschlag |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |
| 2 | 1 / 3,2 | 1 / 3,2 | 1 / 3,2 | 1 / 3,2 | 1 / 3,2 | 1 / 3,2 |
| 3 | 1 / 3,8 | 1 / 3,8 | 1 / 3,8 | 1 / 3,8 | 1 / 3,8 | 1 / 3,8 |
| 4 | 1 / 8,0 | 1 / 8,0 | 1 / 8,0 | 1 / 8,0 | 1 / 8,0 | 1 / 8,0 |
| 5 | 1 / 19,0 | 1 / 19,0 | 1 / 19,0 | 1 / 19,0 | 1 / 19,0 | 1 / 19,0 |
| 6 | 2 / 38,9 | 2 / 38,9 | 1 / 47,5 | 1 / 47,5 | 1 / 47,5 | 1 / 47,5 |
| 7 | 2 / 50,5 | 2 / 50,5 | 1 / 55,9 | 1 / 55,9 | 1 / 55,9 | 1 / 55,9 |
| 8 | 4 / 90,0 | 4 / 90,0 | 2 / 98,0 | 2 / 98,0 | 1 / 101,7 | 1 / 101,7 |
| 9 | 4 / 116,9 | 4 / 116,9 | 3 / 120,0 | 3 / 120,0 | 2 / 120,0 | 2 / 120,0 |
| 10 | 7 / 180,0 | 7 / 180,0 | 4 / 180,0 | 4 / 180,0 | 2 / 205,7 | 2 / 205,7 |
| 11 | 9 / 248,2 | 11 / 310,8 | 5 / 279,9 | 7 / 365,9 | 3 / 307,8 | 4 / 399,8 |
| 12 | 13 / 389,7 | 20 / 583,6 | 8 / 425,5 | 11 / 656,9 | 5 / 480,0 | 6 / 699,2 |

## Erster Kampagnenabschluss

| Variante | min/Tag | Tag / aktive min | Rumpf | Credits gesamt | Offline-Anteil | Niederlagen / Wiederholungen |
|---|---:|---:|---:|---:|---:|---:|
| Aktuell | 30 | 6 / 156,9 | 9 | 488.270 | 24,9 % | 11 / 11 |
| Vorschlag | 30 | 6 / 156,9 | 9 | 488.270 | 24,9 % | 11 / 11 |
| Aktuell | 60 | 4 / 182,2 | 10 | 535.255 | 20,5 % | 26 / 26 |
| Vorschlag | 60 | 4 / 182,2 | 10 | 535.255 | 20,5 % | 26 / 26 |
| Aktuell | 120 | 2 / 206,8 | 10 | 520.666 | 8,3 % | 40 / 40 |
| Vorschlag | 120 | 2 / 206,8 | 10 | 520.666 | 8,3 % | 40 / 40 |

Die Niederlagen und Wiederholungen beziehen sich auf die Modellsteuerung. Der Vorschlag ermöglicht den ersten Abschluss mit Rumpf 8–10. Die gemessenen Wiederholungen zeigen den verbleibenden Grind. Für Rumpf 3 entsprechen drei bis vier Tage bei 60 min/Tag rund 120–240 aktiven Minuten. Dieses Ziel ist im Vorschlag noch nicht erreicht.

## Modulfortschritt bei 60 min/Tag

Tag / aktive Minuten bis zum ersten Kauf. Ein Strich bedeutet, dass die Stufe vor dem Ende des gewählten Kaufplans nicht erreicht wurde.

| Modul / Zielstufe | Aktuell | Vorschlag |
|---|---:|---:|
| Kanone 3 | 1 / 3,2 | 1 / 3,2 |
| Kanone 5 | 1 / 14,9 | 1 / 14,9 |
| Kanone 8 | 2 / 76,6 | 2 / 76,6 |
| Kanone 10 | 3 / 139,7 | 3 / 139,7 |
| Kanone 12 | 7 / 360,0 | 8 / 420,0 |
| Kanone 15 | — | — |
| Panzerung 3 | 1 / 3,2 | 1 / 3,2 |
| Panzerung 8 | 2 / 90,1 | 2 / 90,1 |
| Panzerung 15 | — | — |
| Panzerung 20 | — | — |
| Panzerung 27 | — | — |
| Hangar 2 | 1 / 3,8 | 1 / 3,8 |
| Hangar 4 | 2 / 90,6 | 2 / 90,6 |
| Hangar 7 | — | 5 / 270,9 |
| Radar 3 | 1 / 50,7 | 1 / 50,7 |
| Radar 8 | — | 5 / 273,5 |

## Einnahmen und Ausgaben nach Abschnitt

60 min täglich, alle simulierten Tage bis zum jeweiligen Stopp. NG+ umfasst die zusätzliche Spielzeit nach dem ersten Finale. Beträge in Credits. Die vollständigen Quellen einschließlich Cores, Quantum und XP stehen in den JSON-Rohdaten.

| Variante / Abschnitt | Erstkämpfe | Wiederholungen | Idle offline | Quests | Meilensteine | Rümpfe | Module |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aktuell / S1-3 | 8.238 | 0 | 0 | 4.360 | 5.600 | 1.973 | 14.366 |
| Aktuell / S4-6 | 15.970 | 0 | 0 | 4.700 | 18.500 | 12.914 | 23.291 |
| Aktuell / S7-10 | 66.735 | 0 | 11.540 | 900 | 0 | 0 | 76.006 |
| Aktuell / S11-15 | 143.462 | 112.125 | 98.325 | 800 | 44.000 | 91.258 | 296.354 |
| Aktuell / NG+ | 0 | 774.917 | 175.181 | 6.680 | 18.000 | 196.507 | 797.145 |
| Vorschlag / S1-3 | 8.238 | 0 | 0 | 4.360 | 5.600 | 1.973 | 14.366 |
| Vorschlag / S4-6 | 15.970 | 0 | 0 | 4.700 | 18.500 | 12.914 | 23.291 |
| Vorschlag / S7-10 | 66.735 | 0 | 11.540 | 900 | 0 | 0 | 76.006 |
| Vorschlag / S11-15 | 143.462 | 112.125 | 98.325 | 800 | 44.000 | 91.258 | 296.354 |
| Vorschlag / NG+ | 0 | 1.906.625 | 370.591 | 14.480 | 18.000 | 1.250.000 | 1.076.068 |

## Offline-Anteil und Ressourcen

Gesamtertrag bis zum jeweiligen Messende. Die Beobachtungsdauer unterscheidet sich, daher ist der Anteil keine feste Spielkonstante. Credits und Cores werden getrennt bilanziert.

| Variante | min/Tag | Credits gesamt | Offline-Credits | Anteil | Cores gesamt | Idle-Cores |
|---|---:|---:|---:|---:|---:|---:|
| Aktuell | 30 | 1.509.880 | 424.146 | 28,1 % | 1.232 | 60 |
| Vorschlag | 30 | 2.844.476 | 863.149 | 30,3 % | 1.993 | 95 |
| Aktuell | 60 | 1.510.033 | 285.046 | 18,9 % | 1.248 | 35 |
| Vorschlag | 60 | 2.844.951 | 480.456 | 16,9 % | 2.066 | 50 |
| Aktuell | 120 | 1.518.807 | 188.527 | 12,4 % | 1.290 | 20 |
| Vorschlag | 120 | 2.843.687 | 260.891 | 9,2 % | 2.090 | 25 |

## Preise und Freischaltungen

Credits sind Listenpreise ohne L7-Rabatt. Voraussetzungen und Core-Kosten bleiben unverändert. Alle 135 Kaufpreise mit Level-, Missions-, Sektor- und Modulvoraussetzungen stehen in [BAL0608_prices.csv](../artifacts/BAL0608_prices.csv).

| Zielrumpf | Aktuell | Vorschlag | Cores | Spielerlevel | Missionen | Sektoren |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 175 | 175 | 0 | 2 | 3 | 0 |
| 3 | 262 | 262 | 0 | 4 | 6 | 0 |
| 4 | 394 | 394 | 0 | 6 | 9 | 0 |
| 5 | 1.142 | 1.142 | 0 | 9 | 17 | 1 |
| 6 | 3.311 | 3.311 | 1 | 12 | 45 | 3 |
| 7 | 9.603 | 9.603 | 1 | 15 | 60 | 4 |
| 8 | 16.325 | 16.325 | 1 | 18 | 75 | 5 |
| 9 | 27.753 | 27.753 | 2 | 21 | 90 | 6 |
| 10 | 47.180 | 47.180 | 2 | 24 | 110 | 7 |
| 11 | 80.207 | 350.000 | 3 | 27 | 130 | 8 |
| 12 | 116.300 | 900.000 | 4 | 30 | 150 | 10 |

| Ausbau ab Stufe 1 | Aktuell gesamt | Vorschlag gesamt |
|---|---:|---:|
| Rümpfe 2–12 | 302.652 | 1.356.145 |
| Kanone | 1.045.159 | 1.045.159 |
| Schild | 1.741.935 | 1.741.935 |
| Panzerung bis 27 | 7.844.307 | 7.844.307 |
| Reaktor | 1.254.193 | 1.254.193 |
| Antrieb | 1.254.193 | 1.254.193 |
| Hangar | 1.393.548 | 1.393.548 |
| Radar | 836.129 | 836.129 |
| Reparatur | 1.114.839 | 1.114.839 |
Die Hauptempfehlung lässt Modulpreise und Rümpfe 2–10 unverändert. Rumpf 11 und 12 erhalten eigene Listenpreise. Aktive Erst- und Wiederholungsbeute, XP, Core-Würfe, Quest- und Meilensteinbelohnungen bleiben gleich. Idle bleibt bei Faktor 0,20 und gemeinsamem Budget. Eine stärkere Früh-/Mittelpreisvariante wurde separat geprüft und verworfen.

## Quellen und Regeln

- Aktive Missionen buchen Credits erst beim Sieg. Je Kill berechnet [pve_system.py](../pve_system.py) den Basiswert mit Sektor- und NG+-Faktor und BAL_CREDITS = 0,45. Radar erhöht den Basiswert um 4 % pro Stufe über 1. Bei Logistik gilt zusätzlich L1: 2,5 % pro Rang; L6 verstärkt den Radaranteil um 3 % pro Rang. L10 addiert 2 % plus 1 % je zusätzlichem Baum-SP über 30, höchstens 8 % auf den Radar-Referenzwert. Ganzzahlrundung erfolgt je Kill. L4 gewährt zusätzliche Core-Würfe mit 1–2 % und höchstens drei Boni je 24 Stunden.
- Erstbeute hat 30 % Core-Chance plus unabhängigen Radarwurf von 2 % je Stufe über 1. Bei Wiederholungen gelten 10 % normal, 25 % Elite und ein garantierter Core auf Stufe 15, jeweils plus Radarwurf. Spielerlevelaufstiege geben je einen Core. Missionen geben XP, auf Elite ×1,5, beim Boss ×3 und bei Wiederholung ×0,4.
- [quest_system.py](../quest_system.py) wählt 4 von 7 Tagesaufgaben und 5 von 6 Wochenaufgaben. Einzelbelohnungen und Abschlussboni sind einmal pro Zeitraum beanspruchbar. [milestone_system.py](../milestone_system.py) vergibt einmalige Credits, Cores, XP und Quantum, unter anderem für Level, Abschlüsse, Kills, Upgrades und Beschwörungen. Schiffschallenges verwenden reguläre Missionen und eigene Abschlussnachweise.
- [Logistik](../skilltree_v2/logistics.py) L3 erhöht Idle-Credits um 2 % je Rang, L10 ergänzt bei voller Logistik bis zu 6 Prozentpunkte. L7 rabattiert Modulpreise um 4–7 %, Rümpfe bleiben unberührt. Die alte Skillwirtschaft kann andere Rabatte besitzen. Neue Profile verwenden v2.

## Idle-Berechnung

[idle_economy.py](../idle_economy.py) führt Live und Offline über denselben Zeitstand. Zwei Stunden Anlaufzeit, höchstens acht bezahlte Stunden und fünf Cores pro 24-Stunden-Fenster. Aktiver Kampagnenstart setzt die Anlaufzeit zurück. Die bezahlte Zeit wird mit 0,55 für die erste Stunde, 0,30 für Stunden 2–3 und 0,15 für Stunden 4–8 gewichtet. Rohcredits = Nominalwert × 0,22 × Leistung × (1 + Idle-Bonus) × 0,45 × 0,55 × gewichtete Sekunden × 0,20 × Logistikfaktor. Die Obergrenze ist floor(Nominalwert der Deckelberechnung × 18 × 45 × begrenzte Leistung × 0,45 × (1 + Credit-Bonus) × 0,20). Cores = floor(bezahlte Sekunden × 0,22 × Leistung / 200), gedeckelt und mit Restbruchteil fortgeführt. Leistung folgt Spieler- und Championboni und ist auf 3 begrenzt.

Der Nominalwert nutzt den zulässigen normalen Gegnerpool, Sektor, Stufe und NG+. Die Deckelbasis verwendet die allgemeine Stufenberechnung. Folgende Beispiele nutzen keinen Logistikbonus und frisches Idle-Budget. Die Werte enthalten die Anlaufzeit.

| Sektor / Stufe | 1 h | 4 h | 8 h | 12 h | 24 h |
|---|---:|---:|---:|---:|---:|
| 1/1 | 0 / 0 | 899 / 5 | 1.693 / 5 | 1.895 / 5 | 1.895 / 5 |
| 5/10 | 0 / 0 | 2.743 / 5 | 5.164 / 5 | 6.132 / 5 | 6.132 / 5 |
| 10/10 | 0 / 0 | 16.176 / 5 | 28.910 / 5 | 28.910 / 5 | 28.910 / 5 |
| 15/15 | 0 / 0 | 44.248 / 5 | 57.543 / 5 | 57.543 / 5 | 57.543 / 5 |

Zellen zeigen Credits / Cores. Ein stündlich geteilter Live-Lauf ergab in diesen Beispielen dieselben Auszahlungen wie die entsprechende Offline-Spanne. Das genaue Profil und der L3-Vergleich stehen in [BAL0608_tables.json](../artifacts/BAL0608_tables.json).

## Weitere Ausgaben

- Innenausbau mit je drei Rängen. Kommandozentrale 500/2, 2.100/7, 6.200/18; Labor 650/3, 2.400/9, 6.800/22; Fertigungsbucht 400/2, 1.500/6, 4.200/14. Angaben Credits/Cores. Anforderungen: Rumpf 1/3/6 und Kampagne 1/2/4. Eine Reparaturzelle kostet 320 Credits und 1 Core und heilt bis zu 18 % der Hülle.
- Einzelbeschwörung 4 Cores, zehn Beschwörungen 34. Duplikate geben je nach Seltenheit 150/400/1.200/4.000 Credits. Die Grundchancen liegen bei 60/27/10/3 %, mit separater Seltenheitsgarantie nach 20 bzw. 60 Ziehungen. Neue Sammlungseinträge und ausgerüstete Champions können den Kampf beeinflussen. Ohne garantierte Duplikate entsteht kein fester Rückfluss.
- Skill-Reset v2 kostet 24 + 3 × investierte SP Cores bei belegtem Baum, bei 90 SP also 294. Der alte Skill-Reset kostet 120 Quantum. Der v2-Kauf von Rängen verbraucht SP. Diese optionalen Ausgaben sind in den Kampfsimulationen nicht enthalten.

## Befund und Entscheidung

Die schnelle Folge von Käufen entsteht aus niedrigen Anfangspreisen, auf einmal verfügbaren Erstabschluss-, Quest- und Meilensteinbelohnungen sowie den angesammelten Credits bei gesperrten Käufen. Im aktuellen 60-Minuten-Lauf wurden bei Minute 3,76 sieben Käufe für zusammen 3.084 Credits gebucht, darunter Rumpf 3, Kanone 4 und Schild 3 und 4. Die Kanone steigt von 3 auf 4 in rund 0,6 aktiven Minuten. Wiederholungen und NG+ zahlen erneut Credits; Idle bleibt bei kurzen täglichen Sitzungen eine zusätzliche Quelle.

Empfohlen wird zunächst die begrenzte Änderung der Preise für Rumpf 11 und 12. Der untersuchte Entwurf mit höheren frühen Rumpf- und Modulpreisen brachte bei 60 Minuten täglich 286 statt 182 aktive Minuten bis zum ersten Finale und 77 statt 26 Niederlagen. Er verfehlte das Rumpf-3-Ziel weiterhin und ist daher nicht zur Übernahme empfohlen. Die beiden Ziele frühe drei bis vier Tage und Abschluss der kurzen Kampagne mit Rumpf 8–10 müssen gemeinsam mit realer Spielgeschwindigkeit kalibriert werden. Eine feste Tageswartezeit wäre eine zusätzliche Spielregel. Die produktiven Werte bleiben bis zur Freigabe unverändert.

## Prüfung

673 automatisierte Projekttests bestanden. Preis- und Idle-Tabellen wurden aus vorhandenen Funktionen erzeugt. Die Vergleichsläufe prüfen Wallet-Bilanzen; die Live-/Offline-Aufteilung wurde für die Beispielprofile und Zeitspannen abgeglichen. Die simulierten Kampagnen ersetzen keinen manuellen Spieltest. Rohdaten [Vergleich](../artifacts/BAL0608_comparison.json), [Preise](../artifacts/BAL0608_prices.csv), [Tabellen](../artifacts/BAL0608_tables.json), [Testprotokoll](../artifacts/BAL0608_tests.log).
