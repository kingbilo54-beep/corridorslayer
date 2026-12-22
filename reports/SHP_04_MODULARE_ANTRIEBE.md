# SHP-04 – Modulare Antriebe

## Ergebnis

Fünf eigenständige Antriebsgehäuse, fünf Flammen- und fünf Glow-Sheets liegen getrennt vom aktiven Spielbestand vor. Die Gehäuse wurden mit dem Bildgenerator erstellt und technisch freigestellt. Die Bildvorlagen bleiben unter [sources](../ship_assets/modular_engines_v1/sources/) erhalten. Die Montage verwendet die SHP-02-Rümpfe und SHP-03-Kanonen.

![Alle zwölf Schiffe](../ship_assets/modular_engines_v1/previews/overview.png)

| Motiv | Antriebsstufen | Konstruktion |
| --- | --- | --- |
| 1 | 1–3 | Kompaktes Gehäuse mit einfacher Düse |
| 2 | 4–6 | Verstärkte Düsenfassung und seitliche Kühlung |
| 3 | 7–9 | Freiliegende Energieleitungen und segmentierte Fassung |
| 4 | 10–12 | Mehrlagiger Düsenring und längere Energiekanäle |
| 5 | 13–15 | Mehrstufiger Leuchtring und komplexe Leitungsführung |

Innerhalb eines Motivs steigen die Leuchtakzente um 0, 5 und 10 Prozent. Geometrie, Alpha und Anker bleiben gleich. Die [Produktionsübersicht](../ship_assets/modular_engines_v1/README.md) nennt die Werkzeuge.

## Ebenen und Animation

Jedes Produktionsgehäuse misst 1536 × 1152 Pixel. Die beiden Effekt-Sheets messen je 2048 × 768 Pixel und enthalten acht Frames à 512 × 384 Pixel in vier Spalten und zwei Zeilen. Die Wiedergabe ist als 12-fps-Schleife vorgesehen. Mobile Varianten messen 512 × 384 für das Gehäuse und 1024 × 384 für jedes Sheet mit 256 × 192 Pixeln je Frame.

Die Düse wird aus den lokalen Gehäuseankern in den jeweiligen Rumpfkoordinaten berechnet. Die [Platzierungen](../ship_assets/modular_engines_v1/placements.json) enthalten Produktions- und Mobilkoordinaten, Maßstäbe und die Zulässigkeit. Die zwölf zusätzlichen Aufnahmekanten werden nach der Vordergrundpanzerung gezeichnet. Der [Ebenen- und Effektkatalog](../ship_assets/modular_engines_v1/metadata.json) legt die Reihenfolge fest.

Für normalen Betrieb, Bewegung und Ausweichen sind rein visuelle Skalierungs- und Glow-Werte vorbereitet. Es gibt keine neuen Spielauslöser. Die fünf animierten Vorschauen liegen unter `previews/motif_XX_engine.gif`.

## Prüfung

- Alle 180 Rumpf-Antrieb-Paare wurden zusammengesetzt. Die Matrix erlaubt 103 Paare, 77 weitere zeigen die unveränderte Stufe eines Altprofils.
- Die 60 unterschiedlichen Rumpf-Motiv-Geometrien wurden auf Überdeckung, sichtbaren Düsenanker und Vordergrund geprüft. Stufen innerhalb eines Motivs ändern die Geometrie nicht.
- Raster, Alpha, acht unterschiedliche Frames je Sheet, Schleifen und mobile Ausgaben wurden geprüft. Die GIF-Zeitwerte ergeben zusammen etwa 667 ms pro Schleife.
- Die Gesamtübersicht, R1, R8, R11 und R12, die Effektfolgen sowie die drei visuellen Betriebsarten wurden angesehen. Die tatsächliche Darstellung im produktiven Spiel folgt mit SHP-05.

[Ansichten in Werft- und Kampfgröße](../ship_assets/modular_engines_v1/quality_checks/display_sizes.png) · [Prüfprotokoll](../ship_assets/modular_engines_v1/quality_checks/validation_detail.json) · [Montageprüfung](../ship_assets/modular_engines_v1/quality_checks/mount_validation.json) · [Effektfolgen](../ship_assets/modular_engines_v1/quality_checks/effects_contact.png) · [Betriebsarten](../ship_assets/modular_engines_v1/quality_checks/effect_profiles.png)

## Umfang und Speicher

Für die Antriebe sind 15 Produktions-PNGs und zwölf Aufnahmekanten vorgesehen. Dazu kommen 27 mobile Alternativen, 15 Bildvorlagen, 60 statische Vorschauen und fünf GIF-Vorschauen. Die Prüfblätter zählen nicht zu den Laufzeitgrafiken.

Die 27 Produktions-PNGs benötigen zusammen rund 16,0 MiB auf dem Datenträger, die 27 mobilen Alternativen rund 3,41 MiB. Ein vollständig dekodiertes Motiv mit einer Aufnahmekante benötigt höchstens rund 18,78 MiB RGBA8 beziehungsweise 3,76 MiB mobil. Alle fünf Motive einschließlich aller zwölf Kanten ergeben rund 94,04 MiB beziehungsweise 18,82 MiB dekodiert.

Für SHP-05 umfasst der vorbereitete Grundbestand 85 PNGs mit rund 51,74 MiB PNG-Daten und 557,54 MiB dekodiert. Weitere 25 Kanonen-Feuer- und Effektdateien gehören zu SHP-06. Zusammen ergeben sich 110 Produktions-PNGs mit rund 80,42 MiB PNG-Daten und 755,20 MiB dekodiert. Bei gleichzeitig vollständig geladenen Sheets eines einzelnen Schiffs liegt die Schätzung bei etwa 79,43 MiB. Mit mobilen Antriebsdateien allein sind es etwa 64,41 MiB. Das ist keine Messung des Prozess- oder GPU-Speichers. Weitere mobile Varianten von Rumpf und Kanone sowie temporäre Skalierungsflächen sind hier nicht eingerechnet.

[Speicherprotokoll](../ship_assets/modular_engines_v1/runtime_budget.json) enthält die Einzelwerte je Rumpf. SHP-05 soll den ausgewählten Rumpf und die jeweils aktiven Motive bei Bedarf laden und alte Einträge freigeben. Die vollständige Produktionsbibliothek muss nicht gleichzeitig im Speicher liegen.

## Bestandsschutz

Das [gemeinsame Archivinventar](../asset_archive/legacy_ship_assets/manifest.json) kennzeichnet 94 bisherige Antriebseinträge einschließlich Produktionsreferenzen für die spätere Ablösung. Alle 94 wurden gegen ihre SHA-256-Prüfsummen geprüft. Es wurden keine Originale verschoben oder gelöscht. Die aktiven Pfade in `antrieb/` und `antriebe/Antriebsgrafiken_LVL1-12/ebenen/` bleiben bis zur Renderer-Abnahme erhalten. Die [Android-Ausschlussvorgabe](../asset_archive/legacy_ship_assets/android_release_excludes.txt) muss in einer späteren Paketkonfiguration umgesetzt werden. Eine solche Konfiguration liegt derzeit nicht vor.

SHP-05 bleibt der nächste Schritt. Kaufregeln, Kampfwerte, Bewegungslogik, Spielstände und produktiver Renderer wurden in dieser Etappe nicht geändert.
