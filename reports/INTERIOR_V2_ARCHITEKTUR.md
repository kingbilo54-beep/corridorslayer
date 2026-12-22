# Interior V2 – Schiffsmap und Zugänge

## Umsetzung

Die Werft öffnet ab R8 die Schiffsmap. Die Karte verwendet die modularen
Rumpfebenen und einen perspektivischen Deckschnitt. Raumflächen, Verbindungen
und Eingabeflächen teilen dieselbe Geometrie. Gesperrte Räume zeigen ihre
Rumpfstufe. Bei R8–R12 wechselt die sichtbare Rumpfform mit dem Schiff.

Die Raumstaffelung steht zentral in [fortress_room_system.py](../fortress_room_system.py).
R8 öffnet Korridor, Verbindungsknoten, Kommando, Hangar und Beschwörung.
R9 ergänzt Forschung und Navigation, R10 Fertigung und Verteidigung,
R11 Reaktor und Quartiere. R12 erlaubt die letzte Stufe der drei
bestehenden funktionalen Raumreihen. Frühere Preise, Effekte und
Kampagnenanforderungen bleiben bestehen. Die Kaufprüfung verwendet den
gleichen erhöhten Rumpfbedarf wie die Vorschau.

Ein bereits ausgebauter Raum bleibt auf einem älteren kleinen Rumpf
zugänglich. Bestehende Ränge werden unverändert geladen. Solche Profile
sehen bei Bedarf eine als R8-Planansicht gekennzeichnete Karte. Für den
nächsten Rang gelten die vorhandenen Bedingungen und die R12-Anforderung
für den letzten Rang. Die bisherige Beschwörung bleibt auch über das
Hauptmenü erreichbar und verwendet denselben Systemzustand. Von der
Kammer führt Zurück zur Schiffsmap.

## Bestand und Darstellung

| Bereich | Vorhandene Darstellung und Funktion |
| --- | --- |
| Korridor und Verbindungsknoten | Zwei PNG-Szenen zur Navigation |
| Kommando, Forschung, Fertigung | Je vier PNG-Stufen. Bestehende Raumränge liefern Intel, Scan und Reparaturzellen |
| Hangar, Quartiere | Je eine PNG-Szene. Die vorhandenen Schiffssysteme bleiben unverändert |
| Navigation, Verteidigung, Reaktor | Je vier vorhandene PNG-Stufen. Der Zugang verwendet die Grundszene, weitere Raumfunktionen bleiben offen |
| Beschwörung | Bestehender Beschwörungs- und Sammlungsbildschirm mit gekennzeichnetem, programmatisch gezeichnetem Kammerprototyp |

Die PNG-Szenen unter ship_interiors_10_pngs bleiben unverändert. Die
Kammer und der Deckschnitt sind Prototypen. Die bestehenden Raumszenen
behalten ihre Bildproportionen und die vorhandenen animierten Lichtakzente.

## Außenanker

[fortress_map.py](../fortress_map.py) ordnet jedem Raum einen lokalen
Rumpfanker zu. [modular_ship_renderer.py](../modular_ship_renderer.py)
projiziert ihn mit interior_anchor auf die aktuelle Position, Größe und
Drehung des Schiffes. Vorhandene SHP-Reservierungen werden verwendet.
Korridor, Verbindungsknoten, Quartiere und Beschwörung erhalten aus dem
Deckplan abgeleitete Plananker. Die späteren Außengrafiken und sichtbaren
Ausbauüberlagerungen bleiben ausstehend.

## Pygame-Nachweise

Die Aufnahmen stammen aus dem tatsächlichen Renderer mit isolierten
Testprofilen.

- [R8](../artifacts/INTERIOR_V2/visual/R08_schiffsmap.png)
- [R9](../artifacts/INTERIOR_V2/visual/R09_schiffsmap.png)
- [R10](../artifacts/INTERIOR_V2/visual/R10_schiffsmap.png)
- [R11](../artifacts/INTERIOR_V2/visual/R11_schiffsmap.png)
- [R12](../artifacts/INTERIOR_V2/visual/R12_schiffsmap.png)
- [Beschwörungskammer](../artifacts/INTERIOR_V2/visual/R08_beschwoerungskammer.png)
- [Gedrehte Hochformatansicht](../artifacts/INTERIOR_V2/visual/R08_touch_hochformat.png)

Die automatisierten Prüfungen decken R1–R12, direkte gesperrte Zugriffe,
Raumränge, Altprofile, Beschwörung, Zurück-Navigation, Trefferflächen,
Ankertransformationen und gerenderte Auflösungen ab. Geprüft wurden
960 × 540, 1280 × 720 und 540 × 960 über die Landscape-Rotation.
Eine manuelle Touch-Abnahme auf einem Gerät steht aus.

Reproduktion mit `python -B tools/interior_v2_visual.py` und
`python -B tools/interior_v2_suite.py`.

## Abschließende Prüfung

726 von 726 Tests in 72 Testmodulen bestanden. Keine Fehler oder ausgelassenen Tests. Die 11 Interior-V2-Tests prüfen auch das Verlassen der laufenden Beschwörungsanimation per Zurück-Taste. Die Vollsuite verwendet isolierte temporäre Spielstaende.
