# SHP-01 – Modularer Schiffskonstruktionsstandard

**Status** Verbindliche Spezifikation für die künftige Grafikproduktion und Integration. Die bestehenden Spielgrafiken und der Renderer bleiben in dieser Etappe unverändert. Die Werte im Abschnitt Bestandsaufnahme beschreiben den heutigen Stand. Neue Maße und Feldnamen sind Vorgaben für die spätere Umsetzung.

![Ebenenschema des modularen Schiffs](SHP_01_EBENEN.svg)

## 1. Bildsprache und Perspektive

Alle zwölf Rümpfe gehören derselben technischen Bildsprache an. Verwende stilisierte, sauber konturierte Panzerplatten, dunkle Fugen, gerichtete Lichtkanten und begrenzte cyanfarbene oder violette Energieakzente. Die obere und vordere Fläche bleiben in allen Ebenen lesbar. Das Hauptschiff zeigt nach rechts. Heck und Abgas zeigen nach links. Licht kommt konsistent von links oben. Die Perspektive wird pro Rumpf festgelegt und auf jede montierte Ebene übertragen. Spiegeln ersetzt keine passende Ansicht.

Für Rumpf 1–10 dient die vorhandene schräge Ansicht als Ausgangspunkt. Rumpf 11–12 verwenden im Code die eigene Familie „top_down“ beziehungsweise „spaet“. Deren sichtbare Silhouette bleibt an die vorhandene schräge Darstellung angelehnt. Vor neuer Produktion eine Ansicht je Familie als Farb- und Perspektivreferenz freigeben. Die Hauptachse, Deckneigung und Seitenflächen aller Ebenen müssen zur jeweiligen Referenz passen. Keine unabhängige Neigung einzelner Module.

## 2. Aufbau und Zeichenreihenfolge

| Ebene | Inhalt | Verbindliche Überdeckung |
| --- | --- | --- |
| 1 Grundrumpf | Struktur, große Deckflächen, feste Panzerung und Innenräume | Ruhige Silhouette; austauschbare Module nicht fest einzeichnen. |
| 2 Modulaufnahmen | Sichtbare Sockel, Flansche, Fugen, eingelassene Leitungen | Auf dem Grundrumpf, unter dem Modul. Leere Aufnahme besitzt eine geschlossene Abdeckung. |
| 3 Module | Kanone, Antrieb und spätere Außenmodule | Mit eigenem Befestigungsanker auf der Aufnahme. Nur der sichtbare Teil ragt heraus. |
| 4 Vordergrundpanzerung | Separate Masken und Platten an den Befestigungen | Verdeckt Sockelränder und Teile der Modulbasis. Mündung und Düsenaustritt bleiben frei. |
| 5 Effekte | Abgas, Glühen, Mündungsfeuer, Rückstoß und Trefferwirkung | Je nach Lage hinter oder vor dem Rumpf. Licht und Partikel dürfen keine fremden Module verdecken. |

Praktische Zeichenfolge von hinten nach vorn

1. Hintere Abgas- und Leuchteffekte, dann hinter dem Rumpf liegende Antriebsgehäuse.
2. Grundrumpf, Aufnahmen und aufliegende Module nach definierter Tiefenreihenfolge.
3. Vordergrundpanzerung und ihre Masken über den Befestigungen.
4. Vordere Mündungs- und Energiedarstellung sowie Projektile. Ein an der Heckdüse austretender Effekt bleibt hinter der Rumpfmaske.

Ein Modul kann mehrere Teilbilder besitzen, wenn es hinter und vor einer Platte liegt. Jede Teilfläche behält denselben Montageanker. Die Reihenfolge wird je Steckplatz explizit dokumentiert. Die logische Hitbox des Schiffs und bestehende Schussmechaniken bleiben unabhängig von den Bildflächen.

## 3. Produktionsformat und Koordinaten

