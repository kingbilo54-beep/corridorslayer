# Spielstandversionen und Upgrade-Ökonomie

> Die Aussagen zu früheren Laufzeitpfaden und Migrationen sind historisch. Den aktuellen Stand dokumentiert die [Versionsbereinigung](SPIELSTAND_VERSIONSBEREINIGUNG.md).

Stand 25.12.2026 · Technische Bestandsaufnahme und Entscheidungsvorlage

## Ergebnis

Neue Profile starten mit Nexus v2. Alte Profile ohne `skilltree_state` verwenden weiterhin den Legacy-Nexus. Beide benutzen dieselben aktuellen Werft- und Begegnungsformeln, solange keine unterschiedlichen Skillboni oder Rabatte eingreifen. Die Trennung der beiden Skill-Laufzeitpfade widerspricht dem Ziel einer einheitlichen Mechanik. Zwei lokal lesbare Slots enthielten bereits v2-Zustand. In einem lag zusätzlich eine alte Skilldatei. Daraus allein folgt keine aktive Legacy-Mechanik. Der konkrete manuelle Spieltest wurde nicht protokolliert und lässt sich keinem dieser Slots sicher zuordnen.

Rumpf 3 → 5 kostet als reiner Rumpfkauf 7.700 Credits. Mit einer günstigen zulässigen Modulwahl sind es im Modell 9.997 Credits. Rund 15.000 Credits sind mit zusätzlichen Käufen plausibel. Das ist keine allgemeine Festpreisregel. Frühe Erstabschluss- und Nebenbelohnungen verkürzen die Zeit bis zur Kaufserie erheblich.

Es wurden keine Spielwerte, Kaufregeln oder Spielstände geändert. Die folgenden Vorschläge sind ausschließlich Entscheidungsvorlagen.

## Versionspfade und Ursachen

| Bereich | Befund im aktuellen Code |
|---|---|
| Neuer Slot | `main.Game._initialize_slot` erzeugt über `live_profile.new_state` ein v2-Profil mit eigener ID. |
| Bestehender Slot | `_activate_slot_locked` entscheidet anhand der **Existenz** von `skilltree_state`. Ein gültiger Zustand aktiviert v2. Fehlt der Schlüssel, bleibt Legacy aktiv. Ein ungültiger v2-Zustand wird abgewiesen. |
| Altdaten | Die alte Skilldatei kann neben v2 bestehen bleiben. Sie wird beim Laden gegebenenfalls geprüft, ihre Boni werden bei aktivem v2 nicht angewandt. Auch eine beschädigte alte Datei kann den Slotstart verhindern. |
| Herkunft | `origin=new/legacy` dokumentiert Herkunft. Die Auswahl der Kampfmechanik erfolgt durch den geladenen v2-Zustand. `schema_version` validiert das Format. |
| Kampf | `main._sync_modules_to_combat` aktiviert entweder die sechs v2-Gruppen A/D/B/U/K/L oder `SkillTree.apply_to_combat`. Legacy `waffen_dmg` und `off_durchschlag` addieren Grundschaden. v2 Arsenal löst Hauptwaffen-, Drohnen- und Championanteile getrennt auf. Mehrfachlauf und situationsabhängige Effekte unterscheiden sich ebenfalls. |
| Preise | Beide Pfade nutzen `economy_pricing.py` und `module_system.py`. Legacy-Kontrakte rabattieren Rumpf und Module um 4 % je Rang. v2 L7 rabattiert nur Module um 4 %, mit L10 und Tiefe bis 7 %. Unterschiedliche Rundung und Skillverteilung können bei identischer Ausrüstung andere Preise erzeugen. |
| Freischaltung | `upgrade_unlocks.quote` prüft Spielerlevel, einmalige Missions- und Sektorabschlüsse, Module, Wahlbedingungen, Rumpfgrenzen und Ressourcen zentral. Die aktuellen Regeln gelten profilübergreifend. `campaign_progress` rekonstruiert bei alten Saves ohne Missionsliste einen Teil aus dem höchsten Fortschritt. |
| Gespeicherte Konfiguration | Ausrüstung, Innenräume, Champions, Forschung, Geräte, Expeditionen, Idle-Budget und Fortschritt kommen aus dem Slot. Sie verändern zulässige Spielwerte. Überhöhte alte Module bleiben bis zur globalen Modulhöchststufe erhalten und funktionieren weiter. Neue Käufe unterliegen der Rumpfgrenze. |
| Technische Migrationen | `module_system.load` übernimmt bei fehlendem Panzerungsfeld den alten Schildwert in die Panzerung und setzt den Schild auf 1. `PlayerProgress.restore` passt XP bei `progression_version < 2` an den neuen Levelbedarf an. Der alte Wert `cosmetic_hull` bezeichnet die tatsächliche Rumpfklasse. |
| Schwierigkeit | Begegnungswerte und NG+-Grad gelten als eigene Eingaben. NG+ beeinflusst Gegner und Beute. Ein höherer NG+-Grad kann einen Vergleich verfälschen. Ein dynamischer Abgleich der Bosswerte mit dem aktuellen Spieler-DPS wurde im geprüften Pfad nicht festgestellt. |

