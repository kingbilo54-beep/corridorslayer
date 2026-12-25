# CORRIDOR SLAYER – Master-Roadmap V1.0

Diese Datei ist die zentrale, verbindliche Entwicklungsroadmap. Die bisherige [Roadmap](ROADMAP.md) bleibt als historisches Dokument erhalten.

## Aktueller und nächster Entwicklungsschritt

**MOD-03 und Interior** sind über die gemeinsame Moduswahl und die vorhandenen Räume integriert. Die [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) dokumentiert die acht funktionalen Räume und ihre verbleibenden Aufgaben. Die [zweite Roadmap](ROADMAP_2_BACKLOG.md) sammelt zurückgestellte Darstellungs- und Bedienungswünsche.

Das [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md) enthält die beschlossenen Anforderungen an unbegrenzte Schwierigkeit, Erstabschluss-Juwelen und sichere Belohnungen. Die früheren [PvE-Proben](reports/MOD_01_PROBEMESSUNG.csv) beziehen sich auf den begrenzten Vorentwurf. Die Umsetzung von **MOD-01** steht aus. Die sichtbaren Außenmodule nach **INT-03, INT-07 und INT-16** sowie die abschließende Gesamtbalance bleiben zurückgestellt. MOD-02/04/05 bleiben offen.

## Status und Zählung

Die Liste enthält 120 Aufgaben. Die Zählung basiert auf den Statusangaben der verbindlichen Einträge.

| Status | Anzahl |
| --- | ---: |
| Offen | 38 |
| Analysiert | 6 |
| Teilweise umgesetzt | 35 |
| Prüfung ausstehend | 4 |
| Abgeschlossen | 18 |
| Umgesetzt | 5 |
| Funktional akzeptiert | 2 |
| Im freigegebenen Umfang umgesetzt | 2 |
| Technisch abgeschlossen | 1 |
| Zurückgestellt | 9 |
| **Gesamt** | **120** |

**Bewertung** Abgeschlossen setzt einen konkreten Nachweis für den genannten Umfang voraus. Teilweise umgesetzt kennzeichnet vorhandene Teile mit offenen Anforderungen. Prüfung ausstehend kennzeichnet vorhandene Ansätze ohne ausreichende Abnahme. Analysiert bezeichnet eine vorliegende Untersuchung mit offenen Entscheidungen. Offen kennzeichnet fehlende Umsetzung oder fehlenden Nachweis. Die Statusbezeichnungen werden wie in den jeweiligen Einträgen gezählt.

Die [Testprotokolle der Wirtschaftsetappe](artifacts/BAL0608_implementation_tests.log) dokumentieren 674 bestandene Tests. Der frühere [SHP-07-Lauf](artifacts/SHP07_FINAL/suite/suite_summary.json) umfasste 707 Tests. Die aktuelle Suite bestand mit 852 Tests. Die [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) beschreibt den Lauf für MOD-03 und Interior.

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

- **BOS-01: Neue Boss-Sprites vollständig bereitstellen.** — Zurückgestellt · [Nachweis oder Bezug](boss_v3_art.py). Zwölf V3-Manifeste mit Körperclips vorhanden. Kurze Angriffs- und Trefferfolgen bleiben laut Sichtbericht teilweise knapp. Weitere Bossgrafik-Arbeit ist vorläufig zurückgestellt.

- **BOS-02: Beide Bossformen vollständig ausarbeiten.** — Zurückgestellt · [Nachweis oder Bezug](tests/test_boss_v3_transform_poses.py). Beide Formen und Transformation sind registriert und getestet. Weitere Zwischenposen und manuelle Sichtprüfung bleiben offen. Weitere Ausarbeitung ist vorläufig zurückgestellt.

- **BOS-03: Ausrichtung und Anatomie vereinheitlichen.** — Zurückgestellt · [Nachweis oder Bezug](tests/test_boss_animation_priorities.py). Formgerechte Auswahl und Fallbacks sind getestet. Anatomische Qualität bleibt eine Sichtprüfung. Weitere anatomische Überarbeitung ist vorläufig zurückgestellt.

- **BOS-04: Konstante Sprite-Größe über alle Animationszustände.** — Prüfung ausstehend · [Nachweis oder Bezug](tests/test_boss_v3_art.py). Gemeinsame Zeichenfläche und Formauswahl sind für alle registrierten Bosse geprüft. Der Spieler meldet sichtbare Größenänderungen bei Angriffen. Der Mangel muss im Kampf reproduziert und vermessen werden. Die Korrektur bleibt vorläufig zurückgestellt.

- **BOS-05: Ankerpunkte und Frame-Abmessungen korrigieren.** — Abgeschlossen · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Gemeinsame Körperanker und Frame-Abmessungen wurden im Renderer geprüft.

- **BOS-06: Flüssige Animationswiedergabe.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_boss_v3_motion.py). Vorwärts laufende Zyklen und unabhängige Animationsuhren sind durch Regressionstests und Vorschauen belegt.

- **BOS-07: Bewegung und Laufanimationen synchronisieren.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_boss_v3_motion.py). Wegabhängige Bodenzyklen und Stillstand sind für beide Formen getestet.

- **BOS-08: Flug- und Schwebeanimationen verbessern.** — Abgeschlossen · [Nachweis oder Bezug](boss_v3_motion.py). Flügel- und Schwebeprofile mit eigenem Zeitverlauf sind implementiert und getestet.

- **BOS-09: Angriffsanimationen visuell korrekt darstellen.** — Zurückgestellt · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Angriffsauswahl und Kontaktfenster sind geprüft. Einige Angriffsfolgen besitzen weiterhin wenige Posen. Weitere Angriffsposen und visuelle Korrekturen bleiben vorläufig zurückgestellt.

