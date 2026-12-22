# Corridor Slayer · Produktionsbericht

13 Gegner · 65 Körperanimationen · 4 Effekte. PNG mit Alphakanal. Reihenweise von links oben lesen. Framezählung ab 1. Angriff 1–4 Vorbereitung, 5–10 Aktion, 11–16 Erholung. Die Zeitpunkte sind für die Spielintegration vorgesehen. Die Engine übernimmt den Weg zum Ziel. Geschosse beim Ablösen einmal erzeugen und beim Kontakt durch den stationären Einschlag ersetzen.

Die Zahlen geben belegte Rasterzellen an. Das bestätigt keine eindeutigen Einzelposen. Alle Dateien wurden erzeugt. Eine abschließende Spielprüfung auf nahtlose Loops, gleichmäßige Anker, Farbsaum und exakte Vorlagentreue steht aus. Zellmaße können zwischen Animationen abweichen. Vor der Wiedergabe auf die gleiche Körpergröße skalieren.

## enemy_brute

Schwerer Schubflug. Rammstoß mit beiden roten Spitzen. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Auslenkung der Türme gering.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 459 × 234 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 374 × 284 |
| idle.png | 16 | 4 × 4 | 477 × 255 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_carrier

Triebwerksflug. Rotspitzige Rakete aus dem Seitenmagazin. Freigabe in Frame 8. Separate Effekte für Flug und Einschlag.

Manuell prüfen – Rakete im Körperbild klein. Letzter Einschlag sehr schwach (Alpha maximal 22 von 255).

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 473 × 234 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 456 × 234 |
| fx_impact.png | 16 | 4 × 4 | 328 × 324 |
| fx_projectile.png | 16 | 4 × 4 | 328 × 323 |
| idle.png | 16 | 4 × 4 | 456 × 234 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_crystal

Schwebende Splitter. Linker Kristall schwenkt zum Stich aus. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Spitze im Angriff und Lichtsaum beim Treffer prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 330 × 323 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 316 × 336 |
| idle.png | 16 | 4 × 4 | 330 × 322 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_eye

Schweben mit Tentakelwellen. Oberer Tentakel peitscht nach links. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Tentakelabstände in idle und move prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 465 × 234 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 374 × 285 |
| idle.png | 16 | 4 × 4 | 328 × 324 |
| move.png | 32 | 8 × 4 | 237 × 234 |

## enemy_hive

Gleitflug mit seitlichen Segmenten. Rumpf dreht zum Bugstoß ein. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Angriff ähnelt der Flugbewegung.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 345 × 324 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 326 × 326 |
| idle.png | 16 | 4 × 4 | 328 × 324 |
| move.png | 32 | 8 × 4 | 236 × 234 |

## enemy_husk

Schwerer Gleitflug. Panzerstoß mit dem Bug. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Stoß zu schwach ausgeprägt, kein klarer Teleskophub.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 329 × 324 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 374 × 284 |
| idle.png | 16 | 4 × 4 | 374 × 284 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_interceptor

Flug mit Doppelantrieb. Schräger Schnitt mit der Flügelspitze. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Flügelwinkel und Schubwechsel prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 374 × 284 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 374 × 284 |
| idle.png | 16 | 4 × 4 | 374 × 284 |
| move.png | 32 | 8 × 4 | 284 × 193 |

## enemy_lancer

Schrägflug. Bug richtet sich für einen Lanzenstoß aus. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Licht an der Spitze prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 328 × 324 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 328 × 324 |
| idle.png | 16 | 4 × 4 | 324 × 328 |
| move.png | 32 | 8 × 4 | 235 × 234 |

## enemy_medusa

Schweben durch Glockenkontraktion. Zwei Tentakel schlagen nach links. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Lange Spitzen und Leuchtsaum kontrollieren.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 456 × 235 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 328 × 324 |
| idle.png | 16 | 4 × 4 | 328 × 324 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_shard

Schubflug mit Rollbewegung. Grüner Kristallsplitter aus der Spitze. Freigabe in Frame 8. Separate Effekte für Flug und Einschlag.

Manuell prüfen – Kleiner Splitter im Körperbild, Übergang zum Flug prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 336 × 324 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 328 × 324 |
| fx_impact.png | 16 | 4 × 4 | 329 × 323 |
| fx_projectile.png | 16 | 4 × 4 | 374 × 284 |
| idle.png | 16 | 4 × 4 | 328 × 324 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_skitter

Wendiger Gleitflug. Schräger Stich mit der rosa Bugspitze. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Antrieb während der Erholung prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 374 × 284 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 328 × 324 |
| idle.png | 16 | 4 × 4 | 374 × 284 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_stalker

Bodengang. Sichelklaue holt aus und schlägt nach links unten. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Fußkontakt und Wechsel der Beine prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 376 × 284 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 374 × 284 |
| idle.png | 16 | 4 × 4 | 374 × 284 |
| move.png | 32 | 8 × 4 | 234 × 234 |

## enemy_wraith

Gleitflug mit violettem Schweif. Phasensprint mit Nachbild. Kontakt in Frame 8. Kein separater Effekt.

Manuell prüfen – Schweif und Übergang zur Ruhe prüfen.

| PNG | Frames | Raster | Zelle in px |
|---|---:|---|---|
| attack.png | 16 | 4 × 4 | 386 × 284 |
| damage_taken.png | 8 | 4 × 2 | 456 × 456 |
| death.png | 16 | 4 × 4 | 328 × 324 |
| idle.png | 16 | 4 × 4 | 374 × 284 |
| move.png | 32 | 8 × 4 | 255 × 234 |