- Master je Rumpf als transparente RGBA-PNG mit 2048 × 1536 Pixeln. Rumpf, Aufnahmen und Vordergrundmasken verwenden dieselbe Leinwand. Die Rumpfgrenzen werden als Rechteck in Pixeln erfasst. Rumpfproportionen bleiben erhalten, freie Fläche wird transparent gelassen. Die Leinwandgröße ist ein Produktionsstandard für neue Bilder und keine Aufforderung, vorhandene Dateien zu skalieren.
- Originalauflösung der Quelldatei behalten. Für Spielausgaben nur proportional skalieren. Bei separaten Modulen eine feste transparente Framefläche je Clip verwenden. Alle Frames haben gleiche Abmessungen und denselben Montageanker. Gezeichnete Flammen oder Rückstoßbewegungen dürfen die normale Silhouette überragen. Dafür ausreichend Rand vorsehen.
- Koordinatenursprung oben links, X nach rechts, Y nach unten. Pixelwerte beziehen sich immer auf die unbeschnittene Quelldatei beziehungsweise einzelne Framezelle. Das Rumpfrechteck wird als x, y, Breite, Höhe gespeichert. Normierte UV-Punkte beziehen sich ausschließlich auf dieses Rechteck, nicht auf den gesamten transparenten Rand.
- Ein Punkt mit UV u, v wird zu (x + u × Breite, y + v × Höhe). Die gleiche Transformation gilt für Rumpf, Sockel, Module und Masken. Ein zugeschnittenes Bild benötigt seinen ursprünglichen Versatz. Kein Layer wird unabhängig anhand seiner sichtbaren Pixel neu zentriert.
- Der Pivot eines Moduls liegt an der mechanischen Aufnahme. Die Mündung und der Düsenaustritt sind getrennte Punkte im selben lokalen Koordinatensystem. Bei Animationen darf der Mündungspunkt je Frame wechseln. Die tatsächlich gezeichnete Pose und der Schussursprung verwenden dieselbe Transformation einschließlich Rotation und Rückstoß.
- Der Rumpf besitzt einen gemeinsamen Drehpunkt. Spielwelt, Kamera und Bildschirm skalieren erst nach der lokalen Transformation. Werft und Kampf verwenden dieselben Rumpfdaten, Blickrichtung und relativen Größen. Die Werft passt das zusammengesetzte Bild proportional in ihren Anzeigebereich ein. Abgas darf außerhalb der Rumpfgrenzen liegen und benötigt passende Bildränder.

## 4. Aufnahmen und Metadaten

Pro Rumpf ist eine zentrale, versionierte Beschreibung der Aufnahmen vorgesehen. Jede Aufnahme besitzt eine stabile ID, Modultyp, Position, Blickrichtung, zulässige Bildfamilie, Tiefe und gegebenenfalls eine Verdeckungsmaske. Die Ausrüstung wählt die Grafik am passenden Steckplatz. Für die aktuelle Hauptkanone bleibt genau eine aktive Aufnahme maßgeblich. Eine weitere sichtbare Halterung bedeutet keine zusätzliche aktive Waffe.

Beispiel für die künftige Beschreibung. Die Zahlen sind schematische Layoutwerte und keine vermessenen Rumpfdaten.

~~~json
{
  "schema_version": 1,
  "hull_level": 1,
  "view": "oblique",
  "canvas_px": [2048, 1536],
  "hull_bounds_px": [128, 128, 1792, 1280],
  "pivot_px": [1024, 768],
  "sockets": [
    {
      "id": "main_cannon",
      "type": "cannon",
      "uv": [0.60, 0.46],
      "rest_angle_screen_cw_deg": 24,
      "occlusion_mask": "armor_cannon_front.png",
      "draw_order": 30
    }
  ]
}
~~~

Das Beispiel definiert die Datenstruktur. Produktive Werte werden je Rumpf an der Zeichnung vermessen und im Renderer geprüft. Die Modulgrafik erhält eigene Daten für Pivot, Mündung beziehungsweise Düse, Framegröße, Raster, Bildrate, Schleifenart und gegebenenfalls Mündung je Frame. Bildpfade sind relativ zum Projekt oder zum Manifest. Die Manifestprüfung muss fehlende Dateien, ungültige Raster, Punkte außerhalb der Bildzelle und unerlaubte Steckplatztypen melden. Ein Fallback wird sichtbar protokolliert.

## 5. Kanone und Antrieb

**Kanone** Die Befestigung sitzt auf einer erkennbaren Deckplatte. Das Rohr zeigt in Schussrichtung. Der Rückstoß verschiebt nur den beweglichen Teil entlang der lokalen Rohrachse, während Sockel und Vordergrundpanzerung fest bleiben. Die vorhandene Feueranimation und der bestehende Schussablauf bleiben bei der späteren Integration die Grundlage. Der aktive Frame bestimmt den sichtbaren Mündungspunkt. Mündungsfeuer und Projektil starten dort. Größenänderungen einer Effektgrafik ändern keine Trefferzone. Beim Zielen rotieren Kanone, Mündung und Feuerursprung um denselben Pivot.

