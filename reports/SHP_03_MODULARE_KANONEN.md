# SHP-03 – Modulare Kanonenproduktion

## Ergebnis

Die fünf Kanonenmotive liegen in zwei Ansichten vor. Die Produktionsdaten befinden sich getrennt vom aktiven Spielbestand unter [ship_assets/modular_weapons_v1](../ship_assets/modular_weapons_v1/README.md). Der produktive Renderer bleibt bis SHP-05/06 unverändert.

![Kanonen auf allen zwölf Rümpfen](../ship_assets/modular_weapons_v1/previews/overview.png)

## Umfang

| Bestand | PNG | Verwendung |
| --- | ---: | --- |
| Kanonen-Grundbilder | 10 | Fünf Motive, Standard für R1–10 und spät für R11–12 |
| Kanonen-Feuersheets | 10 | Je sechs Frames mit festem Gehäuse und zurücklaufenden Rohren |
| Projektile | 5 | Je Motiv ein transparentes Einzelbild |
| Mündungsfeuer | 5 | Je sechs Frames |
| Einschläge | 5 | Je acht Frames |
| Zusätzliche Aufnahmeüberdeckungen | 12 | Aus den unveränderten Rumpfebenen ausgeschnittene Vorderkanten |

Innerhalb jeder Motivgruppe sieht die Vorschau drei dezente Helligkeitsstufen für cyanfarbene und magentafarbene Leuchtflächen vor. Die 15 Werte stehen in den Metadaten. Die Transparenz und die Mündungsanker bleiben gleich.

Die 35 Produktionsdateien werden durch zwölf kleine Vordergrund-Overlays ergänzt. Die 15 generierten Quellen, Metadaten, Prüfbilder und Vorschauen sind in dieser Zahl nicht enthalten. Die Effektanimationen verwenden ausgeschnittene, skalierte und ausgeblendete Teile der generierten Effektvorlagen. Die Feuerframes verwenden getrennte Rohrbereiche mit mechanischem Rückstoß.

## Zuordnung und Prüfung

| Rumpf | Zulässige Kanone | Zulässige Motive | Ansicht | Vorschau |
| ---: | ---: | --- | --- | --- |
| 1 | 1–1 | 1 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_01/max.png) |
| 2 | 1–3 | 1 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_02/max.png) |
| 3 | 1–4 | 1, 2 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_03/max.png) |
| 4 | 1–5 | 1, 2 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_04/max.png) |
| 5 | 1–6 | 1, 2 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_05/max.png) |
| 6 | 1–7 | 1, 2, 3 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_06/max.png) |
| 7 | 1–8 | 1, 2, 3 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_07/max.png) |
| 8 | 1–9 | 1, 2, 3 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_08/max.png) |
| 9 | 1–10 | 1, 2, 3, 4 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_09/max.png) |
| 10 | 1–11 | 1, 2, 3, 4 | Standard | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_10/max.png) |
| 11 | 1–13 | 1, 2, 3, 4, 5 | Spät | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_11/max.png) |
| 12 | 1–15 | 1, 2, 3, 4, 5 | Spät | [Maximum](../ship_assets/modular_weapons_v1/previews/hull_12/max.png) |

Die Matrix ergibt 92 zulässige numerische Rumpf-Kanonen-Paare und 35 unterschiedliche Rumpf-Motiv-Paare. Ohne die Grenzen wären es 180 numerische Paare. Die 88 darüberliegenden Paare wurden als Altprofil-Ansichten geprüft. Ihr gespeicherter Ausbau bleibt erhalten. Die Vorschau wählt das Motiv aus der tatsächlichen Kanonenstufe.

Für jeden Rumpf sind Mindest- und Maximalansicht sowie Werft- und Kampfgröße unter `previews/hull_XX/` abgelegt. Für R1–11 liegt zusätzlich `legacy_K15.png` vor. Die fünf GIFs `previews/motif_XX_fire.gif` zeigen die Feuerfolge. [Metadaten](../ship_assets/modular_weapons_v1/metadata.json) enthalten Raster, Zeitwerte, Montageanker, Mündungen und Rückstoßpositionen. [Platzierungen](../ship_assets/modular_weapons_v1/placements.json) erfassen alle 180 Fälle.

Die Rumpfdateien unter `ship_assets/modular_v1/` bleiben unverändert. Die ergänzenden Ausschnitte unter `mounts/hull_XX/` schließen die vordere Aufnahmekante. Ihre Metadaten geben den Ursprung auf der 2048 × 1536 großen Rumpf-Leinwand an. Die Ebenenfolge lautet Rumpf, Aufnahme, Kanone, Vordergrundpanzerung, Aufnahmekante und Mündungseffekte.

## Abnahme

Der technische Prüflauf meldet 20 Waffen-PNGs, 15 Effekt-PNGs, zwölf Überdeckungen, 60 Kanonen- und 70 Effektframes. Er rendert 180 Platzierungen und prüft Raster, Transparenz, unterschiedliche Rückstoßframes, sichtbare Mündungen, Überdeckung und Leinwandgrenzen. [Prüfprotokoll](../ship_assets/modular_weapons_v1/validation_report.json) meldet keine Fehler.

Die Gesamtübersicht, die Ansichten für R1, R8 und R11 sowie die Quellen, Effektbilder und Rückstoßvergleiche wurden visuell geprüft. Weitere Prüfblätter liegen unter [quality_checks](../ship_assets/modular_weapons_v1/quality_checks/). Eine Prüfung im produktiven Spielrenderer folgt mit SHP-05/06.

## Archivierung

Das [zentrale Inventar](../asset_archive/legacy_ship_assets/manifest.json) enthält 241 vorhandene Pfade mit SHA-256 und Rolle. Es verzeichnet neun Gruppen bytegleicher Dateien. Alle Dateien bleiben an ihren bisherigen Orten. Es wurden null Originaldateien verschoben oder gelöscht.

`player_weapon_art.py` lädt die Waffenansichten über die Kataloge. `fortress_2d.py` und `main.py` laden die bisherigen Rümpfe. Der Antrieb nutzt die Ebenen unter `antriebe/Antriebsgrafiken_LVL1-12/ebenen/` und den Werft-Fallback unter `antrieb/`. Tests und Produktionswerkzeuge verwenden weitere Referenzen. Die endgültige Archivierung folgt nach der Abnahme der neuen Renderer in SHP-05/06.

Für eine spätere Archivierung sind `hulls/`, `weapons/`, `engines/` und `effects/` vorgesehen. Jede Verschiebung benötigt einen erneuten Abgleich der Laufzeit-, Test-, Fallback- und Werkzeugpfade. Das Archiv ist vom Laufzeitladen und von späteren Android-Paketen auszuschließen. Eine Android-Paketkonfiguration liegt derzeit nicht vor. Die Ausschlussvorgabe steht unter [android_release_excludes.txt](../asset_archive/legacy_ship_assets/android_release_excludes.txt).

## Grenzen

Die Grafikdaten sind für die spätere Integration vorbereitet. Antriebsgrafiken, Kaufregeln, Kampfwerte, Wirtschaft, Nexus, Champions, Bosse und Spielstände blieben unverändert. Die produktive Drehung beim Zielen und die tatsächliche Skalierung im Spiel sind in SHP-05/06 abzunehmen.