- **BOS-10: Alle Bosse im tatsächlichen Spiel validieren.** — Zurückgestellt · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Pygame-Vorschauen liegen vor. Der Bericht hält die manuelle Kampfprüfung offen. Die weitere visuelle Kampfprüfung bleibt vorläufig zurückgestellt.

- **BOS-11: Spire Walker G1/G2 überprüfen und korrigieren.** — Zurückgestellt · [Nachweis oder Bezug](tests/test_spire_walker_boss.py). Generatoren und Spire-Kampfzustände sind getestet. Eine gesonderte G1/G2-Abnahme ist nicht dokumentiert. Die gesonderte G1/G2-Prüfung bleibt vorläufig zurückgestellt.

### BAL – Balancing und Wirtschaft

- **BAL-01: Ursachen der One-Shot-Bosskämpfe untersuchen.** — Analysiert · [Nachweis oder Bezug](artifacts/BAL_02_04_05.md). Rückkehr mit R12 besiegt frühe Bosse schnell. Der Bericht belegt die Rolle der Ausrüstung.

- **BAL-02: Zu geringen Gegnerschaden untersuchen.** — Zurückgestellt · [Nachweis oder Bezug](artifacts/BAL_02_04_05.md). Schadenspakete und Hüllenverlust wurden für repräsentative Bosse mit und ohne Schild verglichen. Weitere Balanceentscheidungen bleiben offen. Endgültige Balanceentscheidungen und die vorgesehene spätere Verstärkung folgen nach Champions, Interior, Forschung und Fertigung.

- **BAL-03: Chronologische Bossfreischaltung.** — Abgeschlossen · [Nachweis oder Bezug](artifacts/BAL03_BOSSCHRONOLOGIE.md). Einführungen, 45 Plätze, NG+ und Elitepfade wurden mit Regressionen geprüft.

- **BAL-04: Schadenszahlen und numerische Progression.** — Zurückgestellt · [Nachweis oder Bezug](artifacts/BAL_02_04_05.md). Rohschaden, Panzerung, DPS und reale Schadenspakete sind verglichen. Der Bericht trennt Zahlen und Spielstärke. Die bisherigen Messungen bleiben erhalten. Die endgültige numerische Abstimmung folgt nach den weiteren Systemen.

- **BAL-05: HP-Entwicklung aller zwölf Rumpfstufen.** — Analysiert · [Nachweis oder Bezug](hull_progression.py). Zwölf Rümpfe und Grenznutzen sind berechnet. Einzelne Bonusvorschläge des älteren Berichts sind keine Freigabe.

- **BAL-06: Upgrade-Kosten und Einnahmen abstimmen.** — Abgeschlossen · [Bisherige Umsetzung](reports/BAL_06_08_UMSETZUNG.md). [Aktuelle Kostenprüfung](reports/SPIELSTANDVERSIONEN_UND_UPGRADE_OEKONOMIE.md) enthält alle Modulpreise und Pflichtpfade. Weitere Preisänderungen bedürfen der Freigabe.

- **BAL-07: Aktives und passives Einkommen abstimmen.** — Analysiert · [Aktuelle Wirtschaftsprüfung](reports/SPIELSTANDVERSIONEN_UND_UPGRADE_OEKONOMIE.md). Fünf Kaufstrategien, Idle und zusätzliche Ressourcenquellen sind verglichen. Eine neue Gesamtkurve ist nicht freigegeben.

- **BAL-08: Fortschrittsdauer und frühe Rumpfprogression.** — Teilweise umgesetzt · [Aktuelle Vergleichsläufe und Vorschlag](reports/SPIELSTANDVERSIONEN_UND_UPGRADE_OEKONOMIE.md). Frühe Kaufserien bleiben schnell. Eine gezielte Anpassung steht zur Entscheidung aus.

- **BAL-09: Kampagnenabschluss mit Rumpfstufe 8–10.** — Teilweise umgesetzt · [Nachweis oder Bezug](reports/BAL_06_08_UMSETZUNG.md). R8 wurde bei 30 Hz einmal und bei 10 Hz mit drei Seeds erreicht. Die Modellgrenzen und Wiederholungen bleiben relevant.

- **BAL-10: NG+-Finale-Skalierung korrigieren.** — Prüfung ausstehend · [Nachweis oder Bezug](boss_progression.py). Feste NG+-Kurven und Referenzen sind vorhanden. Eine eigene Abnahme der Finalskalierung über mehrere NG+-Grade fehlt im vorliegenden Bericht.

- **BAL-11: Vollständige Zweiphasensimulation.** — Teilweise umgesetzt · [Nachweis oder Bezug](artifacts/BAL_02_04_05.md). Die dokumentierten PvE-Läufe erfassen beide Formen, Transformation und Niederlagen. Eine vollständige Abnahme aller Begegnungen und Phasen steht aus.

- **BAL-12: Aktive Kampfmechaniken erweitern.** — Teilweise umgesetzt · [Nachweis oder Bezug](tests/test_tactical_combat.py). Individuelle Angriffe, EMP und Bosszustände bestehen. Umfang und Ziel der zusätzlichen aktiven Mechaniken sind nicht abschließend belegt.

- **BAL-13: Balancing anhand regulärer Spielstände.** — Teilweise umgesetzt · [Nachweis oder Bezug](tools/audit_saved_campaign_progression.py). Ein Werkzeug prüft isolierte Slot-Kopien. Eine vollständige Auswertung realer Builds ist nicht für alle Begegnungen belegt.

