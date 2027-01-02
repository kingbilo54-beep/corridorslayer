# CORRIDOR SLAYER – Master-Roadmap V1.0

Diese Datei ist die zentrale, verbindliche Entwicklungsroadmap. Die bisherige [Roadmap](ROADMAP.md) bleibt als historisches Dokument erhalten.

## Aktueller und nächster Entwicklungsschritt

Die lokale Abschlussprüfung umfasst [Performance](reports/ROADMAP_1_PERFORMANCE_FINAL.md), [Grafik](reports/ROADMAP_1_REMAINING_ASSETS.md), [Balance](reports/ROADMAP_1_BALANCE.md), [Online-Dienste](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md) und [Regression](reports/ROADMAP_1_TEST_RESULTS.md). Nächster Prüfpunkt ist der S22-Langzeittest. Die [Übergabe](reports/ROADMAP_2_HANDOVER.md) bündelt die offenen Abhängigkeiten. Die folgenden Meilensteine dokumentieren den bisherigen Verlauf.

**MOD-03 und Interior** sind über die gemeinsame Moduswahl und die vorhandenen Räume integriert. Die [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) dokumentiert die acht funktionalen Räume und ihre verbleibenden Aufgaben. Die [zweite Roadmap](ROADMAP_2_BACKLOG.md) sammelt zurückgestellte Darstellungs- und Bedienungswünsche.

**MOD-01** ist im produktiven Umfang technisch abgeschlossen. Das [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md), der [Implementierungsbericht](reports/MOD_01_IMPLEMENTIERUNG.md) und die [Wirtschaftskorrektur](reports/MOD_01_WIRTSCHAFT.md) ergänzen die früheren [PvE-Proben](reports/MOD_01_PROBEMESSUNG.csv). Der GitHub-Stand des technischen Abschlusses wurde auf `codex/combat-campaign-revamp` bei `745e3db` bestätigt. Die verbleibende Abnahme steht unter MOD-01, MOD-06, MOD-08, TEC-05 und TEC-09.

**MOD-Abschnitt** – [Gesamtbericht](reports/MOD_ABSCHLUSS.md) mit 991 bestandenen Tests in 103 Modulen. Manuelle Abnahme und spätere Balanceprüfung bleiben offen. Die sichtbaren Außenmodule nach **INT-03, INT-07 und INT-16** bleiben zurückgestellt. Die Gesamtbalance wurde in TEC-11 umgesetzt.

Champion V2 ist technisch umgesetzt und mit sechs Identitäten, fünf Mannschaftsplätzen und individuellen Fähigkeiten produktiv angebunden. Der [Implementierungsbericht](reports/CHAMPION_V2_IMPLEMENTIERUNG.md) dokumentiert 947 bestandene Regressionstests und die Laufzeitproben. Die manuelle Sichtabnahme bewegter Kontakte und der mobilen Bedienung bleibt offen. Die manuelle Sichtabnahme von Endless und Champion-Kontakten bleibt offen. Die [numerische Vorlage](reports/MOD_01_ENDLESS_KONZEPT.md) bildet die Grundlage der produktiven V4-Regeln.

**Versionsbereinigung.** Der [Nachweis zur einheitlichen Nexus-V2-Laufzeit und sicheren Migration](reports/SPIELSTAND_VERSIONSBEREINIGUNG.md) dokumentiert die isolierte Prüfung. Persönliche Slots bleiben bis zur Freigabe unverändert. Unbelegte Altpreise bleiben gesperrt.

**Wirtschaft V3.** Die [finale C2-Korrektur](reports/ECON_V3_FINAL.md) ist produktiv umgesetzt. R8 wurde in neun Läufen an Tag 5–6 und R10 an Tag 11–13 erreicht. Die Champion-Progression nutzt diese unveränderte Wirtschaftsgrundlage. Die Bossdiagnose und die offenen Grenzen stehen im Bericht.

**QST-01 bis QST-07** sind umgesetzt. Der [Gesamtbericht](reports/QST_ABSCHLUSS.md) enthält den Prüfstand mit 1.001 bestandenen Tests in 104 Modulen, die Prämiengrenzen und die verbleibenden Einschränkungen laufender Altperioden.

**END-01 bis END-08** · [Umsetzung und PvE-Proben](reports/END_01_08_IMPLEMENTIERUNG.md). Die zweite Galaxie ist über die Sternenkarte erreichbar. Die Hüllenkurve und optionale NG+-Gefahren wurden in TEC-11 angepasst. Gegnergrafiken und manuelle Abnahme bleiben offen.

**VIS-01 bis VIS-09** · [Prüfbericht](reports/VIS_01_09.md) mit Pygame-Aufnahmen und Hüllenrechnung. Der Audioabschnitt wird separat dokumentiert.

**VIS-10 bis VIS-18** · [CORRIDOR FM](reports/VIS_10_18.md) mit drei Sendern, sechs eigenen Partituren und Profilfreischaltungen. Hardwareprüfung und spätere Studioproduktion bleiben offen.

**TEC-01 bis TEC-08** · [Technische Prüfung und Messwerte](reports/TEC_01_08.md). Desktopmessungen und Android-Emulation werden separat ausgewiesen.

**TEC-09, TEC-10 und TEC-12** · [Beta-Installation und manuelle Prüfliste](reports/TEC_09_10_12_BETA.md). Der erste S22-Test zeigte starke Verzögerungen. Die [Android-Korrektur 0.1.2](reports/TEC_ANDROID_S22.md) ist auf dem S22 installiert und in S1/1 gemessen. Die Langzeitabnahme bleibt offen. Die produktive Gesamtbalance ist unter TEC-11 dokumentiert.

## Status und Zählung

Die Liste enthält 120 Aufgaben. Die Zählung basiert auf den Statusangaben der verbindlichen Einträge.

| Status | Anzahl |
| --- | ---: |
| Abgeschlossen | 19 |
| Technisch umgesetzt | 79 |
| Manuelle Abnahme ausstehend | 6 |
| Externe Voraussetzung ausstehend | 9 |
| Grafikproduktion ausstehend | 5 |
| Offen | 2 |
| **Gesamt** | **120** |

**Bewertung** Abgeschlossen bezeichnet nachgewiesene Aufgaben im vereinbarten Umfang. Technisch umgesetzt kennzeichnet funktionierende Implementierungen mit möglicher späterer Feinabnahme. Die übrigen Status zählen als verbleibende Aufgaben. Historischer Ausgangspunkt waren 90 von 120, davon 17 ausdrücklich abgeschlossen. Die [Abschlussübersicht](reports/ROADMAP_1_FINAL_REPORT.md) ordnet die Nachweise ein.

