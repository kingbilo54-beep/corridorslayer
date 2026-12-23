# Champion-Grafiken – Bestandsaufnahme und Produktionsvorbereitung

## Umfang

Die Registry enthält Ingenieur, Lyra und Nova. Nur diese drei sind derzeit über `rpg_config.HEROES` als Champions registriert. Die Bestandsaufnahme umfasst die vorhandenen Figurenordner, gemeinsame Beschwörungseffekte und die tatsächlichen Ladepfade. Die neuen Manifeste sind Produktionsvorgaben. Der produktive Renderer und die Registry bleiben unverändert.

## Tatsächliche Verwendung

| Ansicht | Aktueller Pfad und Verhalten |
| --- | --- |
| Beschwörung | `Game._draw_summon_ceremony()` lädt beim Aufdecken `SummonSystem.sprite()` und damit `figure.png` aus der Registry. Ergebnis-Karten bevorzugen `portrait.jpg`, bei fehlendem Porträt folgt das Figurensprite. |
| Sammlung | Karten verwenden `sprite()`, die große Ansicht verwendet `portrait()` mit Figuren-Fallback. Nicht besessene Karten werden abgeblendet. |
| Auswahl | Die Sammlung und die aktive Teamleiste bilden die Auswahl. Die Leiste nutzt Porträts, ersatzweise Figuren. Ausrüstung und Wechsel benutzen die vorhandene `SummonSystem`-Logik. |
| Kampf | Die ausgerüsteten Champions liefern Werte und Fähigkeiten. Das HUD zeigt Namen beziehungsweise Fähigkeiten und Abklingzeiten. Es wird kein Champion-Körper-Spritesheet abgespielt. Ingenieur zeigt Heilungsfeedback, Lyra setzt den Krit-Buff, Nova erzeugt am Ziel Schadenszahl und Partikel. Die Effekte stammen aus dem bestehenden Kampfcode. |

Die vier Wege wurden mit isolierten temporären Daten im echten Pygame-Zeichenpfad gerendert. Die Beschwörungsauflösung, Ergebnis-Karte, Sammlung und Teamleiste wurden für alle drei Figuren angesehen. Im gerenderten Kampf waren die drei Fähigkeitsplätze sichtbar. Eine neue Animation oder ein tatsächlicher spielerischer Kampftest ist damit nicht bestätigt. Die vorhandenen Bildschirmaufnahmen liegen nur in der lokalen temporären Prüfumgebung.

## Figurenbestand

| Champion | Registriert und tatsächlich geladen | Weitere vorhandene Dateien und Befund |
| --- | --- | --- |
| Ingenieur | `figure.png` 263 × 573 RGBA, `portrait.jpg` 900 × 600 RGB | `attack.jpg` 900 × 600 und `skill_icon.png` 413 × 406 sind nicht im aktiven Figurenpfad. In der Aufdeckung ist ein helles Schachbrett zwischen den Beinen sichtbar. Die Figur enthält am rechten Rand zudem angeschnittene Elemente und Schrift. Eine saubere Freistellung und Randkontrolle sind nötig. |
| Lyra | `figure.png` 246 × 465 RGB, `portrait.jpg` 809 × 490 RGB | `figure.png` enthält vollständig deckende Bildfläche und zeigt einen engen Ausschnitt statt einer Ganzkörperfigur. Die Aufdeckung zeigt deshalb ein sichtbares Rechteck. Es fehlen eine freigestellte Ganzkörperfigur und individuelle Animationsframes. |
| Nova | `figure.png` 230 × 556 RGBA, `portrait.jpg` 900 × 600 RGB | `idle.png` 231 × 555, `attack.png` 780 × 555, `special.png` 466 × 549 und `skill_icon.png` 900 × 600 werden vom Figurenpfad nicht geladen. Die vorhandenen Dateien sind jeweils Einzelbilder, keine nachgewiesenen Frame-Raster. `idle.png` ist visuell ähnlich zur Figur, aber kein identisches Duplikat. |