- **BAL-14: Nexus-Synergien unter Erhalt des bestehenden Konzepts.** — Prüfung ausstehend · [Nachweis oder Bezug](tests/test_stage10_comparison.py). Nexus-Synergien sind im Spiel vorhanden. Vergleichswerkzeuge decken frühe Builds ab. Eine vollständige Balanceabnahme fehlt.

### SHP – Modulare Schiffskonstruktion

- **SHP-01: Einheitlichen Konstruktionsstandard definieren.** — Abgeschlossen · [Nachweis oder Bezug](reports/SHP_01_SCHIFFSKONSTRUKTION.md). Standard, Ebenenschema und geprüfter Assetbestand sind dokumentiert. Die verbindliche Ergänzung enthält Rumpfgrenzen, Wahlvoraussetzungen, Grafikbudget und Bestandskompatibilität. [Kompatibilitätskonzept](reports/SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md) Die Matrix und Wahlbedingungen werden in der Werft durchgesetzt. [Kaufregeln und Prüfung](reports/SHP_KAUFREGELN_IMPLEMENTIERUNG.md)

- **SHP-02: Zwölf modulare Grundrümpfe mit integrierten Modulaufnahmen produzieren.** — Abgeschlossen · [Produktionsbericht](reports/SHP_02_MODULARE_RUMPFGRAFIKEN.md). Zwölf Rümpfe mit 36 getrennten RGBA-Ebenen, Metadaten und Montagevorschauen liegen vor. Die Geometrieprüfung umfasst 973 zulässige Paare und 2.700 Paare einschließlich Altprofilen. Der produktive Renderer bleibt unverändert.

- **SHP-03: Kanonen konstruktiv integrieren.** — Abgeschlossen · [Produktionsbericht](reports/SHP_03_MODULARE_KANONEN.md). Fünf Motive in zwei Ansichten, Feuer- und Effektdateien sowie zwölf Vorderkanten liegen separat vor. 92 zulässige und 88 Altprofil-Platzierungen wurden geprüft. Die produktive Umstellung bleibt SHP-05/06 vorbehalten.

- **SHP-04: Antriebe konstruktiv integrieren.** — Funktional akzeptiert · [Finalisierung](reports/SHP_04_05_FINALISIERUNG.md). V2-Gehäuse und Energieebenen sind integriert. Optische Feinarbeit an Lichtwirkung und Übergängen bleibt zurückgestellt.

- **SHP-05: Mehrschichtigen Schiffsrenderer implementieren.** — Funktional akzeptiert · [Finalisierung](reports/SHP_04_05_FINALISIERUNG.md). Gemeinsame Komposition in Kampf, Idle, Testarena und Werft. Optische Feinabstimmung der Überdeckungen bleibt zurückgestellt.

- **SHP-06: Rückstoß, Mündungsfeuer und Waffeneffekte.** — Technisch abgeschlossen · [Laufzeitprüfung](reports/SHP_06_WAFFENEFFEKTE.md). Modulare Effektfamilien, synchronisierte Laufbewegung und Mündungsanker sind im Kampfrenderer und in Regressionstests geprüft.

- **SHP-07: Werftdarstellung überarbeiten.** — Abgeschlossen · [Werftabschluss](reports/SHP_07_WERFTABSCHLUSS.md), [Regressionstests](tests/test_shp07_shipyard.py). Aktuelle und nächste Außenansicht, Werte, Kosten und Voraussetzungen sind geprüft. 707 Tests bestanden, Laufzeitansichten für zwölf Rümpfe gesichtet. Manuelle Touchprüfung bleibt offen.

### INT – Interior V2

- **INT-01: Interaktive Schnittansicht des Schiffes.** — Abgeschlossen · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Die Schiffsmap nutzt die fünf Schnittbilder R8–R12 mit individuellen Trefferflächen, Hover und Auswahl. Nicht abgebildete Räume bleiben über die Zugangsliste erreichbar. [Bildabgleich und Pygame-Nachweise](reports/INTERIOR_V2_SCHIFFSMAP_ABNAHME.md).

- **INT-02: Rumpfabhängige Raumfreischaltungen.** — Abgeschlossen · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). R8–R11 öffnen die gestaffelten Zugänge. R12 erlaubt den vollständigen Ausbau. Gekaufte Altstufen bleiben über Schnittansicht oder Zugangsliste erreichbar. Die Freischaltungen verwenden unverändert die zentrale Raumlogik.

- **INT-03: Funktionale Verbindung zwischen Außen- und Innenausbau.** — Teilweise umgesetzt · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Raumanker sind im modularen Renderer verfügbar. Sichtbare Außenüberlagerungen und ihre Ausbauzustände fehlen.

- **INT-04: Doppelte Upgrade-Systeme vermeiden.** — Abgeschlossen · [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md) · [Raumlogik](fortress_room_system.py). Raumvorschau und Kauf verwenden dieselbe Prüfung. Beschwörung und Expeditionen teilen ihre vorhandenen Funktionen über die Zugänge.

- **INT-05: Individuelle Raumfunktionen ausarbeiten.** — Abgeschlossen · [Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md). Hangar, Kommando, Forschung, Fertigung, Reaktor, Verteidigung, Navigation und Mannschaft besitzen funktionale Laufzeitpfade.

- **INT-06: Interior-Kosten und langfristige Progression.** — Teilweise umgesetzt · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Bestehende Preise bleiben erhalten. Raumzugang und letzte Ausbaustufe sind rumpfabhängig. Das langfristige Gesamtmodell bleibt offen.

- **INT-07: Innenausbau äußerlich sichtbar machen.** — Teilweise umgesetzt · [Interior V2](reports/INTERIOR_V2_ARCHITEKTUR.md). Reservierte Außenanker sind über den modularen Renderer abrufbar. Sichtbare Überlagerungen bleiben ausstehend.