**Antrieb** Das Gehäuse sitzt am Heck und wird am inneren Flansch vom Rumpf überdeckt. Flamme und Glow beginnen an der Düse und zeigen entgegen der Flugrichtung. Gehäuse, Flamme und Glow teilen einen Montageanker und dieselbe Transformation. Jeder Frame behält seinen lokalen Ursprung. Der Glow darf weich auslaufen, ohne das Gehäuse zu verschieben. Die vorhandenen achtteiligen Flammen- und Glow-Sequenzen sind eine geeignete Ausgangsbasis. Für neue Aufnahmen die realen Düsenpunkte aus der jeweiligen Grafik vermessen.

## 6. Späterer sichtbarer Ausbau

| Bereich | Geplanter äußerer Anschluss | Darstellung bei Ausbau |
| --- | --- | --- |
| Hangar und Drohnen | Seitliche oder untere, frei zugängliche Hangarbucht | Geschlossenes Tor, ausgebaute Torsektionen und Startöffnung |
| Forschung | Freie Sensorposition auf dem Deck | Messkopf und Sensorabdeckung |
| Kommando | Hoch liegender, silhouetteverträglicher Sockel | Antennen und kleine Richtungslichter |
| Reaktor und Energie | Geschütztes Decksegment mit Leitungsführung | Sichtfenster, zusätzliche Leitung und begrenztes Leuchten |
| Verteidigung | Randnahe Aufnahmen mit freier Überdeckung | Panzerplatten oder Schildemitter |
| Fertigung | Geschlossene, später ausbaubare Sektion | Tor, Greifarmaufnahme oder Fertigungskuppel |

Diese Positionen sind Planungsbereiche. Sie begründen keine neuen Spielmechaniken. Ein Ausbauzustand wird später aus vorhandenen erworbenen Modulen und freigeschalteten Funktionen abgeleitet. Ein frisch erworbener und ein ausgebauter Rumpf derselben Stufe behalten identische Grundkontur und Anker. Nur tatsächlich freigeschaltete Einbauten und ihre Abdeckungen wechseln. Für jeden Rumpf werden freie Flächen, Masken und Mindestabstände separat geprüft. Innenraumillustrationen bleiben eigenständige Ansichten.

## 7. Bestandsaufnahme und Wiederverwendung

- [fortress/](../fortress/) enthält die zwölf Rumpfbilder. Sie eignen sich als Silhouetten- und Farbvorlage sowie als Übergangsdarstellung. Bereits eingemalte Antriebe, Waffen oder Antennen begrenzen die freie Austauschbarkeit. Für eine echte Trennung müssten betroffene Rumpfbereiche später neu gezeichnet werden.
- [ship_hardpoints.py](../ship_hardpoints.py) enthält je Rumpf die UV-Position und den Ruhe­winkel der Hauptkanone. Aktuell ist genau eine Hauptkanone aktiv. Weitere gespeicherte Positionen sind keine aktiven Aufnahmen. Das Skript bezieht UV auf den alpha-beschnittenen Rumpf.
- [Corridor_Slayer_Spielerwaffen/](../Corridor_Slayer_Spielerwaffen/) enthält zwölf Kanonenstufen mit Standard- und Spätansicht, Feuer-, Mündungs-, Projektil- und Einschlagsbildern. [player_weapon_art.py](../player_weapon_art.py) liest die Daten aus waffe.json, einschließlich Montageanker, Frame-Mündungen und Skalierung. Die dortigen Rumpfanker sind als visuelle Vorschläge gekennzeichnet. Die aktive Position kommt aus ship_hardpoints.py.
- [antriebe/Antriebsgrafiken_LVL1-12/](../antriebe/Antriebsgrafiken_LVL1-12/) enthält meta.json und die Ebenen für 15 Antriebsstufen. Gehäuse sind 512 × 384 Pixel groß, Flamme und Glow jeweils vertikal in acht solcher Zellen gestapelt. Die Metadaten nennen 12 Bilder pro Sekunde und den Körperanker bei 336, 200. Die Düsenspitze ist je Stufe separat beschrieben. Diese Ebenen sind für die spätere Integration gut wiederverwendbar. Die 15 Antriebsstufen sind unabhängig von den zwölf Rumpfstufen.
- [main.py](../main.py) verwendet in WERFT_LAYOUT je Rumpf unter anderem Anker für den Antrieb. Werft und Kampf zeichnen das Antriebsgehäuse hinter dem Rumpf und die Kanone darüber. Die vorhandene Werftansicht begrenzt den Glow und die Flamme zusätzlich. Für den Standard sollen diese Ansichten dieselbe relative Geometrie nutzen und nur den sichtbaren Bildausschnitt anpassen.
- [kanonen/](../kanonen/) und [antrieb/](../antrieb/) enthalten ältere Einzelbilder, die als Fallback dienen können. [schild/](../schild/), [radar/](../radar/), [hangar/](../hangar/) und [drohnen/](../drohnen/) enthalten eigenständige Darstellungen. Sie sind keine geprüften, bereits passenden Aufnahmen für den Außenrumpf. [ship_interiors_10_pngs/](../ship_interiors_10_pngs/) liefert Raumansichten. Diese ersetzen keine Außenmodule.