Die [Testprotokolle der Wirtschaftsetappe](artifacts/BAL0608_implementation_tests.log) dokumentieren 674 bestandene Tests. Der frühere [SHP-07-Lauf](artifacts/SHP07_FINAL/suite/suite_summary.json) umfasste 707 Tests. Die frühere Suite bestand mit 878 Tests in 90 isolierten Modulen. Die C2-Prüfung umfasst 924 bestandene Tests. Die [Wirtschaft-V3-Regression](reports/ECON_V3_FINAL.md) bestand mit 928 Tests. Die [Champion-Gesamtprüfung](reports/CHM09_GESAMTPRUEFUNG.md) dokumentiert Vorschauen und Messwerte. Die [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) beschreibt den Lauf für MOD-03 und Interior.

## Bereits erreichte Meilensteine

| System | Vorhandene Grundfunktion und verbleibende Grenze |
| --- | --- |
| Kampagne | 15 Sektoren mit 225 Missionen und chronologischer Bosseinführung in [Kampagnenkatalog](campaign_system.py) und [BAL-03-Bericht](artifacts/BAL03_BOSSCHRONOLOGIE.md). Weitere Spielmodi bleiben offen. |
| Bossphasen | Getrennte Lebenspools, Transformation und Tod in [boss_phases.py](boss_phases.py). [Animationstests](tests/test_boss_v3_art.py) prüfen die Formauswahl. Die manuelle Sichtprüfung bleibt gesondert. |
| Nexus v2 | [Katalog und Stat-System](skilltree_v2/catalog.json) mit sechs Bäumen, Profilverwaltung und Editor. [Profilverwaltung](skilltree_v2/live_profile.py) schützt Migrationen. Die Synergiebalance bleibt offen. [Versions- und Migrationskonzept](reports/SPIELSTANDVERSIONEN_UND_UPGRADE_OEKONOMIE.md) dokumentiert die getrennten Laufzeitpfade. Eine allgemeine Umschaltung ist noch nicht freigegeben. |
| Spielstände | Drei unabhängige Slots in [save_slots.py](save_slots.py), geprüft durch [Slot-Tests](tests/test_save_slots.py). |
| Upgrade-Freischaltungen | [Zentrale Voraussetzungen](upgrade_unlocks.py) und [Tests](tests/test_upgrade_unlocks.py) für Werftkäufe. |
| Idle-System | [Gemeinsames Zeitbudget](idle_economy.py) und [Tests](tests/test_idle_economy.py) für Live- und Offline-Vergütung. |
| Werft | [Modulverwaltung](module_system.py), [modularer Renderer](modular_ship_renderer.py) und [Werftabschluss](reports/SHP_07_WERFTABSCHLUSS.md) sind geprüft. |
| Testarena | [Isolierte PvE-Testarena](combat_test_arena.py) mit [Tests](tests/test_combat_test_arena.py). Sie ist kein veröffentlichter Spielmodus. |
| Animierte Hintergründe | [Renderer](campaign_backgrounds.py) mit begrenztem Cache und [Kampagnentests](tests/test_campaign_backgrounds.py). |
| Normale Gegner | [Asset-Anbindung](normal_enemy_assets.py) und [Kampflogik](normal_enemy_combat.py) mit [Integrationstests](tests/test_normal_enemy_integration.py). Historische Assets bleiben erhalten. |
| Interior | [Raumansichten](fortress_interior.py), [Raumränge](fortress_room_system.py), Hangar, Kommando, Forschung, Fertigung, Reaktor, Verteidigung, [Navigation](reports/INT_14_NAVIGATION_KONZEPT.md) und [Mannschaft](reports/INT_15_MANNSCHAFTSQUARTIERE_KONZEPT.md) sind integriert. Außenüberlagerungen bleiben offen. |
| Champions | [Registry](champions/registry.json) und [Beschwörung](summon_system.py) mit aktiven Fähigkeiten und Sammlungsboni. Ausbau und Gesamtbalance bleiben offen. |
| Quests | [Tages- und Wochenaufgaben](quest_system.py) sowie [Meilensteine](milestone_system.py). Weitere Aufgabenarten und Belohnungsabnahme bleiben offen. |

## Verbindliche Aufgaben

### BOS – Bosse und Animationen

- **BOS-01: Neue Boss-Sprites vollständig bereitstellen.** — Grafikproduktion ausstehend · [Nachweis oder Bezug](boss_v3_art.py). Zwölf V3-Manifeste mit Körperclips vorhanden. Kurze Angriffs- und Trefferfolgen bleiben laut Sichtbericht teilweise knapp. Weitere Bossgrafik-Arbeit ist vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-02: Beide Bossformen vollständig ausarbeiten.** — Grafikproduktion ausstehend · [Nachweis oder Bezug](tests/test_boss_v3_transform_poses.py). Beide Formen und Transformation sind registriert und getestet. Weitere Zwischenposen und manuelle Sichtprüfung bleiben offen. Weitere Ausarbeitung ist vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-03: Ausrichtung und Anatomie vereinheitlichen.** — Grafikproduktion ausstehend · [Nachweis oder Bezug](tests/test_boss_animation_priorities.py). Formgerechte Auswahl und Fallbacks sind getestet. Anatomische Qualität bleibt eine Sichtprüfung. Weitere anatomische Überarbeitung ist vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-04: Konstante Sprite-Größe über alle Animationszustände.** — Manuelle Abnahme ausstehend · [Nachweis oder Bezug](tests/test_boss_v3_art.py). Gemeinsame Zeichenfläche und Formauswahl sind für alle registrierten Bosse geprüft. Der Spieler meldet sichtbare Größenänderungen bei Angriffen. Der Mangel muss im Kampf reproduziert und vermessen werden. Die Korrektur bleibt vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-05: Ankerpunkte und Frame-Abmessungen korrigieren.** — Abgeschlossen · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Gemeinsame Körperanker und Frame-Abmessungen wurden im Renderer geprüft.

- **BOS-06: Flüssige Animationswiedergabe.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_boss_v3_motion.py). Vorwärts laufende Zyklen und unabhängige Animationsuhren sind durch Regressionstests und Vorschauen belegt.

- **BOS-07: Bewegung und Laufanimationen synchronisieren.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_boss_v3_motion.py). Wegabhängige Bodenzyklen und Stillstand sind für beide Formen getestet.

- **BOS-08: Flug- und Schwebeanimationen verbessern.** — Abgeschlossen · [Nachweis oder Bezug](boss_v3_motion.py). Flügel- und Schwebeprofile mit eigenem Zeitverlauf sind implementiert und getestet.