- **INT-08: Eigenständige technologische Forschung.** — Im freigegebenen Umfang umgesetzt · [Konzept](reports/INT_08_FORSCHUNGSZENTRUM_KONZEPT.md) · [Implementierung und Messung](reports/INT_08_09_IMPLEMENTIERUNG.md). Vier Stufen, Forschungszeit, Missionsbeschleunigung und Offline-Fortschritt sind integriert. F08/F11 sind mit den Raumvoraussetzungen aus INT-12/13 verfügbar. Scan-Ränge bleiben erhalten.
  - **Offen · Thermallanze F02:** Im [PvE-Vergleich](reports/INT_08_09_IMPLEMENTIERUNG.md) war sie im Finale bei 6 SP mit 61,09 s gegenüber 46,58 s Standard und bei 36 SP mit 50,97 s gegenüber 33,40 s schwächer. Zielkontakt und der Verlust von Arsenal-Effekten gezielt getrennt prüfen; über Anpassungen anschließend entscheiden.
  - **Offen · Strahlrelais F04/F10:** Die natürlichen [Vergleichsläufe](reports/INT_08_09_IMPLEMENTIERUNG.md) erreichten keine Relais-Schadenstakte. Der gezielte Regressionstest deckt die 60/40-Aufteilung ab. Nutzen mit beweglichen Zielpaaren, Kontaktzeiten und realer Bedienung praktisch validieren.

- **INT-09: Fertigungssystem und herstellbare Technologien.** — Im freigegebenen Umfang umgesetzt · [Implementierung und Messung](reports/INT_08_09_IMPLEMENTIERUNG.md). Baupläne, Gerätebestand, Umrüstungen und drei Ausrüstungsplätze sind integriert. Reparaturzellen bleiben getrennt. F08/F11 verwenden die Reserve aus INT-12/13.

- **INT-10: Hangar und individuelle Drohnenkonfiguration.** — Umgesetzt · [Konzept und Implementierung](reports/INT_10_HANGAR_KONZEPT.md) · [PvE-Prüfung](artifacts/INT10_HANGAR/vergleich_auswertung.md). Fünf Rumpfstufen, sechs Rollen, freie Platzbelegung, Systemimpulse und Bestandsschutz sind integriert. Manuelle Spielabnahme der vorläufigen Darstellung bleibt möglich.

- **INT-11: Kommandozentrale und aktive taktische Fähigkeiten.** — Umgesetzt · [Konzept und PvE-Prüfung](reports/INT_11_KOMMANDOZENTRALE_KONZEPT.md). Fünf Raumränge, zehn Befehle, Kommandopunkte, Belegung und Kampf-HUD sind integriert. [Messdaten](artifacts/INT11_KOMMANDO/vergleich.csv) und [Nexus-Vergleiche](artifacts/INT11_KOMMANDO/synergien.csv) dokumentieren die automatisierte Prüfung.

- **INT-12: Reaktor- und Energiesystem.** — Umgesetzt · [Konzept](reports/INT_12_13_REAKTOR_VERTEIDIGUNG_KONZEPT.md) · [Implementierung und Messungen](reports/INT_12_13_IMPLEMENTIERUNG.md). Zwei Ränge, Energieverteilung und gemeinsame Reserve für F08/F11 sind integriert.

- **INT-13: Funktionale Verteidigungssysteme.** — Umgesetzt · [Konzept](reports/INT_12_13_REAKTOR_VERTEIDIGUNG_KONZEPT.md) · [Prüfung](reports/INT_12_13_IMPLEMENTIERUNG.md). Drei Ränge bieten begrenzten aktiven Schutz gegen Projektile, Strahlen und Kontakt oder Flächen. Manuelle Spielabnahme bleibt offen.
  - **Offene Balanceprüfung INT-12/13** · Die [automatischen Vergleichsläufe](reports/INT_12_13_IMPLEMENTIERUNG.md) zeigen bei S15/15 nur zwei Seeds je Variante. Ohne Nexus mit Mischflotte sank die Zeit offensiv von 54,10 auf 48,78 s, während die Resthülle von 75,28 auf 71,25 % fiel. Die dynamische Variante kombiniert Transfers und F11; deren Einzelbeiträge bleiben zu trennen.
  - **Offene Schutzabnahme** · Strahlverteiler und Stoßanker verhinderten in den natürlichen Stichproben keinen Schaden. Gezielte Angriffsklassen-Tests belegen die Funktion. Nutzen bei echten Warnzeiten, Auswahl zwischen Systemen und Bedienlast im manuellen Spiel prüfen.
  - **Offene Wirtschaft** · 593.000 Credits und 121 Cores für beide Räume können andere Spätziele verdrängen. Kaufzeitpunkte und Nutzen pro investierter Ressource mit unterschiedlichen regulären Builds prüfen. Preise und Kampfwerte bleiben bis zur Freigabe unverändert.

- **INT-14: Navigation und Expeditionen.** — Abgeschlossen · [Konzept und Prüfung](reports/INT_14_NAVIGATION_KONZEPT.md) · [Routen](expedition_system.py) · [Tests](tests/test_interior_ops.py). Vier Ränge, Aufgaben, sichere Ausfahrt, Fundbuch und persistente Abrechnung sind integriert. Der gemeinsame Kern dient MOD-03.

- **INT-15: Mannschaftsquartiere.** — Abgeschlossen · [Konzept und Prüfung](reports/INT_15_MANNSCHAFTSQUARTIERE_KONZEPT.md) · [Dienstposten](interior_crew.py). Zwei Ränge, reguläres Personal und drei individuell eingesetzte Champion-Offiziere wirken im PvE. Die manuelle Spielabnahme bleibt offen.

