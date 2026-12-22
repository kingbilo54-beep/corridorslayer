# SHP-02 – Modulare Rumpfgrafiken

## Ergebnis

Zwölf neue Rumpfentwürfe liegen separat unter [ship_assets/modular_v1](../ship_assets/modular_v1/overview.png). Die aktiven Schiffsgrafiken und der Spielrenderer bleiben unverändert. Die [Gesamtübersicht](../ship_assets/modular_v1/overview.png) zeigt die maximal zulässigen Kanonen und Antriebe je Rumpf.

Die 36 vorgesehenen RGBA-Ebenen bestehen aus zwölf Grundrümpfen, zwölf Aufnahmen und zwölf Vordergrundpanzerungen. Die Ebenen wurden aus jeweils einem generierten Rumpfmaster anhand der konstruktiven Flächen getrennt. Ihre Überlagerung rekonstruiert den jeweiligen Master. Kanonen, Antriebe und deren Effekte stammen in den Vorschauen aus dem vorhandenen Projekt.

## Dateien

Je Rumpf liegt alles unter `ship_assets/modular_v1/hull_01/` bis `hull_12/`.

- `source.png` enthält den generierten Rumpfmaster in seiner Ausgangsauflösung.
- `layers/hull.png`, `layers/sockets.png` und `layers/foreground_armor.png` sind die drei transparenten Ebenen auf gemeinsamer Leinwand mit 2048 × 1536 Pixeln.
- `production.json` enthält die vermessenen Quellpunkte und die Flächen für die Ebenentrennung.
- `metadata.json` enthält Abmessungen, Grenzen, Drehpunkt, Montagepunkte, Zeichenreihenfolge und die Anker der vorhandenen Waffen- und Antriebsvorschauen. Die Mündungsdaten stammen aus den jeweiligen Waffenmanifesten.
- `previews/min_min.png`, `min_max.png`, `max_min.png` und `max_max.png` zeigen die vier Kombinationen der kleinsten und größten zulässigen Kanone und des Antriebs. `legacy_K15_A15.png` zeigt die Darstellung eines Altprofils mit beiden Modulen auf Stufe 15. `shipyard.png` und `combat.png` zeigen verkleinerte Ansichten mit maximal zulässigem Ausbau.

| Rumpf | Konstruktive Silhouette | Nachweise |
| ---: | --- | --- |
| 1 | Leichter Keilrumpf mit kompaktem Aufbau | [Metadaten](../ship_assets/modular_v1/hull_01/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_01/previews/max_max.png) |
| 2 | Schmaler Aufklärer mit geteiltem Bug | [Metadaten](../ship_assets/modular_v1/hull_02/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_02/previews/max_max.png) |
| 3 | Breiter Patrouillenrumpf mit seitlichen Schultern | [Metadaten](../ship_assets/modular_v1/hull_03/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_03/previews/max_max.png) |
| 4 | Langer, geschichteter Meißelbug | [Metadaten](../ship_assets/modular_v1/hull_04/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_04/previews/max_max.png) |
| 5 | Schlanker Langstreckenrumpf mit Seitenkörpern | [Metadaten](../ship_assets/modular_v1/hull_05/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_05/previews/max_max.png) |
| 6 | Schwere Fregatte mit rechteckigen Seitenkörpern | [Metadaten](../ship_assets/modular_v1/hull_06/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_06/previews/max_max.png) |
| 7 | Kommandorumpf mit breiter vorderer Aufnahme | [Metadaten](../ship_assets/modular_v1/hull_07/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_07/previews/max_max.png) |
| 8 | Schwerer Referenzrumpf mit steilem Bug und offenem Strukturrahmen | [Metadaten](../ship_assets/modular_v1/hull_08/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_08/previews/max_max.png) |
| 9 | Kreuzer mit höherem Zentralaufbau und verstärkten Flanken | [Metadaten](../ship_assets/modular_v1/hull_09/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_09/previews/max_max.png) |
| 10 | Breiter Rumpf mit seitlichen Tragflächen und geschlossenen Wartungsplatten | [Metadaten](../ship_assets/modular_v1/hull_10/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_10/previews/max_max.png) |
| 11 | Später Kreuzer mit breiten Panzerflanken | [Metadaten](../ship_assets/modular_v1/hull_11/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_11/previews/max_max.png) |
| 12 | Flaggschiff mit gestaffeltem Aufbau und breitem Bug | [Metadaten](../ship_assets/modular_v1/hull_12/metadata.json) · [Vorschau](../ship_assets/modular_v1/hull_12/previews/max_max.png) |

Es entstehen 133 PNG-Dateien im Produktionsordner. Davon sind 36 Ebenen, 12 Master, 84 Einzelvorschauen und eine Gesamtübersicht. Die Vorschauen und Master sind keine zusätzlich erforderlichen Laufzeit-Rumpfvarianten.

## Auswahl und Kompatibilität