- **BOS-09: Angriffsanimationen visuell korrekt darstellen.** — Grafikproduktion ausstehend · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Angriffsauswahl und Kontaktfenster sind geprüft. Einige Angriffsfolgen besitzen weiterhin wenige Posen. Weitere Angriffsposen und visuelle Korrekturen bleiben vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-10: Alle Bosse im tatsächlichen Spiel validieren.** — Manuelle Abnahme ausstehend · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Pygame-Vorschauen liegen vor. Der Bericht hält die manuelle Kampfprüfung offen. Die weitere visuelle Kampfprüfung bleibt vorläufig zurückgestellt. · [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **BOS-11: Spire Walker G1/G2 überprüfen und korrigieren.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_spire_walker_boss.py). G1 und G2 wurden im selben Gefecht getrennt anvisiert und zerstört. Der jeweils andere Generator und der Körper behalten ihre HP. [Laufzeitprüfung B](reports/ROADMAP_1_REMAINING_ASSETS.md)

### BAL – Balancing und Wirtschaft

- **BAL-01: Ursachen der One-Shot-Bosskämpfe untersuchen.** — Abgeschlossen · [Frühere Analyse](artifacts/BAL_02_04_05.md) · [TEC-11](reports/TEC_11_GESAMTBALANCING.md). Der beinahe maximale Spielstand dominierte frühere Sektoren. Kein nachgewiesener Fehler. Die neue Kanonenkurve flacht ab K12 ab. · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

- **BAL-02: Zu geringen Gegnerschaden untersuchen.** — Technisch umgesetzt · [Abnahme](reports/TEC_11_GESAMTBALANCING.md). Feste NG+-Untergrenze für den Astralkentaur, Sturmangriff und Phasenstoß am Nullpunkt auf Hoch ×3 sowie zusätzlicher Rissstoß in optionalen Bruchgalaxie-NG+-Kämpfen. Brute und erstes Finale mit reaktiver Abwehr geprüft. Heilung und Abwehrfenster bleiben Betathemen.

- **BAL-03: Chronologische Bossfreischaltung.** — Abgeschlossen · [Nachweis oder Bezug](artifacts/BAL03_BOSSCHRONOLOGIE.md). Einführungen, 45 Plätze, NG+ und Elitepfade wurden mit Regressionen geprüft.

- **BAL-04: Schadenszahlen und numerische Progression.** — Technisch umgesetzt · [Produktive Kurven](reports/TEC_11_GESAMTBALANCING.md) · [Kampf und Werft](tests/test_combat_progression.py). Kanone ab K12 ×1,45 je Kauf, offensive Drohnen ×1,65 mit eigenem D1-Bonus. Die alte Referenz K12 mit 10.659 Trefferschaden wurde durch 7.967 ersetzt.

- **BAL-05: HP-Entwicklung aller zwölf Rumpfstufen.** — Technisch umgesetzt · [Hüllenformel](hull_progression.py) · [Abnahme](reports/TEC_11_GESAMTBALANCING.md). Variante C mit P16–18 ×1,20 und P19–27 ×1,10. R12/P27 mit L60 und Lunara ergibt bei 24 SP Arsenal 857.136 HP. Alte Prüfpunkte behalten den Hüllenanteil.

- **BAL-06: Upgrade-Kosten und Einnahmen abstimmen.** — Technisch umgesetzt · [C2-Abschluss](reports/ECON_V3_FINAL.md). R7/R8 moderat angepasst, R9/R10 nach C2 übernommen. R11/R12 unverändert.

- **BAL-07: Aktives und passives Einkommen abstimmen.** — Technisch umgesetzt · [C2-Abschluss](reports/ECON_V3_FINAL.md). Erstabschluss ×0,85, Wiederholung ×0,80, unabhängige Core-Würfe und begrenztes Idle-Budget.

- **BAL-08: Fortschrittsdauer und frühe Rumpfprogression.** — Technisch umgesetzt · [Neun 30-Hz-Läufe](reports/ECON_V3_FINAL.md). R8 an Tag 5–6, R10 an Tag 11–13. Die Abweichungen zum Richtwert bleiben dokumentiert.

- **BAL-09: Kampagnenabschluss mit Rumpfstufe 8–10.** — Manuelle Abnahme ausstehend · [V3-Kaufpfade](reports/ECON_V3_FINAL.md) · [TEC-11](reports/TEC_11_GESAMTBALANCING.md). Neun erste Kampagnenabschlüsse mit R9. Drei aufgezeichnete R9-Profile gewannen unter C erneut mit reaktivem Schild. Frühere R8-Proben und offene manuelle Prüfung unter [BAL-06 bis 08](reports/BAL_06_08_UMSETZUNG.md). · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

- **BAL-10: NG+-Finale-Skalierung korrigieren.** — Technisch umgesetzt · [Regression](tests/test_astral_centaur_finale.py) · [Messung](reports/TEC_11_GESAMTBALANCING.md). Feste Untergrenze je Form und Basisschaden im Finale ab NG+1. NG+0, 1, 10, 20 und 50 geprüft. Sturmangriff ×1,85 in beiden Formen.

- **BAL-11: Vollständige Zweiphasensimulation.** — Technisch umgesetzt · [TEC-11](reports/TEC_11_GESAMTBALANCING.md) · [Chronologie](tests/test_boss_chronology.py). 45 Begegnungen auf Zuordnung und Startwerte geprüft. Zweiphasenläufe für repräsentative Bosse und alle fünf Gebietsfinale auf Hoch. Manuelle Abnahme sämtlicher Phasen noch offen. · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

- **BAL-12: Aktive Kampfmechaniken erweitern.** — Technisch umgesetzt · [Kampfmechaniken](tests/test_tactical_combat.py) · [Bruchgalaxie](tests/test_endgame.py). Schildimpuls, Bosszustände und angekündigte Rissstöße sind integriert. Abwehrfenster und Bedienbarkeit im Langzeittest prüfen. · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

- **BAL-13: Balancing anhand regulärer Spielstände.** — Technisch umgesetzt · [V3-Profile](reports/ECON_V3_BOSS_SNAPSHOTS.json) · [Wiederholungsproben](reports/TEC_11_GESAMTBALANCING.md). Drei tatsächlich erspielte automatisierte R9-Siegprofile unter C erneut geprüft. Persönliche Spielstände wurden nicht verwendet. Weitere manuelle Stichproben offen. · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

- **BAL-14: Nexus-Synergien unter Erhalt des bestehenden Konzepts.** — Technisch umgesetzt · [Nexus-Vergleiche](reports/TEC_11_GESAMTBALANCING.md). Sechs Richtungen mit 24 SP und ein gemischter 90-SP-Build verglichen. Heileffekte und Präzisionsfenster auf NG+10 in der manuellen Beta prüfen. · [PvE-Prüfung C](reports/ROADMAP_1_BALANCE.md)

### SHP – Modulare Schiffskonstruktion