- **INT-16: Sichtbare und messbare Auswirkungen des Innenausbaus im Kampf.** — Teilweise umgesetzt · [Nachweis oder Bezug](fortress_room_system.py). Scan und Reparaturzellen wirken im Spiel. Sichtbare Außenänderungen durch den Innenausbau fehlen.

### MOD – Neue Spielmodi

- **MOD-01: Endless-Modus.** — Analysiert · [Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Schwierigkeit ohne endgültige Obergrenze, taktischer Druck, außergewöhnliche W1000-Leistung, einmalige Juwelen je Welle, Herausforderungen, Versorgung, Logistik, sichere Abrechnung und getrennte Rekorde sind vorgesehen. Die frühere begrenzte Variante ist nur historische Messbasis. Faktoren und Mengen bleiben offen; Umsetzung und vollständige Läufe stehen aus.

- **MOD-02: Boss Rush.** — Offen · [Nachweis oder Bezug](combat_test_arena.py). Die Testarena bietet Bossprüfungen. Ein regulärer Boss-Rush-Modus ist nicht nachgewiesen.

- **MOD-03: Expeditionen.** — Umgesetzt · [Gemeinsamer Expeditionskern](expedition_system.py) · [Moduswahl und Abschlussprüfung](reports/MOD03_INTERIOR_ABSCHLUSS.md). Die zentrale Moduswahl und die Schiffsmap öffnen dieselbe Navigation mit Routen, Zielen, Prüfständen und Abrechnung. Weitere Modi bleiben in Vorbereitung.

- **MOD-04: Fortress Defense.** — Offen · [Nachweis oder Bezug](fortress_interior.py). Verteidigungsraum ist vorhanden. Ein eigener Fortress-Defense-Modus fehlt.

- **MOD-05: Anomalien mit wechselnden Kampfregeln.** — Offen · [Nachweis oder Bezug](combat_test_arena.py). Kein Anomaliemodus mit wechselnden Regeln nachgewiesen.

- **MOD-06: Individuelle Belohnungen je Spielmodus.** — Offen · [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Erstabschlüsse, wiederholbare Credits, Etappen- und Bossbelohnungen sowie besondere Meilensteine getrennt abrechnen. Gemeinsame persistente Belege verhindern Mehrfachauszahlungen über Varianten und Neustarts. Mengen und Wahrscheinlichkeiten bleiben offen.

- **MOD-07: Fortschrittsabhängige Freischaltung der Spielmodi.** — Offen · [Nachweis oder Bezug](upgrade_unlocks.py). Kampagnen- und Werftfreischaltungen bestehen. Die geplanten Spielmodi haben keine eigenen Freischaltungen.

- **MOD-08: Unterschiedliche Nexus-Builds in den Spielmodi sinnvoll einsetzen.** — Offen · [Nachweis oder Bezug](tests/test_nexus_fullscreen.py). Nexus-Builds existieren. Ein Vergleich in den geplanten neuen Modi fehlt.

### CHM – Champions und Summons

- **CHM-01: Gesamtkonzept für Champions und Summons.** — Teilweise umgesetzt · [Asset-Bestandsaufnahme](reports/CHAMPION_ASSET_VORBEREITUNG.md). Registry und Beschwörung sind dokumentiert. Die spätere Rolle der Champions in Kampagne, Statuswerten und weiteren Systemen bleibt eine offene Konzeptentscheidung.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Für alle bestehenden und künftigen Champions gilt das freigegebene Lyra-Masterbild als Stilreferenz. Erst nach visueller Freigabe des jeweiligen Masterbilds beginnt die vollständige Produktion.

- **CHM-02: Individuelle Klassen und Fähigkeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](champions/registry.json). Drei Champions besitzen unterschiedliche Werte und Fähigkeiten. Ein vollständiger Klassenkatalog ist nicht belegt.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Für jede Fähigkeit die passende Sequenz planen. Support zeigt Aktivierung, Übertragung und Wirkung am Spielerschiff. Offensive zeigt Vorbereitung, Aufstieg, Luftangriff, Projektil oder Direktwirkung, Einschlag und Rückkehr mit Landung.

- **CHM-03: Erste vollständige Champion-Auswahl.** — Teilweise umgesetzt · [Registry und Asset-Bestand](reports/CHAMPION_ASSET_VORBEREITUNG.md). Ingenieur, Lyra und Nova sind registriert. Kuroi, Luna und Solaris liegen als unregistrierte Bildentwürfe vor. Die Zielgröße einer vollständigen Auswahl bleibt offen.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Ingenieur, Lyra und Nova nach den individuellen Produktionsplänen prüfen. Stilgerechte, freigegebene Masterbilder und Porträts erhalten. Dieselbe Abnahme gilt für jede spätere Erweiterung.

- **CHM-04: Champion-Sprites und Animationen.** — Teilweise umgesetzt · [Produktionsvorgaben](reports/CHAMPION_ASSET_VORBEREITUNG.md). Drei getrennte Manifeste und eine Validierung bereiten die spätere Produktion vor. Vollständige freigestellte Figuren und individuelle Animationssheets sind noch nicht abgenommen.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Richtwerte nach Sichtprüfung anpassbar. Idle 32 Frames bei 12 FPS, Aktivierung und Luftangriff je 32, Aufstieg, Landung, Projektile, Übertragung und Fähigkeitseffekte je 24, Beschwörung 48 bei jeweils 16 FPS. Separate PNG-Sheets, GIFs und Metadaten abnehmen. Pro Ganzkörperframe mindestens 10 % transparenter Rand auf jeder Seite.

- **CHM-05: Aktive und passive Fähigkeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](summon_system.py). Aktive Fähigkeiten und passive Sammlungsboni bestehen. Die Abdeckung aller geplanten Champion-Rollen fehlt. Die künftige Rolle aktiver und passiver Champion-Fähigkeiten wird gesondert entschieden.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Die Animation folgt dem tatsächlichen Fähigkeitsereignis. Feld-Reparatur, Ziel-Overlay und Plasmastoß getrennt abnehmen. Visuelle Phasen dürfen weder Wirkung noch Timing der Mechanik verändern.