Die beiden lokal vorgefundenen Slots enthielten jeweils einen gültig aufgebauten v2-Zustand. Eine alte Datei neben diesem Zustand erklärt keine aktive Legacy-Ausführung. Die Unterschiede eines konkreten Spieltests lassen sich erst mit identischem Rumpf, Modulen, NG+-Grad, Ausrüstung, wirksamen Skills und identischer Begegnung eindeutig zuordnen.

Codebezüge sind [Slot- und Kampfpfade](../main.py), [Speicherverwaltung](../save_slots.py), [Modulzustand](../module_system.py), [Legacy-Skills](../skill_tree.py), [v2-Stat-Auflösung](../skilltree_v2/arsenal.py), [Logistik](../skilltree_v2/logistics.py) und [Fortschritt](../rpg_progression.py).

## Vorschlag für eine verlustfreie Migration

1. **Nur lesen und sichern.** Den vollständigen Slot einschließlich aller Begleitdateien kopieren und bytegenau hashen. Slot-ID, Schema, Wallet, aktive Ausrüstung, Champions, Fähigkeiten, alle Räume, Forschungs- und Expeditionszustände, XP, NG+, Idle-Zeitbudget und offene Berichte erfassen. Fehlende Dateien von einem nachweislich neuen Profil unterscheiden. Keine Daten aus einem anderen Slot ergänzen.
2. **Herkunft prüfen.** Vor dem Filtern alle Legacy-IDs und Ränge sichern. Belegte historische Zahlungen je Rang erstatten. Ein heutiger Listenpreis oder Dateidatum beweist den Kaufpreis nicht. Ohne Kaufbeleg die Vorschau als ungeklärt markieren. Eine ausdrückliche, snapshotgebundene Zustimmung zu einem Referenztarif wäre eine separate Einzelfallentscheidung.
3. **Vorschau berechnen.** Bisheriges Guthaben plus Erstattung ausweisen. V2-SP aus belegten Leveln, Sektorabschlüssen, katalogisierten Bossnachweisen und nachgewiesenen NG+-Zyklen ableiten, höchstens 90. Alte Skillränge erzeugen keine SP. Ein bloßer NG+-Zähler belegt keine getrennten Zyklen. Unbekannte IDs, unplausible Ränge und fehlende Wallet-Zuordnung bleiben offen.
4. **Transaktion nach Freigabe.** Slot exklusiv sperren, Hash und Guthaben unmittelbar erneut vergleichen und nur bei Übereinstimmung den validierten Zustand mit Erstattung, archivierten Alträngen und eindeutiger Quittung atomar speichern. Die vorhandene [Migrationsplanung](../skilltree_v2/live_profile.py) und [Vorschau](../skilltree_v2/migration_preview.py) liefern dafür Prüfungen. Vorherigen vollständigen Slot als Rückweg behalten. Kein pauschales Zurücksetzen erworbener Module oder Ressourcen.
5. **Einheitlicher Betrieb.** Nach erfolgreicher Übernahme ausschließlich die gemeinsame aktuelle Stat-Auflösung verwenden. Legacy-Daten nur als Herkunft und für Prüfung aufbewahren. Wiederholtes Laden und ein abgebrochener Versuch dürfen keine zweite Gutschrift erzeugen. Alte Sonderpfade erst nach verifizierter Migration abschalten. Bereits migrierte Profile erhalten keine erneute Erstattung.

Der bestehende Pfad besitzt bereits Quittungs-, Validierungs- und Referenzzustimmungslogik. Eine automatische Umstellung aller Altprofile ist ohne Entscheidung über unbelegte Preise und widersprüchliche Nachweise nicht freigegeben. Die vorgeschlagene Vereinheitlichung wurde hier nicht implementiert.

## Änderungen seit dem früheren Wirtschaftsaudit