- **SHP-01: Einheitlichen Konstruktionsstandard definieren.** — Abgeschlossen · [Nachweis oder Bezug](reports/SHP_01_SCHIFFSKONSTRUKTION.md). Standard, Ebenenschema und geprüfter Assetbestand sind dokumentiert. Die verbindliche Ergänzung enthält Rumpfgrenzen, Wahlvoraussetzungen, Grafikbudget und Bestandskompatibilität. [Kompatibilitätskonzept](reports/SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md) Die Matrix und Wahlbedingungen werden in der Werft durchgesetzt. [Kaufregeln und Prüfung](reports/SHP_KAUFREGELN_IMPLEMENTIERUNG.md)

- **SHP-02: Zwölf modulare Grundrümpfe mit integrierten Modulaufnahmen produzieren.** — Abgeschlossen · [Produktionsbericht](reports/SHP_02_MODULARE_RUMPFGRAFIKEN.md). Zwölf Rümpfe mit 36 getrennten RGBA-Ebenen, Metadaten und Montagevorschauen liegen vor. Die Geometrieprüfung umfasst 973 zulässige Paare und 2.700 Paare einschließlich Altprofilen. Der produktive Renderer bleibt unverändert.

- **SHP-03: Kanonen konstruktiv integrieren.** — Abgeschlossen · [Produktionsbericht](reports/SHP_03_MODULARE_KANONEN.md). Fünf Motive in zwei Ansichten, Feuer- und Effektdateien sowie zwölf Vorderkanten liegen separat vor. 92 zulässige und 88 Altprofil-Platzierungen wurden geprüft. Die produktive Umstellung bleibt SHP-05/06 vorbehalten.

- **SHP-04: Antriebe konstruktiv integrieren.** — Technisch umgesetzt · [Finalisierung](reports/SHP_04_05_FINALISIERUNG.md). V2-Gehäuse und Energieebenen sind integriert. Optische Feinarbeit an Lichtwirkung und Übergängen bleibt zurückgestellt.

- **SHP-05: Mehrschichtigen Schiffsrenderer implementieren.** — Technisch umgesetzt · [Finalisierung](reports/SHP_04_05_FINALISIERUNG.md). Gemeinsame Komposition in Kampf, Idle, Testarena und Werft. Optische Feinabstimmung der Überdeckungen bleibt zurückgestellt.

- **SHP-06: Rückstoß, Mündungsfeuer und Waffeneffekte.** — Technisch umgesetzt · [Laufzeitprüfung](reports/SHP_06_WAFFENEFFEKTE.md). Modulare Effektfamilien, synchronisierte Laufbewegung und Mündungsanker sind im Kampfrenderer und in Regressionstests geprüft.

- **SHP-07: Werftdarstellung überarbeiten.** — Abgeschlossen · [Werftabschluss](reports/SHP_07_WERFTABSCHLUSS.md), [Regressionstests](tests/test_shp07_shipyard.py). Aktuelle und nächste Außenansicht, Werte, Kosten und Voraussetzungen sind geprüft. 707 Tests bestanden, Laufzeitansichten für zwölf Rümpfe gesichtet. Manuelle Touchprüfung bleibt offen.

### INT – Interior V2

- **INT-01: Interaktive Schnittansicht des Schiffes.** — Abgeschlossen · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Die Schiffsmap nutzt die fünf Schnittbilder R8–R12 mit individuellen Trefferflächen, Hover und Auswahl. Nicht abgebildete Räume bleiben über die Zugangsliste erreichbar. [Bildabgleich und Pygame-Nachweise](reports/INTERIOR_V2_SCHIFFSMAP_ABNAHME.md).

- **INT-02: Rumpfabhängige Raumfreischaltungen.** — Abgeschlossen · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). R8–R11 öffnen die gestaffelten Zugänge. R12 erlaubt den vollständigen Ausbau. Gekaufte Altstufen bleiben über Schnittansicht oder Zugangsliste erreichbar. Die Freischaltungen verwenden unverändert die zentrale Raumlogik.