- **CHM-06: Nexus-Synergien.** — Teilweise umgesetzt · [Nachweis oder Bezug](tests/test_commander_v2.py). Nexus und Champion-Boni werden berücksichtigt. Eine vollständige Synergieabnahme fehlt. Die spätere Verbindung von Champions mit Nexus und weiteren Systemen bleibt konzeptionell offen.

- **CHM-07: Summon- und Championprogression ausbalancieren.** — Analysiert · [Nachweis oder Bezug](tests/test_stage10_comparison.py). Vergleichswerkzeuge decken Skillbäume ab. Eine eigenständige vollständige Summon-Balance ist nicht dokumentiert.

- **CHM-08: Champion- und Summon-Oberfläche überarbeiten.** — Teilweise umgesetzt · [Pygame-Prüfung und Rendererbedarf](reports/CHAMPION_ASSET_VORBEREITUNG.md). Beschwörung, Sammlung und Auswahl wurden mit vorhandenen Bildern gerendert geprüft. Die Anbindung der künftigen Animationspakete und die visuelle Endabnahme stehen aus.
  - [Produktionsstandard](reports/CHAMPION_ASSET_VORBEREITUNG.md#produktionsvorgaben) · Porträt und Silhouette in Zielgröße prüfen, individuelle Beschwörung in Normalgeschwindigkeit abnehmen. Sheets nur bei Bedarf laden, Animationscaches begrenzen und bestehende Fallbacks erhalten.

### QST – Quests und Langzeitmotivation

- **QST-01: Daily Quests überarbeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](quest_system.py). Tagesrotation und Fortschritt sind implementiert. Die geforderte Überarbeitung ist nicht separat abgenommen.

- **QST-02: Weekly Quests überarbeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](quest_system.py). Wochenrotation und Fortschritt sind implementiert. Die geforderte Überarbeitung ist nicht separat abgenommen.

- **QST-03: Meilensteine ausbauen.** — Teilweise umgesetzt · [Bestehende Meilensteine](milestone_system.py) · [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Einmalige Belohnungen bestehen. Geplant sind Kategorien für Kampagne, Endless, Schiffsausbau, Champions, Spielmodi und Langzeitziele sowie scrollbare Einträge mit Fortschritt, Belohnungen und Abholung. Die eigenständige Oberfläche erhält keinen gewöhnlichen Hauptmenühintergrund. Juwelen sind auch als reguläre Meilensteinbelohnung vorgesehen.

- **QST-04: Masteries und Herausforderungen.** — Offen · [Nachweis oder Bezug](milestone_system.py). Meilensteine sind vorhanden. Ein separates Mastery- und Herausforderungssystem ist nicht nachgewiesen.

- **QST-05: Individuelle Sektorziele.** — Offen · [Nachweis oder Bezug](quest_system.py). Allgemeine Aufgabenmetriken existieren. Eigene Sektorziele sind nicht nachgewiesen.

- **QST-06: Visuelle Fortschrittsdarstellung.** — Teilweise umgesetzt · [Nachweis oder Bezug](quest_system.py). Fortschritt und Abholzustände werden geführt. Eine vollständige visuelle Abnahme fehlt.

- **QST-07: Belohnungen und Ressourcenwirtschaft abstimmen.** — Analysiert · [Nachweis oder Bezug](reports/BAL_06_08_UMSETZUNG.md). Quests und Meilensteine wurden in der Wirtschaftssimulation berücksichtigt. Weitere Belohnungsabstimmung bleibt offen.

### END – Endgame

- **END-01: Mittleren Schwierigkeitsgrad entwickeln.** — Offen · [Nachweis oder Bezug](campaign_system.py). Keine separate mittlere Schwierigkeitsstufe nachgewiesen.

- **END-02: Hohen Schwierigkeitsgrad entwickeln.** — Offen · [Nachweis oder Bezug](campaign_system.py). Keine separate hohe Schwierigkeitsstufe nachgewiesen.

- **END-03: Schwierigkeitsgrade mit NG+ abstimmen.** — Teilweise umgesetzt · [Nachweis oder Bezug](boss_progression.py). NG+ besitzt feste Skalierungsregeln. Die Verbindung zu zusätzlichen Schwierigkeitsgraden fehlt.

- **END-04: Zweite Galaxiekarte entwickeln.** — Offen · [Nachweis oder Bezug](campaign_system.py). Die vorhandene Karte enthält die erste Kampagne. Eine zweite Galaxiekarte ist nicht belegt.

- **END-05: Neue Gebiete und Gegner.** — Offen · [Nachweis oder Bezug](campaign_system.py). 15 vorhandene Sektoren sind belegt. Neue Endgame-Gebiete und deren Gegner fehlen.

- **END-06: Endgame-Technologien und Ausrüstung.** — Offen · [Nachweis oder Bezug](upgrade_unlocks.py). Werftmodule sind vorhanden. Separate Endgame-Technologien sind nicht nachgewiesen.

- **END-07: Loot-System und Seltenheitsstufen.** — Offen · [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Seltenheiten bestehen bei Beschwörungen. Endgame-Beute und ihre Seltenheiten bleiben gesondert zu konzipieren; Credits, Data Cores und Champion-Beschwörungen können an Etappen und Bosse angebunden werden. Dropregeln bleiben offen.

- **END-08: Langfristige Schiffsspezialisierung.** — Teilweise umgesetzt · [Nachweis oder Bezug](upgrade_unlocks.py). Rumpf- und Modulentscheidungen sowie Nexus-Builds bestehen. Zusätzliche langfristige Spezialisierung bleibt offen.

### VIS – Optik, Audio und Präsentation

- **VIS-01: Hauptmenü überarbeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](ui_kit.py). Hauptmenü und gemeinsame Neon-Komponenten sind vorhanden. Eine abschließende Abnahme dieses Auftrags ist nicht belegt.

- **VIS-02: Galaxiekarte überarbeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](world_map.py). Die Galaxiekarte besitzt interaktive Ziele. Eine vollständige Überarbeitung ist nicht separat nachgewiesen.

