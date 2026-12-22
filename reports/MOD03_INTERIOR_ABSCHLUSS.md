# MOD-03 und Interior – Abschlussprüfung

## Einstieg und Bestandsschutz

Die Moduswahl unter „Modi“ führt bei Expeditionen zur bestehenden Navigationszentrale. Sie verwendet denselben [Expeditionskern](../expedition_system.py), dieselben Profilfelder, Prüfstände und Auszahlungen wie die Schiffsmap. Der Einstieg folgt der Raumfreigabe ab R9 sowie bereits erworbenen Navigationsrängen. Ein noch nicht ausgebauter Raum kann dort ausgebaut werden. Die Rückkehr führt zur Moduswahl. Endless, Boss Rush, Fortress Defense und Anomalien sind als vorbereitete Einträge sichtbar und bleiben gesperrt. Die Anomalieziele innerhalb einer Expedition bleiben verfügbar.

Der Beschwörungszugang im Hauptmenü bleibt unter R8 erhalten. Ab zugänglicher Beschwörungskammer führen Beschwörung und Championsammlung über die vorhandene Kammer und deren gemeinsame Tabs. Der alte Menüaufruf wird dann auch im Handler verworfen. Es entstehen keine neuen Profilfelder oder Belohnungsbücher.

## Funktionale Räume

| Raum | Zugang / Integration |
| --- | --- |
| Hangar | R8, vorhandene Drohnenplätze und Rollen in der Flottenlaufzeit; externe Hangarstufe und Interior-Rang bleiben getrennte Ausbauebenen. |
| Kommandozentrale | R8, Befehlsbelegung und Kommandopunkte im Kampf; gemeinsame Reserve mit Reaktor und Forschung. |
| Forschung | R9, Forschungszeit, Missionsfortschritt und Scan-Ladungen; Geräteausrüstung wird an den PvE-Pfad übergeben. |
| Fertigung | R10, Gerätebestand und Umrüstung sowie bestehende Reparaturzellen mit eigener Kapazität. |
| Reaktorkammer | R11, Energieverteilung und Reserve für die vorhandenen Systeme. |
| Verteidigungsleitstand | R10, Schutzsysteme und begrenzte Ladungen im gemeinsamen Schadenspfad. |
| Navigation | R9, Routen, Ziele, Fundbuch und gesicherte Ausfahrt im gemeinsamen Expeditionskern. |
| Mannschaftsquartier | R11, Dienstposten und Offiziere wirken in Navigation, Reparatur, Kommando und Flotte. |

Die Map verwendet die vorhandenen Raumzugänge. Gekaufte Altstufen bleiben zugänglich. Die Vorschau und der Kauf der Raumränge verwenden dieselbe Prüfung für Rumpf, Kampagne, Credits und Cores. Die zentrale [Raumverwaltung](../module_system.py) behält die bisherigen Preise und Speichervorgänge. Hangarausbau und Gerätekäufe bleiben eigenständige vorhandene Funktionen.

## Prüfung der Roadmap

| ID | Ergebnis | Verbleibender Umfang |
| --- | --- | --- |
| INT-01 | Schnittansichten und Raumziele vorhanden | — |
| INT-02 | Rumpfgrenzen und Altprofilzugang vorhanden | — |
| INT-03 | Raumanker vorhanden | Sichtbare Außenüberlagerungen und deren Ausbauzustände |
| INT-04 | Gemeinsame Raumprüfung und Beschwörungseinstieg | — |
| INT-05 | Acht funktionale Räume mit vorhandenen Laufzeitpfaden | — |
| INT-06 | Preise und Freischaltungen vorhanden | Langfristige Gesamtbalance zurückgestellt |
| INT-07 | Außenanker reserviert | Sichtbare Außenmodule |
| INT-08 | Forschung und Scan integriert | — |
| INT-09 | Fertigung, Bestand und Ausrüstung integriert | — |
| INT-10 | Drohnenrollen und Flottenkonfiguration integriert | — |
| INT-11 | Befehle und Kommandopunkte integriert | — |
| INT-12 | Energieverteilung und Reserve integriert | — |
| INT-13 | Begrenzte Schutzsysteme integriert | Manuelle Spielabnahme und abschließendes Balancing |
| INT-14 | Navigation, Expeditionen und Abrechnung integriert | — |
| INT-15 | Dienstposten und Offiziere integriert | Manuelle Spielabnahme |
| INT-16 | Kampfwerte und Raumfunktionen wirken | Sichtbare Außenänderungen gemäß INT-03 und INT-07 |

Die manuelle Gesamtbalance bleibt zurückgestellt. Gestaltungswünsche stehen in [Roadmap 2](../ROADMAP_2_BACKLOG.md). Für Laufzeit- und Navigationsprüfungen siehe [MOD-03-Tests](../tests/test_mode_interior_closure.py), [Interior-Tests](../tests/test_interior_v2.py) und [Expeditions- und Mannschaftstests](../tests/test_interior_ops.py).

## Prüflauf

`python -B -m unittest discover -s tests -q` bestand mit **852/852 Tests** in 672,396 Sekunden. Der Lauf nutzte Headless-Pygame und ein temporäres Datenverzeichnis. Neun neue Tests prüfen Moduswahl, Altprofile, Raumzugänge, Kaufvorschau, Expedition, Abrechnung und die Übergabe der Raumfunktionen an den regulären PvE-Pfad. Pygame prüfte die Modusansicht bei 960 × 540, 1280 × 720 und 540 × 960 über die Landscape-Rotation. Eine manuelle Spielabnahme wurde für diesen Abschluss nicht durchgeführt.