Der frühere BAL-06–08-Bericht dokumentiert die angepasste Preiskurve bereits. Die heutigen Rumpfgrenzen und die Wahlvoraussetzungen aus SHP-01 werden inzwischen beim Kauf erzwungen. Nexus v2, Innenräume, Forschung, Fertigung und Expeditionen erweitern die möglichen Ausgaben und Einnahmen. Die gemeinsame Hüllen- und Kanonenkurve verändert die Wirkung von Käufen. Ein direkter Zeitvergleich mit früheren Berichten vermischt außerdem andere Seeds, Bildraten und Werkzeugstände. Die folgenden Werte wurden deshalb für den heutigen Code neu berechnet.

## Aktuelle Kaufökonomie

Alle Preise unten sind Listenpreise ohne Skills oder Rundungsvorteile durch Rabatte. Die Rumpfpreise stehen in [economy_pricing.py](../economy_pricing.py). Die Pflichtmodule und Wahlbedingungen stammen aus [upgrade_unlocks.py](../upgrade_unlocks.py). Jede Rumpfklasse verlangt die angegebenen Fortschrittswerte, die feste Kanonenstufe, mindestens **eine** Alternative sowie Credits und gegebenenfalls Cores. Modulkäufe benötigen zusätzlich den passenden Rumpf und eigene Fortschrittsgrenzen.

| Zielrumpf | Preis | Rumpf gesamt | Minimale Pflichtmodule* | Minimum gesamt | Cores gesamt | Level / Missionen / Sektoren | Feste Kanone | Eines der übrigen Module |
|---:|---:|---:|---:|---:|---:|---|---:|---|
| 1 | 0 | 0 | 0 | 0 | 0 | Start | — | — |
| 2 | 300 | 300 | 226 | 526 | 0 | 2 / 3 / 0 | — | A2, S2, P2, R2, H2, Radar2, Rep2 |
| 3 | 1.200 | 1.500 | 415 | 1.915 | 0 | 4 / 6 / 0 | 2 | A2, S2, P3, R2, H2, Radar2, Rep2 |
| 4 | 2.500 | 4.000 | 1.335 | 5.335 | 0 | 6 / 9 / 0 | 3 | A3, S3, P4, R3, H3, Radar3, Rep3 |
| 5 | 5.200 | 9.200 | 2.712 | 11.912 | 0 | 9 / 17 / 1 | 4 | A4, S4, P5, R4, H4, Radar4, Rep4 |
| 6 | 9.500 | 18.700 | 5.024 | 23.724 | 1 | 12 / 45 / 3 | 5 | A5, S5, P6, R5, H4, Radar5, Rep5 |
| 7 | 15.500 | 34.200 | 6.997 | 41.197 | 2 | 15 / 60 / 4 | 5 | A6, S6, P7, R6, H5, Radar6, Rep6 |
| 8 | 26.000 | 60.200 | 16.176 | 76.376 | 3 | 18 / 75 / 5 | 6 | A7, S7, P8, R7, H6, Radar7, Rep7 |
| 9 | 42.000 | 102.200 | 40.376 | 142.576 | 5 | 21 / 90 / 6 | 7 | A8, S8, P9, R8, H7, Radar8, Rep8 |
| 10 | 65.000 | 167.200 | 81.516 | 248.716 | 7 | 24 / 110 / 7 | 8 | A9, S9, P10, R9, H8, Radar9, Rep9 |
| 11 | 350.000 | 517.200 | 270.349 | 787.549 | 10 | 27 / 130 / 8 | 10 | A11, S11, P13, R11, H10, Radar11, Rep11 |
| 12 | 900.000 | 1.417.200 | 741.265 | 2.158.465 | 14 | 30 / 150 / 10 | 12 | A13, S13, P16, R13, H12, Radar13, Rep13 |

**Berechnung** Das Minimum berechnet den billigsten gültigen Kaufpfad je Zielrumpf einschließlich aller vorherigen Rümpfe und notwendiger Module. Die Wahl kann sich zwischen Zeilen unterscheiden. Kein zusätzlicher Ausbau, kein Rabatt, keine Zeit für das Erreichen der Freischaltung. Ein einmal gekaufter Modulrang wird nur einmal berechnet. Die Cores sind kumulierte Rumpfkosten.

### Grenzen je Rumpf

K steht für Kanone, A für Antrieb, S für Schild, P für Panzerung, R für Reaktor, H für Hangar, Rep für Reparatur.