- **INT-03: Funktionale Verbindung zwischen Außen- und Innenausbau.** — Technisch umgesetzt · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Der Renderer zeigt die Ausbaustufen an den Raumankern. Der Rang wird direkt aus dem bestehenden Profil übernommen. [Raumprüfung D](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **INT-04: Doppelte Upgrade-Systeme vermeiden.** — Abgeschlossen · [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) · [Raumlogik](fortress_room_system.py). Raumvorschau und Kauf verwenden dieselbe Prüfung. Beschwörung und Expeditionen teilen ihre vorhandenen Funktionen über die Zugänge.

- **INT-05: Individuelle Raumfunktionen ausarbeiten.** — Abgeschlossen · [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md). Hangar, Kommando, Forschung, Fertigung, Reaktor, Verteidigung, Navigation und Mannschaft besitzen funktionale Laufzeitpfade.

- **INT-06: Interior-Kosten und langfristige Progression.** — Manuelle Abnahme ausstehend · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Bestehende Preise bleiben erhalten. Raumzugang und letzte Ausbaustufe sind rumpfabhängig. Das langfristige Gesamtmodell bleibt offen. · [Raumprüfung D](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **INT-07: Innenausbau äußerlich sichtbar machen.** — Grafikproduktion ausstehend · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Die Rangbeleuchtung ist aktiv. Individuelle Fassaden, Hangartore und Antennen fehlen. [Raumprüfung D](reports/ROADMAP_1_REMAINING_ASSETS.md)

- **INT-08: Eigenständige technologische Forschung.** — Technisch umgesetzt · [Konzept](reports/INT_08_FORSCHUNGSZENTRUM_KONZEPT.md) · [Implementierung und Messung](reports/INT_08_09_IMPLEMENTIERUNG.md). Vier Stufen, Forschungszeit, Missionsbeschleunigung und Offline-Fortschritt sind integriert. F08/F11 sind mit den Raumvoraussetzungen aus INT-12/13 verfügbar. Scan-Ränge bleiben erhalten.
  - **Offen · Thermallanze F02:** Im [PvE-Vergleich](reports/INT_08_09_IMPLEMENTIERUNG.md) war sie im Finale bei 6 SP mit 61,09 s gegenüber 46,58 s Standard und bei 36 SP mit 50,97 s gegenüber 33,40 s schwächer. Zielkontakt und der Verlust von Arsenal-Effekten gezielt getrennt prüfen; über Anpassungen anschließend entscheiden.
  - **Offen · Strahlrelais F04/F10:** Die natürlichen [Vergleichsläufe](reports/INT_08_09_IMPLEMENTIERUNG.md) erreichten keine Relais-Schadenstakte. Der gezielte Regressionstest deckt die 60/40-Aufteilung ab. Nutzen mit beweglichen Zielpaaren, Kontaktzeiten und realer Bedienung praktisch validieren.

- **INT-09: Fertigungssystem und herstellbare Technologien.** — Technisch umgesetzt · [Implementierung und Messung](reports/INT_08_09_IMPLEMENTIERUNG.md). Baupläne, Gerätebestand, Umrüstungen und drei Ausrüstungsplätze sind integriert. Reparaturzellen bleiben getrennt. F08/F11 verwenden die Reserve aus INT-12/13.

- **INT-10: Hangar und individuelle Drohnenkonfiguration.** — Technisch umgesetzt · [Konzept und Implementierung](reports/INT_10_HANGAR_KONZEPT.md) · [PvE-Prüfung](artifacts/INT10_HANGAR/vergleich_auswertung.md). Fünf Rumpfstufen, sechs Rollen, freie Platzbelegung, Systemimpulse und Bestandsschutz sind integriert. Manuelle Spielabnahme der vorläufigen Darstellung bleibt möglich.

- **INT-11: Kommandozentrale und aktive taktische Fähigkeiten.** — Technisch umgesetzt · [Konzept und PvE-Prüfung](reports/INT_11_KOMMANDOZENTRALE_KONZEPT.md). Fünf Raumränge, zehn Befehle, Kommandopunkte, Belegung und Kampf-HUD sind integriert. [Messdaten](artifacts/INT11_KOMMANDO/vergleich.csv) und [Nexus-Vergleiche](artifacts/INT11_KOMMANDO/synergien.csv) dokumentieren die automatisierte Prüfung.

- **INT-12: Reaktor- und Energiesystem.** — Technisch umgesetzt · [Konzept](reports/INT_12_13_REAKTOR_VERTEIDIGUNG_KONZEPT.md) · [Implementierung und Messungen](reports/INT_12_13_IMPLEMENTIERUNG.md). Zwei Ränge, Energieverteilung und gemeinsame Reserve für F08/F11 sind integriert.

- **INT-13: Funktionale Verteidigungssysteme.** — Technisch umgesetzt · [Konzept](reports/INT_12_13_REAKTOR_VERTEIDIGUNG_KONZEPT.md) · [Prüfung](reports/INT_12_13_IMPLEMENTIERUNG.md). Drei Ränge bieten begrenzten aktiven Schutz gegen Projektile, Strahlen und Kontakt oder Flächen. Manuelle Spielabnahme bleibt offen.
  - **Offene Balanceprüfung INT-12/13** · Die [automatischen Vergleichsläufe](reports/INT_12_13_IMPLEMENTIERUNG.md) zeigen bei S15/15 nur zwei Seeds je Variante. Ohne Nexus mit Mischflotte sank die Zeit offensiv von 54,10 auf 48,78 s, während die Resthülle von 75,28 auf 71,25 % fiel. Die dynamische Variante kombiniert Transfers und F11; deren Einzelbeiträge bleiben zu trennen.
  - **Offene Schutzabnahme** · Strahlverteiler und Stoßanker verhinderten in den natürlichen Stichproben keinen Schaden. Gezielte Angriffsklassen-Tests belegen die Funktion. Nutzen bei echten Warnzeiten, Auswahl zwischen Systemen und Bedienlast im manuellen Spiel prüfen.
  - **Offene Wirtschaft** · 593.000 Credits und 121 Cores für beide Räume können andere Spätziele verdrängen. Kaufzeitpunkte und Nutzen pro investierter Ressource mit unterschiedlichen regulären Builds prüfen. Preise und Kampfwerte bleiben bis zur Freigabe unverändert.

- **INT-14: Navigation und Expeditionen.** — Abgeschlossen · [Konzept und Prüfung](reports/INT_14_NAVIGATION_KONZEPT.md) · [Routen](expedition_system.py) · [Tests](tests/test_interior_ops.py). Vier Ränge, Aufgaben, sichere Ausfahrt, Fundbuch und persistente Abrechnung sind integriert. Der gemeinsame Kern dient MOD-03.

- **INT-15: Mannschaftsquartiere.** — Abgeschlossen · [Konzept und Prüfung](reports/INT_15_MANNSCHAFTSQUARTIERE_KONZEPT.md) · [Dienstposten](interior_crew.py). Zwei Ränge, reguläres Personal und drei individuell eingesetzte Champion-Offiziere wirken im PvE. Die manuelle Spielabnahme bleibt offen.

- **INT-16: Sichtbare und messbare Auswirkungen des Innenausbaus im Kampf.** — Technisch umgesetzt · [Nachweis oder Bezug](fortress_room_system.py). Raumränge sind sichtbar. Die bestehenden Raummechaniken wirken unabhängig von der Anzeige. [Raumprüfung D](reports/ROADMAP_1_REMAINING_ASSETS.md)

### MOD – Neue Spielmodi

- **MOD-01: Endless-Modus.** — Technisch umgesetzt · [Implementierung und Messungen](reports/MOD_01_IMPLEMENTIERUNG.md) · [Wirtschaftskorrektur](reports/MOD_01_WIRTSCHAFT.md). V4, deterministische Begegnungen, Prüfpunktversorgung, Wiederaufnahme und profilbezogene Abrechnung sind integriert. W1–100 zusammenhängend bei NG+0 geprüft. Manuelle Abnahme ausstehend für Langzeitlauf über W205, Unterbrechung, sichere Ausfahrt und Touch. In höheren NG+-Graden und Druckstufen Dauer, Ausfälle und Erträge messen. Tiefe Einzelproben ersetzen keinen Lauf bis W500/1000. Build-Balance, Limits und mobile Speicheroptimierung siehe MOD-06, MOD-08 und TEC-05/09.

- **MOD-02: Boss Rush.** — Technisch umgesetzt · [Boss Rush](boss_rush.py) · [Entscheidungsvorlage](reports/MOD_02_BOSS_RUSH_KONZEPT.md) · [Regression](tests/test_boss_rush.py). Drei Routen, vier Grade, Siegel, Versorgung, Prüfpunkte, Wiederaufnahme und getrennte Rekorde. Duell Normal im temporären Slot mit drei Siegeln in 133,7 s abgeschlossen. 82 gezielte Tests bestanden. Manuelle Abnahme, Arsenal-Dominanz, K15, Belagerung und Langzeitertrag offen.

- **MOD-03: Expeditionen.** — Technisch umgesetzt · [Gemeinsamer Expeditionskern](expedition_system.py) · [Moduswahl und Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md). Die zentrale Moduswahl und die Schiffsmap öffnen dieselbe Navigation mit Routen, Zielen, Prüfständen und Abrechnung. Weitere Modi bleiben in Vorbereitung.

- **MOD-04: Fortress Defense.** — Technisch umgesetzt · [Fortress Defense](fortress_defense.py) · [Prüfung](tests/test_boss_rush.py). Zwei Standorte ab S3 und S9, je drei Wellen und zwei Grade. Kernintegrität 100, ungeschützte Treffer kosten 8 oder 12. R4 mit Schild 40 Restintegrität in 96,8 s, ohne Schild Durchbruch in Welle 2. R6 100 in 78,3 s. 51 gezielte Tests bestanden.

- **MOD-05: Anomalien mit wechselnden Kampfregeln.** — Technisch umgesetzt · [Anomalien](anomalies.py) · [Prüfung](tests/test_boss_rush.py). Zwei Routen ab S5/S12, je drei Gruppen mit wechselnden Kampfregeln im 8- oder 5-Sekunden-Takt. HUD mit Vorschau. R6 absolvierte Resonanz in 72,7 s mit zwei Anpassungszielen. 97 gezielte Tests bestanden.

- **MOD-06: Individuelle Belohnungen je Spielmodus.** — Technisch umgesetzt · [Abrechnung](mode_series.py) · [Meilensteine](milestone_system.py). 20 automatische Erstprämien, getrennte Budgets pro Modus und Profil. Boss Rush 60.000/12, Fortress Defense 24.000/4, Anomalien 30.000/5 Credits/DC je 24 h. 88 Tests bestanden. Wiederholung nach Slot-Lektüre ohne doppelte Erstbuchung geprüft. Gesamtwirtschaft bleibt Abnahmepunkt.

- **MOD-07: Fortschrittsabhängige Freischaltung der Spielmodi.** — Technisch umgesetzt · [Moduswahl](game_modes.py) · [Prüfung](tests/test_mode_interior_closure.py). Alle fünf Zugänge, Sektorabschlüsse, NG+, Routen- und Gradfolgen geprüft. Ein aktiver Serienlauf pro Slot. 54 gezielte Tests bestanden.

- **MOD-08: Unterschiedliche Nexus-Builds in den Spielmodi sinnvoll einsetzen.** — Technisch umgesetzt · [PvE-Vergleich](reports/MOD_08_BUILDVERGLEICH.md) · [Endless](reports/MOD_01_BUILD_AUSWERTUNG.md). 18 Serien mit sechs Nexus-Richtungen und vollständigem R12-Profil. Taktische Hinweise in der Auswahl. 99 gezielte Tests bestanden. R12-Druck in Verteidigung und Anomalien, 15 Paare, NG+ und manuelle Kontrolle bleiben Aufgaben der Balanceabnahme.

### CHM – Champions und Summons

Technischer Abschluss geprüft mit 65 bestandenen Champion-Tests und der zuvor vollständigen Regression mit 947 bestandenen Tests. Die manuelle Sichtabnahme im bewegten Kampf und auf mobilen Geräten bleibt offen.

- **CHM-01: Gesamtkonzept für Champions und Summons.** — Technisch umgesetzt · [V2-Implementierung](reports/CHAMPION_V2_IMPLEMENTIERUNG.md). Ein Kapitän und vier unterschiedliche Kampf-Champions, einschließlich sicherer Profilmigration.
- **CHM-02: Individuelle Klassen und Fähigkeiten.** — Technisch umgesetzt · [Kampfereignisse](champion_combat_v2.py) für sechs Identitäten mit sternabhängigen Fähigkeiten und Passiven. PvE-Ereignisse sind [geprüft](reports/CHM_V2_PVE_PROBE.json).
- **CHM-03: Erste vollständige Champion-Auswahl.** — Technisch umgesetzt · [Katalog](champions/registry.json) und [Regeln](champion_v2.py). Sechs Identitäten sind spielbar. Die historischen Originale bleiben im Archiv.
- **CHM-04: Champion-Sprites und Animationen.** — Technisch umgesetzt · [Renderer](champion_combat_v2_visuals.py) und [Laufzeitaufnahmen](artifacts/CHM_V2/). Vorhandene Clips steuern Kontakte und Effekte. Die manuelle Sichtabnahme bewegter Kontakte bleibt ausstehend.
- **CHM-05: Aktive und passive Fähigkeiten.** — Technisch umgesetzt · [Kampfregeln](champion_combat_v2.py). Je Champion eine vor dem Kampf gewählte aktive Fähigkeit, Passive ab Stern 1.
- **CHM-06: Nexus-Synergien.** — Technisch umgesetzt · [PvE-Anbindung](pve_system.py), [Vergleichsmessung](reports/CHM_V2_PVE_PROBE.json) und [Regression](tests/test_champion_v2_live.py). Schadensquellen, Schutz und Abklingzeiten bleiben getrennt.
- **CHM-07: Summon- und Championprogression ausbalancieren.** — Technisch umgesetzt · [Modell](reports/CHM_V2_IMPLEMENTATION_MODEL.json) und [Bericht](reports/CHAMPION_V2_IMPLEMENTIERUNG.md). 4/36 Cores, feste 70er-Garantie, einmalige Shard-Meilensteine und gemeinsame EXP.
- **CHM-08: Champion- und Summon-Oberfläche überarbeiten.** — Technisch umgesetzt · [Pygame-Aufnahmen](artifacts/CHM_V2/). Sammlung, Details, Mannschaft, Auswahl, Meilensteine und fünf Kampfaktionen sind angebunden. Manuelle mobile Sichtabnahme bleibt offen.

- **QST-01: Daily Quests überarbeiten.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Tagesrotation mit erreichbaren Zielen und gespeicherter Auswahl

- **QST-02: Weekly Quests überarbeiten.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Wochenziele mit ISO-Wechsel und aktiven Abschüssen

- **QST-03: Meilensteine ausbauen.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Meilensteine aus Profilnachweisen und automatischen Modusprämien

- **QST-04: Masteries und Herausforderungen.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Zehn langfristige Masteries mit eindeutigen Abschlussnachweisen

- **QST-05: Individuelle Sektorziele.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Fünfzehn Sektorziele mit einmaliger Abholung

- **QST-06: Visuelle Fortschrittsdarstellung.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Gemeinsame Abholung mit Rücknahme bei Speicherfehlern und Kartenstatus

- **QST-07: Belohnungen und Ressourcenwirtschaft abstimmen.** — Technisch umgesetzt · [Prüfung](tests/test_qst.py). Modusabschlüsse und begrenzte Questprämien für alle fünf Spielmodi

### END – Endgame

[Gemeinsame Entscheidungsvorlage END-01 bis END-08](reports/END_01_08_KONZEPT.md) · Freigegebene Grundlage. Die Zahlen bleiben vorläufig.

- **END-01: Mittleren Schwierigkeitsgrad entwickeln.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Mittel mit eigenem Profilfortschritt und zwei Routen

- **END-02: Hohen Schwierigkeitsgrad entwickeln.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Hoch mit gebietsweiser Freischaltung und festen Kampfwerten

- **END-03: Schwierigkeitsgrade mit NG+ abstimmen.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Optionales NG+ bis 10 mit getrennten Bestzeiten und gemeinsamer Erstbeute

- **END-04: Zweite Galaxiekarte entwickeln.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Bruchgalaxie mit 30 Missionen und eigenem PvE-Einstieg

- **END-05: Neue Gebiete und Gegner.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Fünf Spezialgegner Gebietsangriffe und vorläufige Darstellung

- **END-06: Endgame-Technologien und Ausrüstung.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). F12 F13 und F14 mit Bauplänen Fertigung und direkten Treffern

- **END-07: Loot-System und Seltenheitsstufen.** — Technisch umgesetzt · [Endgame](reports/END_01_08_KONZEPT.md). Einmalbeute Wiederholungsbudget und wählbare Champion-Shards

- **END-08: Langfristige Schiffsspezialisierung.** — Technisch umgesetzt · [Endgame](reports/END_01_08_IMPLEMENTIERUNG.md). Drei Ausrüstungsoptionen, fünf Präzisionsziele und getrennte Rekorde. Die Hüllengefahr beim Maximalausbau bleibt offen.

### VIS – Optik, Audio und Präsentation

- **VIS-01: Hauptmenü überarbeiten.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Hauptmenü mit vollständig sichtbarer Navigation und direktem Kampagneneinstieg

- **VIS-02: Galaxiekarte überarbeiten.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Beide Galaxiekarten mit lesbaren Zielen, Fortschritt und konsistenten Trefferflächen

- **VIS-03: Sektor- und Missionsauswahl überarbeiten.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Missionsauswahl mit tatsächlichen Begegnungstypen, deutschen Zuständen und skalierbaren Feldern

- **VIS-04: Kampf-HUD verbessern.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Kampf-HUD mit Hüllenquote, Einsatzstatus und platzsparender Bedienung

- **VIS-05: Typografie vereinheitlichen.** — Abgeschlossen · [VIS](reports/VIS_01_09.md). Gemeinsame Schriftrollen für Karten, Missionen und Statusanzeigen

- **VIS-06: Soundeffekte und Musik.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Lautstärke für bestehende Effekte und Sieg-Audio mit gespeicherter Einstellung

- **VIS-07: Animationen und Menüübergänge.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Kurze Menüübergänge ohne Kampfverdunkelung und reduzierte Menüanimationen

- **VIS-08: Tutorial und Spielereinführung.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Überspringbare Einführung für neue Profile mit wiederaufrufbarer Hilfe und Missionsstart

- **VIS-09: Story und Lore.** — Technisch umgesetzt · [VIS](reports/VIS_01_09.md). Sektorberichte und Übergang zur Bruchgalaxie.

- **VIS-10: Musiklizenzen klären.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Herkunft dokumentiert und unbelegte Siegdatei aus dem Wiedergabepfad entfernt

- **VIS-11: Cyberpunk-Soundtrack.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Eigene Cyberpunk-Kompositionen und kontrollierter Streaming-Import

- **VIS-12: CORRIDOR FM implementieren.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). CORRIDOR FM mit eigenem Mixerkanal und begrenztem Audiopuffer

