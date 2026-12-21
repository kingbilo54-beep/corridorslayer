# SHP-04/05 – Visuelle Zwischenabnahme

## Stand

SHP-04 ist für die visuelle Überarbeitung wieder in Bearbeitung. Die produktive SHP-05-Implementierung bleibt erhalten. Die neuen Ansichten sind Vorschauentwürfe und warten auf die ausdrückliche visuelle Freigabe. SHP-06 und SHP-07 wurden nicht begonnen.

## Vorschauen

Alle folgenden Dateien liegen in [visual/](visual/).

| Datei | Inhalt |
| --- | --- |
| [01_antriebsfamilien.png](visual/01_antriebsfamilien.png) | Fünf Familien bei gleichem Gehäusemaßstab |
| [02_antriebsprogression.png](visual/02_antriebsprogression.png) | A01–A15 |
| [03_kanonenprogression.png](visual/03_kanonenprogression.png) | K01–K15 mit motivabhängiger Größe |
| [04_schiffe.png](visual/04_schiffe.png) | R01, R04, R08, R10 und R12 mit zulässiger Höchstausstattung |
| [05_gleicher_rumpf.png](visual/05_gleicher_rumpf.png) | R08 mit A01, A04, A07 und A10 |
| [06_vorher_nachher.png](visual/06_vorher_nachher.png) | Bisheriger Renderer und Entwurf bei identischem Rumpfmaßstab und Ausschnitt |
| [07_werft_kampf.png](visual/07_werft_kampf.png) | Referenzgrößen 420 px und 160 px |
| [08_altprofile.png](visual/08_altprofile.png) | R01 und R08 mit übernommenen, über der Rumpfgrenze liegenden K15/A15 |
| [09_rumpf_anschluesse.png](visual/09_rumpf_anschluesse.png) | Alle zwölf Rümpfe mit minimaler und maximal zulässiger Ausstattung |
| [familie_01.gif](visual/familie_01.gif) · [02](visual/familie_02.gif) · [03](visual/familie_03.gif) · [04](visual/familie_04.gif) · [05](visual/familie_05.gif) | Je Familie acht Effektframes in Normalbetrieb, Bewegung und Ausweichen |

## Entwurf

Die fünf Familien verwenden A01–03 für Ionen, A04–06 für Doppelantriebe, A07–09 für Plasma, A10–12 für schwere Schubsektionen und A13–15 für experimentelle Energiekammern. Die Hochenergie-Entwürfe zeigen drei sichtbare Kerne mit gemeinsamem Ausstoß. Die seitlichen Düsenränder und die nach links gerichteten Effekte wurden mit integriertem ImageGen erzeugt. Die [Prompts](drafts/GENERATION_PROMPTS.md) dokumentieren die ausgewählte Seitenbildrunde.

Unter [drafts/sources_side/](drafts/sources_side/) liegen die 15 transparenten Quellbilder. [drafts/layers/](drafts/layers/) enthält je Stufe die technisch getrennten PNGs body.png und exhaust.png. Die vorherige Bildrunde bleibt unter [drafts/sources/](drafts/sources/) als Referenz erhalten. [layers_manifest.json](drafts/layers_manifest.json) beschreibt Ausschnitte und Anker. [preview_placements.json](drafts/preview_placements.json) enthält die zwölf rumpfabhängigen Montagewerte.

Der Entwurf nutzt die Metadaten, Mündungsberechnung, Sprite-Transformation und Zeichenhilfen aus modular_ship_renderer.py. Für die Vorschau werden die vorhandenen Rumpfpixel entlang der Heckkante als Vordergrundmaske verwendet. Die Gehäuse erhalten eine kleine rumpfabhängige perspektivische Scherung. Der Ausstoß bleibt horizontal. Die Kanonengröße hängt von Motiv und Rumpf ab. Die Mündung folgt der bestehenden Ankertransformation.

[preview.py](preview.py) erzeugt die Vorschauen erneut. [validate_preview.py](validate_preview.py) prüft Stichproben, Transparenz, Bildränder, Mündungsnähe und GIF-Frames.

## Prüfung und Grenzen

144 gerenderte Stichproben decken zwölf Rümpfe, minimale und maximale Ausstattung, drei Effekteinstellungen und zwei Bildgrößen ab. Alle Ausschnitte blieben innerhalb der Vorschauflächen. Die größte gemessene Entfernung eines Mündungsankers zum nächsten sichtbaren Kanonenpixel beträgt bei 420 px Rumpfbreite 0,63 px. Alle fünf GIFs enthalten acht unterschiedliche Frames. Details stehen in [validation.json](validation.json).

Die bestehenden zwölf SHP-05-Renderertests bestanden. Sie prüfen den weiterhin aktiven Renderer. Das [Testprotokoll](renderer_tests.log) enthält auch die erwarteten Warnungen der Fallback-Tests.

Die Vorschauen sind eine technische Komposition. Die neuen Antriebe, Masken und Größen sind noch nicht in den produktiven Zeichenpfad übernommen. Die manuelle visuelle Abnahme, insbesondere der Heckanschlüsse und der Perspektive der schweren Familien, steht aus. Eine abschließende Verarbeitung aller Kombinationen und mobile Produktionsableitungen folgen erst nach Freigabe. Kampfwerte, Kaufregeln, Spielstände und Originalgrafiken blieben unverändert.