| Rumpf | K | A | S | P | R | H | Radar | Rep |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 2 | 3 | 4 | 3 | 4 | 3 | 3 | 4 | 4 |
| 3 | 4 | 5 | 4 | 6 | 4 | 4 | 5 | 6 |
| 4 | 5 | 6 | 6 | 8 | 5 | 6 | 6 | 7 |
| 5 | 6 | 7 | 7 | 10 | 6 | 7 | 7 | 8 |
| 6 | 7 | 8 | 8 | 11 | 7 | 8 | 8 | 9 |
| 7 | 8 | 9 | 9 | 12 | 8 | 9 | 9 | 10 |
| 8 | 9 | 10 | 10 | 13 | 9 | 10 | 10 | 11 |
| 9 | 10 | 11 | 11 | 14 | 10 | 11 | 11 | 12 |
| 10 | 11 | 12 | 12 | 18 | 11 | 12 | 12 | 13 |
| 11 | 13 | 14 | 14 | 23 | 13 | 14 | 14 | 14 |
| 12 | 15 | 15 | 15 | 27 | 15 | 15 | 15 | 15 |

### Modulpreise je Zielstufe

Ein Strich kennzeichnet eine nicht vorhandene Zielstufe. Panzerung reicht bis 27, die anderen sieben Module bis 15. Modulpreise sind Creditkosten je einzelner Kauf. Die Modul-Fortschrittsbedingungen stehen unter der Tabelle.

| Zielstufe | Kanone | Antrieb | Schild | Panzerung | Reaktor | Hangar | Radar | Reparatur |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 189 | 340 | 472 | 416 | 340 | 378 | 226 | 303 |
| 3 | 511 | 612 | 850 | 749 | 612 | 680 | 409 | 544 |
| 4 | 765 | 918 | 1.276 | 1.123 | 918 | 1.021 | 612 | 817 |
| 5 | 1.480 | 1.776 | 2.466 | 2.171 | 1.776 | 1.973 | 1.184 | 1.578 |
| 6 | 3.934 | 4.721 | 6.557 | 5.770 | 4.721 | 5.245 | 3.147 | 4.196 |
| 7 | 10.371 | 12.446 | 17.286 | 15.211 | 12.446 | 13.829 | 8.297 | 11.063 |
| 8 | 17.631 | 21.158 | 29.386 | 25.859 | 21.158 | 23.509 | 14.105 | 18.807 |
| 9 | 29.973 | 35.968 | 49.956 | 43.961 | 35.968 | 39.965 | 23.979 | 31.972 |
| 10 | 50.955 | 61.146 | 84.925 | 74.734 | 61.146 | 67.940 | 40.764 | 54.352 |
| 11 | 86.623 | 103.948 | 144.372 | 127.047 | 103.948 | 115.498 | 69.299 | 92.398 |
| 12 | 125.604 | 150.724 | 209.339 | 184.219 | 150.724 | 167.471 | 100.483 | 133.977 |
| 13 | 188.405 | 226.086 | 314.009 | 276.328 | 226.086 | 251.207 | 150.724 | 200.966 |
| 14 | 235.507 | 282.608 | 392.511 | 345.410 | 282.608 | 314.009 | 188.405 | 251.207 |
| 15 | 294.383 | 353.260 | 490.639 | 431.762 | 353.260 | 392.511 | 235.507 | 314.009 |
| 16 | — | — | — | 444.715 | — | — | — | — |
| 17 | — | — | — | 458.056 | — | — | — | — |
| 18 | — | — | — | 471.798 | — | — | — | — |
| 19 | — | — | — | 485.952 | — | — | — | — |
| 20 | — | — | — | 500.530 | — | — | — | — |
| 21 | — | — | — | 515.546 | — | — | — | — |
| 22 | — | — | — | 531.013 | — | — | — | — |
| 23 | — | — | — | 546.943 | — | — | — | — |
| 24 | — | — | — | 563.351 | — | — | — | — |
| 25 | — | — | — | 580.252 | — | — | — | — |
| 26 | — | — | — | 597.660 | — | — | — | — |
| 27 | — | — | — | 615.589 | — | — | — | — |
| Summe 1 → Maximum | 1.046.331 | 1.255.711 | 1.744.044 | 7.846.165 | 1.255.711 | 1.395.236 | 837.141 | 1.116.189 |

Die Preisberechnung verwendet Basiskosten K 150, A 180, S 250, P 220, R 180, H 200, Radar 120 und Rep 160. Für Quellstufe n gilt zunächst gerundet Basis × 0,18 × 7 × Produkt der Wachstumsfaktoren bis n−1. Die Folge lautet 1,5 / 1,5 / 2,9 / 2,9 / 2,9 / 1,7 / 1,7 / 1,7 / 1,7 / 1,45 / 1,5 / 1,25 / 1,25 / 1,25. Anschließend gelten die Zielfaktoren 2 → 1,5, 3 → 1,8, 4 → 1,8, 5 → 1,2 und 6 → 1,1. Kanone 2 bleibt beim Faktor 1. Panzerung ab Quellstufe 15 nutzt den Preisanker der Quellstufe 14 und zusätzlich 1,03 hoch n−14. Erst danach werden die anwendbaren Rabatte gerundet.