- **VIS-13: Radiosender und Playlists.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Drei Sender mit eigenen Playlists und speicherbarer Senderwahl

- **VIS-14: Freischaltbare Songs und Cover.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Profilbezogene Titel- und Coverfreischaltungen ohne Zusatzwährung

- **VIS-15: Durchgängige Musikwiedergabe zwischen Menüs und Kämpfen.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Durchgängige Wiedergabe über Menü, Kampf, Pause und Sieg

- **VIS-16: Radio-Oberfläche und Musikvisualisierung.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Radio-Oberfläche mit Live-Pegel, Titelwahl und getrennten Lautstärken

- **VIS-17: Dynamische Kampf- und Bossmusik.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Optionale Kampf- und Bossarrangements mit gleitenden Übergängen

- **VIS-18: Optionale Radiomoderation und Lore-Beiträge.** — Technisch umgesetzt · [Audio](reports/VIS_10_18.md). Synthetische Stationsrufe, Lore-Texte und unabhängige Lautstärke. Akustische Abnahme offen.

### TEC – Technik und Optimierung

- **TEC-01: Historische Asset-Referenzen bereinigen.** — Technisch umgesetzt · [Technik](reports/TEC_01_08.md). Projektlokale Assetpfade ohne externe DS4-Rückgriffe