`figure.png` und `portrait.jpg` sind statisch. Die Porträts enthalten Hintergründe und werden als opake Flächen geladen. `sprite()` skaliert registrierte Figuren proportional in die angeforderte Größe. Fehlt die Figur, wird zunächst ein vorhandenes `summon/units`-Sprite versucht, danach gegebenenfalls ein prozeduraler Ersatz. Bei fehlendem Porträt wird `sprite()` verwendet. Die Bildcaches sind nach Schlüssel und Größe organisiert, derzeit ohne feste Obergrenze.

## Lokal hinzugekommene Kandidaten

Unter `champions/ingenieur/new_asset/` lagen bei der abschließenden Prüfung zusätzliche, unversionierte Bilddateien vor. Sie wurden weder verändert noch in diesen Commit aufgenommen.

| Datei | Gemessene Größe | Vorläufiger Befund |
| --- | --- | --- |
| `master.png` | 1254 × 1254 RGB | Ganzkörperentwurf mit deckendem grauem Hintergrund. |
| `portrait.png` | 1254 × 1254 RGBA | Porträtkandidat. Zielausschnitt und Transparenz prüfen. |
| `idle.png` | 3072 × 1536 RGBA | Bildinhalt passt zu einem möglichen 4 × 2-Raster mit 768 × 768 pro Zelle. |
| `repair_beam.png` | 3072 × 384 RGBA | Mögliches 8 × 1-Raster mit 384 × 384 pro Zelle. |
| `repair_drone.png` | 1280 × 640 RGBA | Mögliches 4 × 2-Raster mit 320 × 320 pro Zelle. |
| `repair_impact.png` | 1536 × 768 RGBA | Mögliches 4 × 2-Raster mit 384 × 384 pro Zelle. Die letzte Zelle ist bei dieser Aufteilung leer. |

Die Raster sind aus Bildinhalt und Abmessungen abgeleitet. Framezeiten, Reihenfolge und Anker sind noch zu bestätigen. Eine `ability.png` wurde lokal nicht gefunden. Die Kandidaten weichen von den geplanten Zielmaßen und Effektpfaden ab. Die Manifeste bleiben Produktionsvorgaben, bis die Kandidaten geprüft und ihre tatsächlichen Werte eingetragen sind.

## Weitere Materialien

- `champions/kuroi/` enthält acht JPGs mit Posen, Icon und Fähigkeitsmotiven. `champions/luna/` und `champions/solaris/` enthalten je sieben JPGs. Diese drei Namen stehen nicht in der Registry. Die Bilder sind visuelle Entwürfe mit deckendem Hintergrund und keine transparenten Animationssheets. Sie bleiben erhalten und sind im aktuellen Champion-System nicht spielbar.
- `champions/summon_fx/` enthält 37 gemeinsame Bilder. `ceremony_assets()` liest die beiden Hintergründe, gegebenenfalls den Hintergrund-Fallback, die Kapseln `cap_epic_b`, `cap_normal_a` und `cap_normal_b`, `ep_04` bis `ep_07`, `ep_21` bis `ep_24` und `ep_17`. Bei der epischen Kapsel wird eine Spiegelung verwendet. Die übrigen 22 Dateien werden in diesem Ladepfad nicht benötigt. Das allein ist kein Nachweis, dass sie gelöscht werden können.
- Die vorbereiteten `new_asset/`-Verzeichnisse liegen außerhalb der produktiven Registry. Es wurden keine vorhandenen Bilder ersetzt, gelöscht oder verschoben. Die Dateinamen der späteren PNGs sind vorgesehen, soweit die Kunstdateien noch fehlen.

## Produktionsvorgaben

Je registriertem Champion liegen `metadata.json` und eine Anleitung in `effects/` unter `champions/<id>/new_asset/`. Der Status ist `planned`. Die Angaben sind Zielwerte und keine Messung fertiggestellter Animationen.