Die gemeinsamen Modul-Gates für die Zielstufen 2 bis 15 lauten in Reihenfolge als Level / Missionen / Sektoren

- 1/1/0, 2/4/0, 3/6/0, 4/7/0, 5/9/0, 7/12/0, 9/20/1
- 11/35/2, 13/50/3, 16/65/4, 19/90/6, 23/110/7, 27/135/9, 32/160/10

Für Panzerung 16 bis 27 gilt das Gate der Stufe 15. Die Rumpfgrenze gilt zusätzlich für jede Modulart. Alle acht Module vollständig ab Stufe 1 kosten zusammen 16.496.528 Credits. Mit allen Rümpfen sind es 17.913.728 Credits vor Rabatten und zusätzlichen Systemausgaben. Die Panzerungsreihe allein kostet 7.846.165 Credits.

### Beispiel Rumpf 3 → 5

Ausgangsbestand K2 und Radar 2 genügt für den günstigen Pfad. K und Radar werden jeweils bis 4 ausgebaut. Die vier Modulkäufe kosten 511 + 765 + 409 + 612 = 2.297 Credits. Zusammen mit 2.500 + 5.200 für Rumpf 4 und 5 ergeben sich 9.997 Credits. Erforderlich für R5 sind Level 9, 17 Missionen, ein Sektor und die genannten Module. Andere Wahlmodule oder zusätzlich erworbene Ausrüstung ändern die Rechnung. Das erklärt den beobachteten Betrag von ungefähr 15.000 Credits, ohne dass hierfür ein eigener Preisfehler nachgewiesen wäre.

## Einnahmen und Ausgaben

- Aktive Kampagne vergütet Abschüsse. Der reguläre Normalgegner erhält aus Basisbeute und Missionsstufe, Gegnerfaktor, Sektorprofil und NG+ seinen Nominalwert. Der aktive Kreditbetrag ist gerundet beziehungsweise abgeschnitten aus Nominalwert × 0,45 × (1 + Kreditbonus), bei v2 Logistik mit eigener Addition. Boss- und Elitewerte stammen aus ihren Begegnungsdaten. Radar gibt je Rang über 1 vier Prozentpunkte Kreditbonus. Ein Abschluss schreibt die gesammelte Beute gut. Die Wiederholung erhält weiterhin Abschusscredits, weniger reguläre Core-Chancen und weniger XP. Core-Drops können bereits vor einem später verlorenen Kampf gutgeschrieben werden.
- Einmalige Meilensteine, Spielerlevel-Cores und wiederholbare Daily/Weekly-Belohnungen kommen hinzu. Vier von sieben Daily- und fünf von sechs Weekly-Aufgaben werden je Zeitraum gewählt. Abschlussboni betragen 240 Credits/1 Core täglich und 2.500 Credits/2 Cores wöchentlich. Beispielhafte Einzelaufgaben liegen bei 100–280 Credits täglich und 900–1.500 wöchentlich. Die realen Ziele und die Rotation begrenzen die Summe.
- Live-Idle und Offline teilen ein persistentes 24-Stunden-Fenster. Zwei Stunden Anlaufzeit werden nicht rückwirkend vergütet. Danach zählen höchstens acht bezahlte Stunden, höchstens fünf Cores. Die Kreditkurve nutzt 0,22 virtuelle Kills/s, 0,45 × 0,55 × 0,20 sowie den Leistungsfaktor, Idle-/Kreditboni und die Zeitstaffel 55 % für die erste bezahlte Stunde, 30 % bis Stunde 3 und 15 % bis Stunde 8. Der Creditdeckel ist 20 % des 45-Minuten-Referenzdeckels. Der Leistungsfaktor ist im Hauptpfad die begrenzte Wurzel aus Schaden und Champion-Einfluss, mit maximal 3. L3/L10 können die Auszahlung erhöhen, nicht die Zeitgrenze. Aktiver Spielstart setzt die Anlaufzeit zurück, nicht das gemeinsame Budget. Details stehen in [idle_economy.py](../idle_economy.py) und [main.py](../main.py).
- Weitere Einnahmen und Ausgaben entstehen durch Expeditionen, Forschungs- und Fertigungspfade, Innenräume, Beschwörungen, Reparaturzellen und Champion-Duplikate. Eine Einzelbeschwörung kostet 4, zehn kosten 34 Cores. Eine Reparaturzelle kostet 320 Credits und 1 Core. Hangar und Kommando besitzen eigene Ausbaukosten, Forschung kostet zusätzlich Zeit und Ressourcen. Diese optionalen Ausgaben fehlen im reinen Werftminimum. Siehe [Räume](../fortress_room_system.py), [Forschung](../interior_research.py), [Expeditionen](../expedition_system.py) und [Beschwörungen](../summon_system.py).