- **VIS-03: Sektor- und Missionsauswahl überarbeiten.** — Teilweise umgesetzt · [Nachweis oder Bezug](campaign_system.py). Sektor- und Missionsdaten sowie Auswahl sind integriert. Eine vollständige visuelle Abnahme fehlt.

- **VIS-04: Kampf-HUD verbessern.** — Teilweise umgesetzt · [Nachweis oder Bezug](main.py). Boss-HUD und Kampfhinweise sind vorhanden. Ein vollständiger Abnahmestand ist nicht dokumentiert.

- **VIS-05: Typografie vereinheitlichen.** — Abgeschlossen · [Nachweis oder Bezug](tests/test_synthwave_ui.py). Schriftarten und Lizenzen liegen lokal vor. Tests prüfen die eingebundenen Dateien und Rollen.

- **VIS-06: Soundeffekte und Musik.** — Teilweise umgesetzt · [Nachweis oder Bezug](sound_system.py). Prozedurale Soundeffekte und ein Sieg-Audio sind vorhanden. Durchgängige Musik fehlt.

- **VIS-07: Animationen und Menüübergänge.** — Teilweise umgesetzt · [Nachweis oder Bezug](ui_kit.py). Gemeinsame UI-Effekte und Animationen bestehen. Durchgängige Menüübergänge sind nicht vollständig belegt.

- **VIS-08: Tutorial und Spielereinführung.** — Teilweise umgesetzt · [Nachweis oder Bezug](main.py). Einleitung und UI-Hinweise bestehen. Ein vollständiges Tutorial ist nicht nachgewiesen.

- **VIS-09: Story und Lore.** — Teilweise umgesetzt · [Nachweis oder Bezug](campaign_system.py). Sektor-Geschichten sind im Katalog enthalten. Eine vollständige Story- und Lore-Abnahme fehlt.

- **VIS-10: Musiklizenzen klären.** — Offen · [Nachweis oder Bezug](sound_system.py). Ein Sieg-Audio liegt vor. Ein Lizenznachweis für eine Musikbibliothek fehlt.

- **VIS-11: Cyberpunk-Soundtrack.** — Offen · [Nachweis oder Bezug](sound_system.py). Ein zusammenhängender Cyberpunk-Soundtrack ist nicht nachgewiesen.

- **VIS-12: CORRIDOR FM implementieren.** — Offen · [Nachweis oder Bezug](sound_system.py). CORRIDOR FM ist nicht implementiert.

- **VIS-13: Radiosender und Playlists.** — Offen · [Nachweis oder Bezug](sound_system.py). Radiosender und Playlists sind nicht nachgewiesen.

- **VIS-14: Freischaltbare Songs und Cover.** — Offen · [Nachweis oder Bezug](sound_system.py). Keine Freischaltung von Songs und Covern nachgewiesen.

- **VIS-15: Durchgängige Musikwiedergabe zwischen Menüs und Kämpfen.** — Offen · [Nachweis oder Bezug](sound_system.py). Sieg-Audio und SFX bestehen. Durchgängige Musik zwischen Menüs und Kämpfen fehlt.

- **VIS-16: Radio-Oberfläche und Musikvisualisierung.** — Offen · [Nachweis oder Bezug](ui_kit.py). Keine Radio-Oberfläche mit Musikvisualisierung nachgewiesen.

- **VIS-17: Dynamische Kampf- und Bossmusik.** — Offen · [Nachweis oder Bezug](sound_system.py). Dynamische Kampf- und Bossmusik ist nicht belegt.

- **VIS-18: Optionale Radiomoderation und Lore-Beiträge.** — Offen · [Nachweis oder Bezug](sound_system.py). Radiomoderation und Lore-Beiträge sind nicht implementiert.

### TEC – Technik und Optimierung