### Derzeitige Montagepositionen

Werte aus dem aktuellen Code. UV beziehen sich auf den jeweils alpha-beschnittenen Rumpf. Die Antriebsposition ist der vorhandene Körperanker in WERFT_LAYOUT, keine Düsenspitze. Die Winkel sind die gespeicherten Ruhe­winkel der Hauptkanone in Bildschirmkoordinaten.

| Rumpf | Kanone UV | Winkel | Antrieb UV | Ansicht laut Code |
| --- | --- | --- | --- | --- |
| 1 | 0,60 / 0,46 | 24° | 0,095 / 0,165 | schräg |
| 2 | 0,59 / 0,44 | 23° | 0,075 / 0,145 | schräg |
| 3 | 0,63 / 0,45 | 19° | 0,055 / 0,130 | schräg |
| 4 | 0,62 / 0,43 | 20° | 0,060 / 0,165 | schräg |
| 5 | 0,62 / 0,43 | 20° | 0,080 / 0,145 | schräg |
| 6 | 0,60 / 0,42 | 21° | 0,075 / 0,125 | schräg |
| 7 | 0,62 / 0,43 | 31° | 0,045 / 0,295 | schräg |
| 8 | 0,63 / 0,44 | 30° | 0,045 / 0,295 | schräg |
| 9 | 0,61 / 0,42 | 32° | 0,045 / 0,295 | schräg |
| 10 | 0,58 / 0,43 | 35° | 0,060 / 0,330 | schräg |
| 11 | 0,66 / 0,49 | 8° | 0,060 / 0,360 | spaet |
| 12 | 0,67 / 0,48 | 10° | 0,055 / 0,360 | spaet |

Die bestehenden Werte sind Ausgangspunkte für die Prüfung, keine automatisch gültigen Montagepunkte auf neu gezeichneten Rümpfen. Die heutigen Waffenmanifeste enthalten zusätzlich Pixelanker und individuelle Skalierungen pro Rumpf. Bei einer Umstellung muss eine einzige Quelle die aktiven Aufnahmen vorgeben. Pixelanker sind dabei in das gemeinsame Rumpfkoordinatensystem umzusetzen und mit der sichtbaren Befestigung abzugleichen.

## 8. Umstellungsfolge und Abnahme

1. Rumpf 1 als Referenz für getrennte Ebenen produzieren. Eine Kanone und einen Antrieb über vorhandene Metadaten anbinden. Werft und Kampf mit identischer Pose vergleichen.
2. Rumpf 3 und 6 als frühe Varianten prüfen. Anschließend Rumpf 7–10 wegen der veränderten Heckpositionen und Proportionen einzeln vermessen.
3. Rumpf 11 als Referenz der späten Ansicht ausarbeiten. Rumpf 12 mit eigener Deck- und Antennenanordnung anschließen. Für beide Ansichten alle vorhandenen Kanonen und Antriebe prüfen.
4. Die verbleibenden Rümpfe 2, 4 und 5 anhand der frühen Referenz fertigstellen. Für alle zwölf leere und bestückte Aufnahmen sowie Masken mit gleicher Skalierung vergleichen.
5. Sichtbare Erweiterungspunkte erst danach als getrennte Grafiken ergänzen. Integration je Ausbauzustand prüfen, ohne Kampfbedeutung aus bloßer Dekoration abzuleiten.

Abnahme je Rumpf

- Keine doppelt eingemalte Waffe, Düse oder Antenne, keine abgeschnittenen Bildteile und keine sichtbaren Lücken an der Montage.
- Die Mündung bleibt beim Zielen, Rückstoß und Framewechsel auf dem sichtbaren Rohr. Schussursprung und Effekt stimmen überein.
- Das Gehäuse bleibt bei allen Flammen- und Glow-Frames fest am Heck. Die Flamme zeigt nach hinten.
- Werft und Kampf zeigen dieselben relativen Größen und Überdeckungen bei unterschiedlichen Auflösungen. Prüfbilder beider Ansichten und ein kurzer Bewegungsclip gehören zur späteren Integration.
- Kollisionsflächen, Schadenswerte, Freischaltungen, Kosten und Speicherstände bleiben unberührt.