### Weitere wirtschaftliche Verpflichtungen

Diese Ausgaben konkurrieren mit dem Werftbudget und sind nicht in den 17.913.728 Credits enthalten. Die Summen sind die Listenpreise aller Raumränge, keine Pflichtkäufe für den Kampagnenabschluss.

| Raum | Credits gesamt | Cores gesamt |
|---|---:|---:|
| Hangar | 480.000 | 92 |
| Kommandozentrale | 400.000 | 80 |
| Forschungslabor | 9.850 | 34 |
| Fertigungsbucht | 6.100 | 22 |
| Navigation | 365.000 | 74 |
| Mannschaft | 250.000 | 52 |
| Reaktor | 310.000 | 62 |
| Verteidigung | 283.000 | 59 |
| **Summe** | **2.103.950** | **475** |

Alle elf Forschungsprojekte haben zusammen 260.500 Credits und 112 Cores Forschungskosten. Ein einmaliger Fertigungsvorgang je Rezept kostet zusätzlich 49.300 Credits und 45 Cores. Abhängige Rezepte können Geräte verbrauchen, wodurch eine dauerhafte Vollsammlung teurer wird. Expeditionsbelohnungen nutzen die Basis 3 × nominale S5-Normalbeute des Zielsektors bei Schiffslevel 12. Je abgeschlossenem Wegpunkt gilt Basis × (1 + 0,25 × Risiko), danach der NG+-Multiplikator. Ein zusätzlicher Core für ein Anomalieziel ist je Sektor einmalig. Die Navigation verwendet dieselben Raumpreise und wird hier nicht doppelt gerechnet. Die Expeditionslogik steht in [expedition_system.py](../expedition_system.py).

Für einen konkreten Kauf gilt ohne Rabatt der Tabellenpreis. Mit Legacy-Kontrakten wird je Kauf auf höchstens 50 % begrenzt und gerundet. Der vorhandene Skill liefert 4 % je Rang. V2-L7 gilt nur für Module, mit L10 und maximaler Tiefe höchstens 7 %. Ein Vergleich muss daher den tatsächlichen Skillpfad und nicht nur die Ausrüstung berücksichtigen. Raum-, Forschungs- und Craftingkosten verwenden eigene Preisregeln.

### Vergleich repräsentativer Einnahmen

Automatisierte Einzelproben mit Seed 1901 bei 10 Hz. Die Profile verwenden die oben berechneten günstigen Pflichtmodule und das Mindestlevel des Zielrumpfs. Sie sind Modellprofile und keine beobachteten Spielstände. Der aktive Wert stammt aus einem gewonnenen normalen Kampf in 1. Stufe des jeweiligen Sektors, einschließlich 12 Sekunden Bedienzeit. Keine Quest- oder Meilensteinabholung in dieser Rate. Die Idle-Probe nutzt Stufe 7, Leistungsfaktor 1, keine Skills und ein frisches Budget. Sie zeigt Credits nach 1/4/8/12/24 Stunden Abwesenheit. Unterschiedliche Stufen, Gegnerpools, NG+, Radar und Boni verändern die Werte.

| Sektor | Rumpf | Aktiver Sieg Sekunden | Credits | Credits/min inkl. Bedienung | Nächster Rumpfpreis | Reine Creditzeit* | Idle 1 / 4 / 8 / 12 / 24 h |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 29,2 | 30 | 43,7 | 300 | 6,9 min | 0 / 1.366 / 2.571 / 2.843 / 2.843 |
| 3 | 3 | 17,4 | 21 | 42,9 | 2.500 | 58,3 min | 0 / 1.066 / 2.007 / 2.383 / 2.383 |
| 5 | 5 | 17,6 | 69 | 139,9 | 9.500 | 67,9 min | 0 / 1.432 / 2.697 / 3.202 / 3.202 |
| 8 | 7 | 16,0 | 84 | 180,0 | 26.000 | 144,4 min | 0 / 4.198 / 7.903 / 9.385 / 9.385 |
| 10 | 8 | 13,1 | 159 | 380,1 | 42.000 | 110,5 min | 0 / 6.831 / 12.858 / 15.269 / 15.269 |
| 12 | 9 | 24,6 | 201 | 329,5 | 65.000 | 197,3 min | 0 / 7.864 / 14.803 / 17.579 / 17.579 |
| 15 | 10 | 31,5 | 741 | 1.022,1 | 350.000 | 342,4 min | 0 / 10.896 / 20.511 / 24.357 / 24.357 |

