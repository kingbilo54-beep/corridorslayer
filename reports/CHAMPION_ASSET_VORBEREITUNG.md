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

### Verbindlicher Standard für CHM-01 bis CHM-05 und CHM-08

Der Standard gilt für Ingenieur, Lyra, Nova und jeden zukünftigen Champion. Die Bestandsaufnahme oben beschreibt den früheren Prüfstand. Die Manifeste in `champions/<id>/new_asset/` dokumentieren Produktionsziele mit Status `planned`. Sie bestätigen weder eine Lieferung noch die Integration ins Spiel.

**Freigabe.** Das freigegebene Lyra-Masterbild ist die verbindliche Stilreferenz. Maßgeblich ist die semi-realistische, stilisierte, handgemalte Verbindung von Dark Fantasy und Science-Fiction mit klaren Formen und mehrschichtiger Schattierung. Jeder Champion erhält ein eigenes Design, eine erkennbare Silhouette und individuelle Fähigkeitseffekte. Stilgerechte, bereits freigegebene Masterbilder und Porträts bleiben erhalten. Zuerst nur das Masterbild zur visuellen Freigabe vorlegen. Erst danach die übrigen Assets anhand genau dieser Fassung produzieren.

### Animationsrichtwerte

| Sequenz | Frames | FPS | Dauer | Wiedergabe |
| --- | ---: | ---: | ---: | --- |
| Idle | 32 | 12 | 2,67 s | nahtlose Schleife |
| Buff- oder Heilungsaktivierung | 32 | 16 | 2 s | einmalig |
| Aufstieg | 24 | 16 | 1,5 s | einmalig |
| Luftangriff | 32 | 16 | 2 s | einmalig |
| Landung | 24 | 16 | 1,5 s | einmalig |
| Projektil oder Energieübertragung | 24 | 16 | 1,5 s | je Auslösung |
| Einschlag oder Fähigkeitseffekt | 24 | 16 | 1,5 s | je Auslösung oder Schleife bei anhaltender Wirkung |
| Beschwörungseffekt | 48 | 16 | 3 s | einmalig |

Die Werte gelten pro Sequenz. Nach visueller Prüfung dürfen Framezahl und FPS angepasst werden. Grund und tatsächliche Werte im Manifest festhalten. Animationen können überlappen. Ihre Gesamtdauer bestimmt weder Abklingzeit noch Zeitpunkt oder Dauer einer Spielwirkung.

### Rollen und Produktionspläne

**Support** zeigt Vorbereitung, erkennbare Aktivierung, Energie- oder Signalübertragung, sichtbare Wirkung am Spielerschiff und ruhige Rückkehr ins Idle. **Offensive** zeigt Vorbereitung, Aufstieg, Luftangriff, Projektil oder direkte Schadenswirkung, Einschlag und Rückkehr mit Landung. Für jede neue Figur zuerst die reale Fähigkeit und ihr Ziel bestimmen, dann die passenden Phasen wählen. Passive Sammlungsboni lösen allein keine aktive Sequenz aus.

| Produktionsplan | Abnahme anhand der [Registry](../champions/registry.json) |
| --- | --- |
| [Ingenieur](../champions/ingenieur/new_asset/effects/README.md) · Support | Feld-Reparatur mit aktivierter Hand, ausfahrenden Werkzeugarmen, Drohnen und türkis-amberfarbenem Energiestrahl. Rekonstruktion an der Schiffshülle zeigt die sofortige Heilung von 12 % der maximalen Hülle. |
| [Lyra](../champions/lyra/new_asset/effects/README.md) · Support | Visier und Kristalle richten sich aus. Ein Scan überträgt die Zielinformationen. Zielring mit freier Mitte und sichtbare Aura am Spielerschiff zeigen +25 % Krit-Chance für 6 s. Kein eigener Schaden oder Heilimpuls. |
| [Nova](../champions/nova/new_asset/effects/README.md) · Offensive | Plasmakanone vorbereiten, aufsteigen, in der Luft ausrichten und feuern. Plasmaprojektil und Einschlag kennzeichnen das vorderste Ziel mit vierfachem Kanonenschaden. Kontrolliert zurückkehren, landen und ins Idle übergehen. |