Die acht Modulobergrenzen stammen aus der [SHP-01-Matrix](SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md). Für Kanone und Antrieb teilen sich je drei numerische Stufen ein Motiv. Die verwendeten Vorlagen sind Kanone 1, 4, 7, 10 und 12 sowie Antrieb 1, 4, 7, 10 und 13. Für R1–10 wird die vorhandene Standardansicht verwendet, für R11–12 die späte Waffenansicht.

Die Matrix erlaubt 973 Rumpf/Kanone/Antrieb-Kombinationen. Ohne Rumpfgrenzen wären es 2.700. Die 1.727 zusätzlichen Kombinationen benötigen für neue Profile keine eigenen Grafiken. Die modulare Darstellung benötigt keine 973 fertig zusammengesetzten Schiffsbilder. Die 36 Rumpfebenen werden wiederverwendet.

Das übergreifende SHP-01-Budget umfasst 86 PNG-Dateien unter den dort genannten Annahmen. Die übrigen 50 betreffen Waffen-, Antriebs- und Effektmotive und sind in dieser Etappe nicht neu produziert worden. Die vorhandenen Vorlagen wurden ausschließlich für die Kompatibilitätsprüfung benutzt.

Die Altprofilvorschau verwendet die tatsächliche numerische Stufe über die fünf Motivgruppen auch oberhalb der vorgeschlagenen Rumpfgrenze. Es werden keine Profile geladen oder verändert. Die spätere Laufzeitentscheidung zur Darstellung überhöhter Stufen und alle Kaufregeln bleiben offen.

## Innenausbau

Für R8–12 sind mögliche Anschlussflächen als Koordinaten vermerkt. Die Punkte sind Planungshinweise und keine endgültigen Raumfreigaben. Die Grundkonstruktionen enthalten keine eigenständigen installierten Innenausbau-Overlays. Die konkrete Zuordnung zu Räumen bleibt der Interior-V2-Konzeption vorbehalten, einschließlich der Fertigungsbucht.

## Technische Prüfung

Der [Prüfer](../ship_assets/modular_v1/validate_assets.py) wurde mit folgendem Aufruf ausgeführt.

```powershell
python -B ship_assets/modular_v1/validate_assets.py
```

[Prüfergebnis](../ship_assets/modular_v1/validation.json)

- Die Produktionsgrenzen stimmen mit allen acht Spalten der SHP-01-Matrix überein.
- Alle 36 Ebenen sind nicht leer und rekonstruieren ihre Master nach der Größenanpassung pixelgleich.
- Für 973 zulässige Kanonen-/Antriebspaare wurden Bildgrenzen, Mündungspunkte, Vordergrundüberdeckung und Überschneidungen der Modulgrenzen geprüft.
- Für alle 2.700 Paare einschließlich Altprofilen wurden die geometrischen Grenzen, Mündungspunkte und Antriebseffekte geprüft. Bei den zulässigen Stufen wurden zusätzlich die Vordergrundüberdeckungen je Motiv geprüft.
- Die acht Frames von Flamme und Glow wurden je Antriebsstufe und Rumpf auf Überschreitung der Leinwand geprüft. Die Prüfung meldet keine Fehler.

Für Schild, Panzerung, Reaktor, Hangar, Radar und Reparatur enthalten die Metadaten je Rumpf sechs reservierte Außenflächen in Quell- und Leinwandkoordinaten. Die Prüfung kontrolliert, ob diese Punkte auf sichtbarer Grafik liegen. Die Flächen sind Vorschläge für spätere Modulbilder. Die sechs Module besitzen hier noch keine eigenen Außenbilder. Ihre zulässigen Stufen werden über die Matrixgrenzen beschrieben. Eine grafische Abnahme aller acht gleichzeitig montierten Module ist damit noch nicht möglich.

## Sichtprüfung und Grenzen

R8 wurde mit kleinsten und größten zulässigen Varianten geprüft. Die Referenzen R1 und R11 sowie die gemeinsame Übersicht wurden ebenfalls betrachtet. Montagepunkte und Vordergrundmasken wurden nach den Vorschauen nachjustiert. In der kleinen Kampfansicht sind feine Gravuren kaum erkennbar. R6–R9 teilen eine ähnliche technische Formensprache. Die vorhandenen Antriebe unterscheiden sich in Farbe und Detailgrad sichtbar von den neuen Rümpfen. Die endgültige Abstimmung der Modulgrafiken und die Prüfung im produktiven Renderer bleiben SHP-03 bis SHP-07 vorbehalten.

`shipyard.png` und `combat.png` sind Offline-Vorschauen in 480 × 360 und 160 × 120 Pixeln. Sie belegen keine Prüfung eines umgestellten Spielrenderers. Es wurden keine neuen Kanonen- oder Antriebsmotive, Innenraumgrafiken oder Laufzeitregeln erstellt.

Die Vorschauen lassen sich mit [build_assets.py](../ship_assets/modular_v1/build_assets.py) aus den gespeicherten Masterdateien und den bestehenden Projektvorlagen reproduzieren. Der Aufruf `python -B ship_assets/modular_v1/build_assets.py 1 2 3 4 5 6 7 8 9 10 11 12 --overview` erneuert die erzeugten Dateien im separaten Produktionsordner.