- **TEC-02: Boss-HUD-Namen korrigieren.** — Technisch umgesetzt · [Technik](reports/TEC_01_08.md). Einheitliche Bossnamen für alle 45 Begegnungen und 12 Archetypen

- **TEC-03: Vollständige Versionierung relevanter Laufzeitdateien und Assets.** — Abgeschlossen · [Technik](reports/TEC_01_08.md). GitHub-Stand und 605 Laufzeitdateien inklusive LFS geprüft

- **TEC-04: Roadmap- und Dokumentationsverweise pflegen.** — Technisch umgesetzt · [Technik](reports/TEC_01_08.md). Roadmap-Zählung, Dokumentlinks und Startanleitung konsistent geprüft

- **TEC-05: RAM-Verbrauch optimieren.** — Technisch umgesetzt · [Technik](reports/TEC_01_08.md). Begrenzte Grafikcaches und Audioerzeugung außerhalb des Hauptthreads

- **TEC-06: Startzeit optimieren.** — Technisch umgesetzt · [Technik](reports/TEC_01_08.md). Videodekodierung und Menü-GIF bedarfsgerecht statt vollständiger Vorabladung

- **TEC-07: Android-Kompatibilität.** — Technisch umgesetzt · [Android 0.1.1](reports/TEC_ANDROID_011.md) · [Beta-Prüfliste](reports/TEC_09_10_12_BETA.md). Android-Beta mit direktem APK-Zugriff, privatem Speicher und SDL-Skalierung. Desktop-Prüfung bestanden. Gerätestart offen.

- **TEC-08: Touch-Steuerung.** — Technisch umgesetzt · [Android 0.1.1](reports/TEC_ANDROID_011.md) · [Beta-Prüfliste](reports/TEC_09_10_12_BETA.md). Touch- und Rotationstests unter Desktop-SDL bestanden. Die neue logische Auflösung muss auf dem S22 geprüft werden.