| Datei | Empfehlung | Verwendung |
| --- | --- | --- |
| `master.png` | 1536 × 2048, transparentes RGBA | Ganzkörperillustration mit vollständig sichtbarer Silhouette und etwas Rand. |
| `portrait.png` | 768 × 768, RGBA | Gesicht und Oberkörper, ruhiger Ausschnitt für kleine Karten und die Sammlung. |
| `idle.png` | 512 × 512 je Frame, 8 Frames, Raster 4 × 2, 12 FPS, Schleife | Gleichmäßiger Zyklus mit stabiler Standposition. Gesamtbild 2048 × 1024. |
| `ability.png` | 512 × 512 je Frame, 12 Frames, Raster 4 × 3, 20 FPS, einmalig | Vorbereitung, Aktion und Rückkehr. Gesamtbild 2048 × 1536. |
| `effects/*.png` | 256 × 256 je Frame, zunächst 8 Frames, Raster 4 × 2, 20 FPS | Individuelle visuelle Rückmeldung, getrennt vom Körper. Bei größeren Effekten die Zielgröße im Manifest anpassen. |

Für die drei Figuren ist eine konsistente Dreiviertelansicht nach rechts vorgesehen, passend zur Blickrichtung des Spielerschiffs. Porträts dürfen frontal bleiben. Die Bildmitte der Figur und der Standanker müssen zwischen Frames stabil sein. Alle Koordinaten beziehen sich normiert auf die jeweilige Frame-Zelle, mit Ursprung oben links. Die empfohlenen Körperanker liegen bei `[0.5, 0.88]`, der Effektanker bei `[0.5, 0.5]`. Frames liegen zeilenweise ohne Zwischenräume. Transparente Ränder müssen Platz für Bewegung lassen und dürfen keine Schachbrettmuster enthalten. Bei sehr kleinen Karten ist eine eigene lesbare Porträtkomposition wichtiger als zusätzliche Details.

Für Ingenieur ist ein Reparaturimpuls, für Lyra ein Ziel-Overlay und für Nova ein Plasma-Einschlag als Effektmotiv vorgeschlagen. Sie illustrieren vorhandene Fähigkeiten und ändern deren Wirkung nicht. Weitere Effektblätter können später mit eigener Geometrie im Manifest ergänzt werden.

## Spätere Renderer-Anbindung

1. Einen separaten, größenbegrenzten Ladecache für freigegebene Manifeste einführen. PNGs erst bei Bedarf laden und Frame-Zellen aus den Metadaten lesen. Das bestehende Registry- und Fallback-Verhalten für unvollständige Pakete beibehalten.
2. Im Beschwörungs- und Sammlungsrenderer Ganzkörper und Porträt getrennt auflösen. Das Porträt proportional in die Zielkarte einpassen. Auswahl und Zugänglichkeit bleiben unverändert.
3. Für eine spätere Kampfvisualisierung die vorhandenen Fähigkeitsereignisse als Auslöser verwenden. Animationen und Effekte dürfen Schadensberechnung, Abklingzeit oder Heilung nicht verändern. Da derzeit keine Figuren im Kampffeld gezeichnet werden, muss die spätere Platzierung gesondert entschieden werden.
4. Vor Freigabe PNG-Transparenz, Frame-Grenzen, Anker, Schleifen und Lesbarkeit bei kleinen Größen visuell abnehmen. Der Validator prüft Metadaten und optional PNG-Header und Maße. Er ersetzt keine Sichtprüfung der Freistellung oder Bewegung.

Die isolierte Prüfung läuft mit `python tools/validate_champion_visuals.py`. Nach Lieferung aller Bilder prüft `python tools/validate_champion_visuals.py --require-assets` zusätzlich ihre PNG-Header und Abmessungen. Die zweite Prüfung ist für die geplanten Pakete noch nicht erfüllt.
