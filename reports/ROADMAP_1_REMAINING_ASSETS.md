# Bossgrafik und Interior · Restproduktion

## BOS-01 bis BOS-04, BOS-09 bis BOS-11

Die [Laufzeitliste](ROADMAP_1_BOSS_CLIPS.csv) enthält für jedes Blatt den tatsächlich ausgewählten Pfad, Zellgröße, Framezahl, Anker, Randkontakte und die Höhe des gerenderten Alpha-Bereichs. Nachmessung mit `python -B tools/roadmap1_boss_check.py`. Alle 239 Körpersequenzen der zwölf V3-Bosse laden vollständig, ohne leere oder identische Frames. Pro Boss sind beide Formen mit Idle, Bewegung, Vorbereitung, Treffer, Erholung, Tod sowie die Transformation vorhanden. 153 Blätter berühren mindestens einmal einen Zellrand. Das ist ein Sichtprüfpunkt, da auch Leuchteffekte bis zum Rand reichen. Die sichtbare Höhe umfasst Gliedmaßen und Effekte.

| Boss | Clips | Idle-Höhe P1/P2 px | Kurze Angriffsfolgen P1/P2 |
|---|---:|---:|---:|
| dragon | 23 | 120/122 | 5/5 |
| astral_centaur | 19 | 168/169 | 3/3 |
| interceptor | 17 | 102/109 | 2/2 |
| brute | 17 | 141/140 | 2/2 |
| colossal_armadillo | 16 | 107/112 | 2/1 |
| corrupted_gryphon | 19 | 114/112 | 3/3 |
| dreadmaw_behemoth | 21 | 90/98 | 5/3 |
| obsidian_mantis | 23 | 165/165 | 8/2 |
| primordial_serpent | 20 | 123/128 | 6/1 |
| shadow_weave | 20 | 141/146 | 6/1 |
| spire_walker | 20 | 156/155 | 4/2 |
| void_lurker | 24 | 143/148 | 7/4 |

Die 82 kurzen Angriffsfolgen sind in der CSV über vier Frames und den Angriffsnamen auffindbar. Für eine eventuelle Neuzeichnung gelten die dort angegebenen Zellmaße und Anker, mit acht eigenständigen Posen als Vorschlag. Das aktuelle Blatt bleibt bis zur Sichtfreigabe aktiv. Formwechsel, Trefferauslösung, Schadensfenster und G1/G2 wurden durch die [Bossprüfungen](../tests/test_boss_v3_art.py) und [Spire-Tests](../tests/test_spire_walker_boss.py) abgedeckt. Dreadmaw besitzt unter anderem Absorption und Lebensentzug. Anatomie, wahrgenommene Größenwechsel und Angriffslesbarkeit erfordern weiterhin eine manuelle Prüfung. [Vorhandene Sichtprotokolle](../artifacts/boss_v3_quality/BOSS_ANIMATIONS_BOS04_BOS10.md).

### Lich Dragon

Die eigenständige Arenaform hat ein Idle-Blatt mit acht Zellen. Es fehlte in der Beta-Inventarliste und ist jetzt enthalten. Für eine eigenständige V3-Ausstattung fehlt ein vollständiger Satz. Vorgeschlagene Zielpfade unter `boss_battle_spritesheets/bosses_V3/lich_dragon/sheets/phase1/`, je Zelle 1024 × 420 px, Anker 512/210, nach links ausgerichtet.

- `locomotion.png` · 8 Frames, 8192 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.
- `hurt.png` · 6 Frames, 6144 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.
- `attack_prepare.png` · 6 Frames, 6144 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.
- `attack.png` · 8 Frames, 8192 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.
- `recovery.png` · 6 Frames, 6144 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.
- `death.png` · 10 Frames, 10240 × 420 px. Auswahl und Timing vor Registrierung mit dem Arenapfad abgleichen.

Eine zweite Lich-Form ist im aktuellen Phasenkatalog nicht vorgesehen. Die Liste beschreibt eine spätere Erweiterung.

## INT-03, 06, 07, 16 · Außenansicht und Kosten

Die [Schiffskomposition](../modular_ship_renderer.py) zeigt pro Ausbauzustand farbige Leuchten an den vorhandenen Raumankern. Die Anzeige folgt der Rumpfrotation in Kampf, Werft und Übersicht. Die [Testfälle](../tests/test_modular_ship_renderer.py) prüfen auch deaktivierte Räume. Die Leuchten sind eine Statusanzeige. Individuelle Fassaden, bewegliche Hangartore, Sensoren, Antennen, Leitungen und Fenster bleiben Grafikproduktion. Raumperspektive und Bedienung bleiben fest.

| Raum | Ränge | Credits | Cores |
|---|---:|---:|---:|
| Hangar | 5 | 480000 | 92 |
| Kommando | 5 | 400000 | 80 |
| Navigation | 4 | 365000 | 74 |
| Quartiere | 2 | 250000 | 52 |
| Reaktor | 2 | 310000 | 62 |
| Verteidigung | 3 | 283000 | 59 |
| Forschung | 3 | 9850 | 34 |
| Fertigung | 3 | 6100 | 22 |
| Summe | 27 | 2103950 | 475 |

Die Summen umfassen die Raumkäufe laut [Rangtabellen](../fortress_room_system.py) und [Hangar](../interior_hangar.py), ohne Geräte, Forschungsvorhaben oder Verbrauchsartikel. Die ersten Ränge von Kommando und Hangar sind kostenlos. Forschung und Fertigung eröffnen mit geringem Raumeinsatz zusätzliche Investitionen. Die gesamte Einrichtung kostet mehr als die Einnahmen bis zum ersten Finale in den neun [Kampagnenläufen](ROADMAP_1_BALANCE.md). Das spricht für eine langfristige Auswahl nach Einsatzgebiet. Korridor, Knoten und Beschwörung haben keine zusätzliche Rangfolge.

Die [Hangar-](../tests/test_interior_hangar.py), [Kommando-](../tests/test_interior_command.py), [Energie-](../tests/test_interior_energy.py), [Forschungs-](../tests/test_interior_research.py) und [Navigations-/Crewtests](../tests/test_interior_ops.py) prüfen die tatsächlichen Effekte. Die Anzeige liest ausschließlich vorhandene Ränge. Sie schreibt weder Spielstände noch Kampfwerte. Die 175 gezielten Tests umfassen Raumzugänge, Schiffskomposition und Werft. Die langfristige Wirtschaft und die Außenansicht auf einem kleinen Bildschirm bleiben manuelle Prüfpunkte.

[Direkter Pygame-Vergleich](ROADMAP_1_INTERIOR_RENDER.png) mit R8, R10 und R12 bei 160, 240 und 420 px. Links ohne und rechts mit Raumrängen, als reine Renderprobe. Besonders bei 160 px sind die Leuchten sehr klein. Die Statusanzeige braucht auf dem Smartphone eine Sichtabnahme.