- **TEC-09: Performance auf realen Mobilgeräten.** — Manuelle Abnahme ausstehend · [S22-Test](reports/TEC_ANDROID_S22.md) · [Beta-Prüfliste](reports/TEC_09_10_12_BETA.md). 0.1.7 auf dem S22: S1/1 78,0 FPS im kurzen ungebremsten Lauf, Champion 27,3, Endless 47,9 und Boss Rush 35,7 FPS mit weiter langen Einzelbildern. Der isolierte 30-Minuten-Idle-Lauf sank von 61,3 auf 53,8 FPS (erste/letzte fünf Minuten); schwere Kämpfe bleiben unzureichend. · [Messung A](reports/ROADMAP_1_PERFORMANCE_FINAL.md) · [R2-01 · Vergleich und Geräteabnahme](reports/ROADMAP_2_ETAPPE_01_PERFORMANCE.md)

- **TEC-10: Manuelle Langzeittests.** — Manuelle Abnahme ausstehend · [S22-Test](reports/TEC_ANDROID_S22.md) · [Beta-Prüfliste](reports/TEC_09_10_12_BETA.md). Spieler meldet nach rund 30 Minuten mit 0.1.7 keinen Absturz. Ein separater, isolierter 30-Minuten-Idle-Lauf endete regulär ohne Speicherwachstum; ab Minute 25 fiel die Bildrate. Temperaturverlauf, schwere Kampfszenen und späte Bosstransformation sind nicht ausreichend belegt. · [Messung A](reports/ROADMAP_1_PERFORMANCE_FINAL.md) · [R2-01 · Vergleich und Geräteabnahme](reports/ROADMAP_2_ETAPPE_01_PERFORMANCE.md)

- **TEC-11: Abschließendes Gesamtbalancing.** — Technisch umgesetzt · [Balance und Abnahme](reports/TEC_11_GESAMTBALANCING.md) · [Einzelkämpfe](tools/tec11_compare.py) · [Serien](tools/tec11_series.py). A und C produktiv. Nullpunkt Hoch, optionale Bruchgalaxie-NG+, späte Drohnen und Prüfpunktkompatibilität umgesetzt. Feinabstimmung von Rissstößen, Präzisionsfenstern, Heilung und Flottenrollen in der manuellen Beta-Abnahme unter TEC-10/12. [Frühere Analyse](artifacts/BAL_02_04_05.md).

- **TEC-12: Beta-Vorbereitung.** — Technisch umgesetzt · [S22-Test](reports/TEC_ANDROID_S22.md) · [Beta-Prüfliste](reports/TEC_09_10_12_BETA.md). Signiertes ARM64-Update 0.1.2 auf dem Galaxy S22 installiert. App-ID, Zertifikat, Paketinhalt und Spielstandintegrität bestätigt. Weitere Geräteabnahme unter TEC-09 und TEC-10. Die lokale Testversion 0.1.3 ist [geprüft](reports/ROADMAP_1_TEST_RESULTS.md).

### ONL – Online-Systeme und Veröffentlichung

- **ONL-01: Accounts und Gastprofile.** — Externe Voraussetzung ausstehend · [Lokaler Prototyp](online/README.md) · [Architektur](reports/ONL_01_05_ARCHITEKTUR.md). Gastkonto, lokale Testidentität und drei getrennte Profile. Produktive Anmeldung und Geräteprüfung offen. · [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-02: Cloud-Spielstände.** — Externe Voraussetzung ausstehend · [Lokaler Prototyp](online/README.md) · [Architektur](reports/ONL_01_05_ARCHITEKTUR.md). Versionierte lokale Sicherungen und bytegenaue Wiederherstellung im Test. Produktiver Cloudbetrieb offen. · [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-03: Server- und Datenbankarchitektur.** — Externe Voraussetzung ausstehend · [Lokaler Prototyp](online/README.md) · [Architektur](reports/ONL_01_05_ARCHITEKTUR.md). FastAPI und PostgreSQL mit Migration und isoliertem Testlauf. Produktionsbetrieb und Wiederanlaufprüfung offen. · [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-04: Serverseitige Ressourcenverwaltung.** — Externe Voraussetzung ausstehend · [Nachweis oder Bezug](save_slots.py). Der lokale Server prüft Käufe, Ereignisse und Buchungen. Die Prüfung produktiver Kampfereignisse steht aus. [Architekturvorschlag](reports/ONL_01_05_ARCHITEKTUR.md) [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-05: Synchronisation und Wiederherstellung.** — Externe Voraussetzung ausstehend · [Nachweis oder Bezug](save_slots.py). Schreibrecht, Konfliktbehandlung und Wiederherstellung derselben Revision sind lokal getestet. Der Spielclient braucht noch die Synchronisation. [Architekturvorschlag](reports/ONL_01_05_ARCHITEKTUR.md) [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-06: PvP.** — Offen · [Nachweis oder Bezug](combat_test_arena.py). Der lokale Duelltest prüft verdeckte Züge und Wertung. PvP im Spiel bleibt offen. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-07: Gilden und gemeinsame Herausforderungen.** — Offen · [Nachweis oder Bezug](README.md). Gildeneinladungen und eine gemeinsame Aufgabe mit bestätigten Ereignissen sind lokal geprüft. Die Anbindung an Spielereignisse fehlt. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-08: Monetarisierung ohne Pay-to-Win.** — Externe Voraussetzung ausstehend · [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Kosmetische Testberechtigungen sind vorbereitet. Zahlungen und Store-Validierung brauchen eine Freigabe. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-09: Datenschutz und rechtliche Anforderungen.** — Externe Voraussetzung ausstehend · [Nachweis oder Bezug](README.md). Lokaler Datenexport und bestätigte Löschung sind geprüft. Rechtliche Prüfung und Aufbewahrungskonzept fehlen. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-10: Geschlossene Beta.** — Externe Voraussetzung ausstehend · [Nachweis oder Bezug](README.md). Eine lokale Zugangsliste schützt Sozialfunktionen. Für die geschlossene Beta fehlen Infrastruktur und Teilnehmer. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

- **ONL-11: Veröffentlichung im Play Store.** — Externe Voraussetzung ausstehend · [Nachweis oder Bezug](README.md). Eine lokale Android-Beta ist vorbereitet. Die Store-Freigabe steht aus. [Lokale Dienste E](reports/ROADMAP_1_ONLINE_REQUIREMENTS.md)

## Entwicklungsregeln

- Bestehende Aufgabenkennungen niemals löschen, umnummerieren oder inhaltlich umdeuten.
- Neue Aufgaben ausschließlich mit neuen Kennungen ergänzen.
- Nach jedem Entwicklungsauftrag den tatsächlichen Status der betroffenen Aufgaben aktualisieren.
- Abgeschlossene Aufgaben mit konkreten Nachweisen verknüpfen.
- Zurückgestellte Aufgaben einschließlich ihrer Restprobleme erhalten.
- Aktuellen und nächsten Entwicklungsschritt eindeutig benennen.