### Produktion und Sichtprüfung

1. Hauptposen und Übergänge festlegen. Danach natürliche Beschleunigung, Abbremsen und flüssige Zwischenframes ausarbeiten. Ausrüstung eigenständig und koordiniert bewegen. Keine künstlich vervielfältigten Frames und keine bloße Verschiebung der Gesamtfigur.
2. Anatomie, Maßstab, Anker und Dreiviertelansicht nach rechts stabil halten. Flugbahn und Standanker getrennt behandeln. In **jedem Ganzkörperframe** links und rechts jeweils mindestens 10 % der Zellbreite, oben und unten jeweils mindestens 10 % der Zellhöhe vollständig transparent halten. Ausrüstung, Kleidung und Leuchten mitzählen. Keine abgeschnittenen Elemente, Farbsäume oder gemalten Schachbrettmuster.
3. Pro Animation ein eigenes RGBA-PNG-Spritesheet mit gleich großen Zellen und eine gleichnamige GIF-Vorschau unter `previews/` liefern. Statische Dateien sind `master.png` und `portrait.png`. Für Effekte gilt der Unterordner `effects/`. Das Raster wird zeilenweise von links oben gelesen, ohne Zwischenräume.
4. In `metadata.json` tatsächliche Dateipfade, Bild- und Zellmaße, Raster (Spalten × Zeilen), Reihenfolge, Framezahl, FPS, Framedauer in ms (1000 / FPS), Schleifenverhalten und normierte Anker je Zelle ab links oben erfassen. Bei gerichteten Effekten Start- und Zielanker angeben. Planwerte vor Abnahme mit den Exporten abgleichen.
5. Alle Frames auf hellem und dunklem Grund sowie die komplette Sequenz in Originalgeschwindigkeit prüfen. Schleifenübergang, Bewegungsfluss, Standfestigkeit und Lesbarkeit am Schiff kontrollieren. Die Vorschau darf zur Prüfung wiederholen, auch wenn der Spieleffekt einmalig läuft.

## Spätere Renderer-Anbindung

1. Einen separaten, größenbegrenzten Ladecache für freigegebene Manifeste einführen. Animationssheets und skalierte Frames nur für die aktuelle Ansicht oder Aktion bei Bedarf laden, bei erreichtem Speicherlimit die am längsten ungenutzten Einträge verwerfen und Frame-Zellen aus den Metadaten lesen. Das bestehende Registry- und Fallback-Verhalten für unvollständige Pakete beibehalten.
2. Im Beschwörungs- und Sammlungsrenderer Ganzkörper und Porträt getrennt auflösen. Das Porträt proportional in die Zielkarte einpassen. Auswahl und Zugänglichkeit bleiben unverändert.
3. Für eine spätere Kampfvisualisierung die vorhandenen Fähigkeitsereignisse als Auslöser verwenden. Animationen und Effekte dürfen Schadensberechnung, Abklingzeit oder Heilung nicht verändern. Da derzeit keine Figuren im Kampffeld gezeichnet werden, muss die spätere Platzierung gesondert entschieden werden.
4. Vor Freigabe PNG-Transparenz, Frame-Grenzen, Anker, Schleifen und Lesbarkeit bei kleinen Größen visuell abnehmen. Der Validator prüft Metadaten und optional PNG-Header und Maße. Er ersetzt keine Sichtprüfung der Freistellung oder Bewegung.

Die isolierte Prüfung läuft mit `python tools/validate_champion_visuals.py`. Nach Lieferung aller Bilder prüft `python tools/validate_champion_visuals.py --require-assets` zusätzlich ihre PNG-Header und Abmessungen. Zusätzliche Körperphasen wie `ascent` und `landing` separat prüfen, da der bisherige Validator nur Master, Porträt, Idle, Ability und die Effektliste erfasst. Die zweite Prüfung ist für die geplanten Pakete noch nicht erfüllt.