- **TEC-01: Historische Asset-Referenzen bereinigen.** — Teilweise umgesetzt · [Archivregel](reports/SHP_01_SCHIFFSKONSTRUKTION.md#10-archivierung-ersetzter-schiffsgrafiken). [Schiffsinventar](asset_archive/legacy_ship_assets/manifest.json) und [Ausschlussvorgabe](asset_archive/legacy_ship_assets/android_release_excludes.txt) liegen vor. Aktive Originale bleiben bis zur Renderer-Abnahme SHP-05/06 erhalten. Laufzeit und Android-Pakete müssen das Archiv ausschließen. Die Bereinigung älterer Gegnerpfade bleibt offen.

- **TEC-02: Boss-HUD-Namen korrigieren.** — Prüfung ausstehend · [Nachweis oder Bezug](main.py). Boss-HUD ist im Renderer vorhanden. Eine gezielte vollständige Namensabnahme aller Begegnungen fehlt.

- **TEC-03: Vollständige Versionierung relevanter Laufzeitdateien und Assets.** — Abgeschlossen · [Synchronisationsprüfung](reports/TEC_03_GITHUB_SYNCHRONISATION.md). Der synchronisierte Commit bfc6b9e wurde auf dem Remote-Branch unabhängig bestätigt.

- **TEC-04: Roadmap- und Dokumentationsverweise pflegen.** — Teilweise umgesetzt · [Nachweis oder Bezug](MASTER_ROADMAP.md). Zentrale Roadmap und Verweise sind angelegt. Laufende Pflege weiterer historischer Verweise bleibt erforderlich.

- **TEC-05: RAM-Verbrauch optimieren.** — Teilweise umgesetzt · [Nachweis oder Bezug](campaign_backgrounds.py). Begrenzte Hintergrund-Caches sind implementiert. Eine vollständige RAM-Abnahme über alle Systeme fehlt.

- **TEC-06: Startzeit optimieren.** — Offen · [Nachweis oder Bezug](README.md). Startanleitung vorhanden. Eine belegte Optimierung der Startzeit fehlt.

- **TEC-07: Android-Kompatibilität.** — Teilweise umgesetzt · [Nachweis oder Bezug](ui_kit.py). Landscape- und Skalierungslogik sind vorhanden. Eine Android-Abnahme ist nicht dokumentiert.

- **TEC-08: Touch-Steuerung.** — Teilweise umgesetzt · [Nachweis oder Bezug](tests/test_synthwave_ui.py). Touch- und Layoutpfade sind vorhanden. Prüfung auf echten Geräten fehlt.

- **TEC-09: Performance auf realen Mobilgeräten.** — Offen · [Nachweis oder Bezug](README.md). Keine Messung auf realen Mobilgeräten im geprüften Bestand gefunden.

- **TEC-10: Manuelle Langzeittests.** — Offen · [Nachweis oder Bezug](artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md). Headless- und Simulationsläufe liegen vor. Ein manueller Langzeitnachweis fehlt.

- **TEC-11: Abschließendes Gesamtbalancing.** — Zurückgestellt · [Nachweis oder Bezug](artifacts/BAL_02_04_05.md). Mehrere Teilanalysen liegen vor. Offene Balanceentscheidungen und Gesamtprüfung bleiben bestehen. Die endgültige Gesamtbalance folgt nach Champions, Interior, Forschung und Fertigung. Eine spätere Bossverstärkung ist vorgesehen.

- **TEC-12: Beta-Vorbereitung.** — Offen · [Nachweis oder Bezug](README.md). Keine vollständige Beta-Freigabe oder Checkliste im geprüften Bestand gefunden.

### ONL – Online-Systeme und Veröffentlichung

- **ONL-01: Accounts und Gastprofile.** — Offen · [Nachweis oder Bezug](README.md). Lokale Profile sind vorhanden. Online-Konten und Gastprofile sind nicht implementiert.

- **ONL-02: Cloud-Spielstände.** — Offen · [Nachweis oder Bezug](save_slots.py). Lokale Slots sind implementiert. Cloud-Spielstände sind nicht nachgewiesen.

- **ONL-03: Server- und Datenbankarchitektur.** — Offen · [Nachweis oder Bezug](save_slots.py). Lokale Speicherung besteht. Server- und Datenbankarchitektur fehlen.

- **ONL-04: Serverseitige Ressourcenverwaltung.** — Offen · [Nachweis oder Bezug](save_slots.py). Ressourcen werden lokal verwaltet. Serverseitige Verwaltung fehlt.

- **ONL-05: Synchronisation und Wiederherstellung.** — Offen · [Nachweis oder Bezug](save_slots.py). Lokales Laden und Slotverwaltung bestehen. Online-Synchronisation fehlt.

- **ONL-06: PvP.** — Offen · [Nachweis oder Bezug](combat_test_arena.py). Die Testarena ist lokal. PvP ist nicht implementiert.

- **ONL-07: Gilden und gemeinsame Herausforderungen.** — Offen · [Nachweis oder Bezug](README.md). Keine Gilden oder gemeinsamen Online-Herausforderungen nachgewiesen.

- **ONL-08: Monetarisierung ohne Pay-to-Win.** — Offen · [Endless-Konzept](reports/MOD_01_ENDLESS_KONZEPT.md). Das vereinbarte Pay-to-Progress-Modell bleibt bestehen. Premiumwährung ist durch Spielen und reguläre Meilensteine erhältlich; Preise, Mengen und Angebote bleiben offen. Sichere, einmalige Gutschriften sind bei einer späteren Online-Integration zu berücksichtigen. Keine Monetarisierung ist implementiert.

- **ONL-09: Datenschutz und rechtliche Anforderungen.** — Offen · [Nachweis oder Bezug](README.md). Kein Datenschutz- und Rechtsnachweis für einen Onlinedienst vorhanden.

- **ONL-10: Geschlossene Beta.** — Offen · [Nachweis oder Bezug](README.md). Keine geschlossene Online-Beta belegt.

- **ONL-11: Veröffentlichung im Play Store.** — Offen · [Nachweis oder Bezug](README.md). Keine Play-Store-Veröffentlichung belegt.

## Entwicklungsregeln

- Bestehende Aufgabenkennungen niemals löschen, umnummerieren oder inhaltlich umdeuten.
- Neue Aufgaben ausschließlich mit neuen Kennungen ergänzen.
- Nach jedem Entwicklungsauftrag den tatsächlichen Status der betroffenen Aufgaben aktualisieren.
- Abgeschlossene Aufgaben mit konkreten Nachweisen verknüpfen.
- Zurückgestellte Aufgaben einschließlich ihrer Restprobleme erhalten.
- Aktuellen und nächsten Entwicklungsschritt eindeutig benennen.