Dieser Standard legt den Zielaufbau fest. Die vollständige Neubearbeitung der zwölf Rümpfe, neue Masken und die Umstellung des Renderers sind noch offen.

## 9. Rumpf-Modul-Kompatibilität

Die verbindliche Konzeptgrundlage für SHP-02 bis SHP-05 steht in der [Kompatibilitätsmatrix](SHP_01_RUMPF_MODUL_KOMPATIBILITAET.md). Sie enthält die acht Modulgrenzen je Rumpf, die vorgeschlagenen Rumpfvoraussetzungen, den reduzierten Grafikumfang, die gestaffelten Interior-Zugänge und die verlustfreie Behandlung vorhandener Profile. Die Kaufregeln bleiben bis zu einer eigenen Umsetzung unverändert.

## 10. Archivierung ersetzter Schiffsgrafiken

Die SHP-Etappen bewahren aktive Originalgrafiken an ihren bisherigen Orten, solange Laufzeit, Fallbacks, Tests oder Produktionswerkzeuge sie benötigen. Die endgültige Archivierung folgt auf die Abnahme der neuen Renderer in SHP-05/06.

Das zentrale [Archivmanifest](../asset_archive/legacy_ship_assets/manifest.json) erfasst Herkunft, Rolle und Prüfsumme. Bei einer späteren Verschiebung werden alter und neuer Pfad sowie die geprüften Abhängigkeiten dokumentiert. Die Zielgruppen heißen `hulls/`, `weapons/`, `engines/` und `effects/`.

Identische Dateien dürfen erst nach einer Prüfung aller Referenzen zusammengeführt werden. Einzigartige Originale bleiben erhalten. Leere Verzeichnisse können nach erfolgreicher Abnahme entfernt werden.

Das Spiel lädt das Archiv niemals automatisch. Spätere Android-Pakete müssen `asset_archive/**` ausschließen. Die Vorgabe gilt für alle folgenden SHP-Etappen und wird unter TEC-01 in der Master-Roadmap geführt.

## 11. Räumliche Perspektive und Referenzen für SHP-04/05

Die verbindliche räumliche Ansicht zeigt Bug rechts vorn und Heck links hinten. Die Drehung um die vertikale Achse liegt gestalterisch bei ungefähr 15–25° gegenüber der Seitenansicht. Die sichtbare Bildachse ist die Projektion dieser Ansicht und kann je Rumpf variieren. Die Angabe bezeichnet keinen Drehwinkel einer PNG-Datei.

Die historischen Laufzeitreferenzen stammen aus [fortress_2d.py](../fortress_2d.py) und [main.py](../main.py), die ship_lvl_<Stufe>.png aus fortress/ laden. Das [Archivmanifest](../asset_archive/legacy_ship_assets/manifest.json) führt sie als runtime_or_fallback. Für die Perspektivkontrolle dienten insbesondere:

- [R08](../fortress/ship_lvl_8.png) — ca103a89cd4e090f2f50817e69187426097ef550d12fe4f238f08831d3a99e51
- [R11](../fortress/ship_lvl_11.png) — 5acf07dcb98c8c85c5262f9ec73df6a0da126ea53ea08a43b1bfe7eccdfe0722
- [R12](../fortress/ship_lvl_12.png) — 0cd31f105bccd164c5596b5eecc4d24aada2a9f49e06451753dc1aa26ad5524d

Die zwölf SHP-02-Rümpfe bleiben die geometrische Vorgabe. Gehäuse, Düsen und Ausstoß müssen dieselbe räumlich projizierte Längsachse teilen. Die Ausstoßrichtung beginnt an der jeweiligen sichtbaren Düsenöffnung. Vordergrundpanzerung verdeckt die Montagekante. Eine freie Skalierung der Gehäuse zur Kaschierung von Spalten ist ungeeignet.

Die [V2-Vorschau](../artifacts/SHP04_05_REVISION_V2/README.md) dokumentiert die neuen perspektivischen Bildvorlagen, die technischen Effektanpassungen und die drei Referenzkompositionen. Die in der Vorschau verwendeten Bildschirmachsen sind Annäherungen an die sichtbaren Rumpfachsen. Die aktive Renderer-Konfiguration bleibt bis zur visuellen Freigabe unverändert.