**Einordnung** Preis geteilt durch die jeweilige Einzelprobenrate. Keine Prognose der tatsächlichen Kaufzeit. Freischaltungen, weitere Module, Cores, Niederlagen und einmalige Belohnungen fehlen in dieser vereinfachten Zeit. Die Idle-Proben ergeben ab 4 Stunden jeweils fünf Cores. Die 12-Stunden-Probe verbraucht bereits zehn Stunden einschließlich Anlaufzeit.

### Vergleich von Kaufstrategien

Neue isolierte Profile, NG+0, Seed 1901, 60 aktive Minuten je Kalendertag, 10-Hz-PvE mit 12 Sekunden Bedienzeit pro Kampf. Automatische Abwehr und Übermodus, bei Niederlage Wiederholung einer vorherigen normalen Mission. Die Strategien investieren bevorzugt in Waffen, Hangar, Verteidigung, gleichmäßige Module oder Rumpf. Die Rumpfstrategie wurde im Messlauf um die bereits produktiv vorhandene Modul-Wahlbedingung ergänzt. Die ursprüngliche Werkzeuglogik berücksichtigte nur feste Module und blieb deshalb fälschlich auf R1. Die eigentliche Kaufprüfung blieb unverändert.

| Strategie | Rumpf beim ersten Abschluss | Aktive min / Tage | Niederlagen / Wiederholungen | Einnahmen | Ausgaben | Rest Credits | Offline-Anteil |
|---|---:|---:|---:|---:|---:|---:|---:|
| Offensiv | 9 | 273,26 / 5 | 77 / 77 | 833.324 | 825.999 | 7.325 | 18,1 % |
| Drohnen | 9 | 304,22 / 6 | 94 / 94 | 963.785 | 955.085 | 8.700 | 21,4 % |
| Defensiv | 9 | 313,49 / 6 | 85 / 85 | 909.067 | 900.733 | 8.334 | 21,0 % |
| Ausgewogen | 9 | 279,33 / 5 | 77 / 77 | 833.838 | 825.999 | 7.839 | 17,7 % |
| Rumpf | 11 | 438,66 / 8 | 147 / 147 | 1.120.335 | 1.107.741 | 12.594 | 15,8 % |

Bilanzen berücksichtigen den letzten Einkaufs- und Abholschritt. Die Abschlusszeit bezeichnet den ersten Sieg über 15/15. Die höheren Einnahmen des Rumpfpfads entstehen zu einem großen Teil durch zusätzliche Wiederholungen.

| Strategie | Module beim ersten Sieg K/A/S/P/R/H/Radar/Rep |
|---|---|
| Offensiv | 10/9/8/9/9/9/10/9 |
| Drohnen | 10/9/9/9/10/10/10/9 |
| Defensiv | 10/9/9/10/9/9/10/9 |
| Ausgewogen | 10/9/9/9/9/9/10/9 |
| Rumpf | 12/1/1/1/1/1/12/1 |

Im ausgewogenen Lauf kommen 167.037 Credits aus normalen Erstkämpfen, 69.378 aus ersten Bossen, 424 aus ersten Elitekämpfen, 369.011 aus normalen Wiederholungen, 147.788 aus Idle, 68.100 aus Meilensteinen und 12.100 aus Daily/Weekly samt Boni. R3 wurde nach 25,15 Minuten, R5 nach 76,50 Minuten gekauft. Beim reinen Rumpfpfad wurde R3 bereits nach 3,95 Minuten erreicht. Wahlmodule und feste Kanonenstufen beschleunigen oder bremsen die Pfade unterschiedlich.

Die Probe ist kein manueller Spieldurchlauf. Der Simulator bildet weder alle neueren Interior-, Forschungs-, Fertigungs- und Ausrüstungsentscheidungen noch alle manuellen Steuerungen ab. Es wurde ein Seed gemessen. Die frühere 30-Hz-Prüfung in [BAL-06 bis BAL-08](BAL_06_08_UMSETZUNG.md) bleibt ein eigener historischer Vergleich. Zahlen sind nicht direkt zwischen den Werkzeugständen austauschbar.

## Begründeter Vorschlag zur Entscheidung

Die größten Hebel sind frühe Pflichtkäufe und kumulierte Einmalbelohnungen. Eine pauschale Preiserhöhung würde auch ohnehin teure Panzerung und Endgame-Käufe treffen. Zuerst sollte der Spieler zwischen sinnvollen Spezialisierungen wählen können. Für eine erste Gegenprobe wurde eine nur im Messwerkzeug wirksame Rumpfkurve aus Zielminuten × repräsentativer aktiver Einzelprobenrate, auf 100 Credits gerundet, geprüft. Die Zielzeiten sind Vorschläge für die Entscheidung, keine abgeleiteten Pflichtwerte.

| Zielrumpf | Heute | Referenzrate Credits/min | Zielminuten | Probe |
|---:|---:|---:|---:|---:|
| 2 | 300 | 43,7 | 8 | 350 |
| 3 | 1.200 | 43,7 | 30 | 1.300 |
| 4 | 2.500 | 42,9 | 60 | 2.600 |
| 5 | 5.200 | 42,9 | 180 | 7.700 |
| 6 | 9.500 | 139,9 | 120 | 16.800 |
| 7 | 15.500 | 180,0 | 130 | 23.400 |
| 8 | 26.000 | 380,1 | 130 | 49.400 |
| 9 | 42.000 | 329,5 | 180 | 59.300 |
| 10 | 65.000 | 1.022,1 | 120 | 122.700 |
| 11 | 350.000 | 1.022,1 | 350 | 357.700 |
| 12 | 900.000 | 1.022,1 | 600 | 613.300 |

Die Probe senkt die gesamte Rumpfsumme von 1.417.200 auf 1.254.550 Credits und verlagert Kosten in die mittlere Phase. Im ausgewogenen Vergleich mit identischem Seed stieg die Abschlusszeit von 279,33 auf 361,43 Minuten, die Niederlagen von 77 auf 123. R3 verschob sich von 25,15 auf 27,07 Minuten, R5 von 76,50 auf 87,68 Minuten. Die Variante erreicht das frühe Mehrtagesziel weiterhin nicht und erhöht die Niederlagen deutlich. **Diese Gesamtkurve wird deshalb nicht zur direkten Übernahme empfohlen.**

Empfohlen ist eine kleinere, getrennt geprüfte Anpassung der frühen Rumpf- und Modulpreise. Als nächster Versuch eignen sich die R5-Mehrkosten von 2.500 Credits bei unveränderten R2–R4- und Endgame-Preisen. Für Module sollten die bestehenden Faktoren je Zielstufe separat gegen tatsächlichen Mehrwert und Pflichtanteil geprüft werden. Keine Erhöhung der Panzerung allein zur Verlangsamung des Rumpfpfads. Bei einem typischen frühen Einkauf muss die Rechnung neben der Rate auch erwartbare Erstabschluss- und Questgutschriften abziehen. Rumpf- und Modulkosten dürfen dabei nicht doppelt gezählt werden.

Für die endgültige Entscheidung fehlen mehrere Seeds mit 30 Hz, alternative Kaufstrategien und eine gesonderte Prüfung der neuen Innenraum- und Forschungsinvestitionen. Eine reine Kalenderbremse würde aktive Spieler unterschiedlich treffen. Die ungetestete kleinere Variante bleibt ein Vorschlag.

## Prüfung und Grenzen

43 gezielte Tests zu Preisen, Freischaltungen, Idle und Migration bestanden. Die absichtlich ausgelöste Speicherfehler-Ausgabe gehört zu einem getesteten Fehlerpfad. Die vollständige Suite wurde für diese reine Analyse nicht erneut ausgeführt.

Die Simulation nutzte die aktuellen Preisfunktionen in einem isolierten Prozess. Das vorhandene Werkzeug hat für historische Vergleiche standardmäßig ältere Preisfunktionen hinterlegt. Für diese Messung wurden im Prozess die aktuellen Funktionen gesetzt. Keine produktive Datei wurde dadurch geändert. Der Rumpfvergleich berücksichtigt zusätzlich die Wahlbedingungen nur für die Strategieauswahl. Der Gegenversuch setzte die oben genannten Rumpfpreise ausschließlich im Arbeitsspeicher.

Relevante Werkzeuge sind [Strategievergleich](../tools/simulate_bal_06_08_strategies.py), [Kampfsimulation](../tools/audit_bal_06_08.py) und [Migrationstests](../tests/test_skilltree_migration_preview.py). Kein produktiver Slot wurde migriert oder beschrieben.
