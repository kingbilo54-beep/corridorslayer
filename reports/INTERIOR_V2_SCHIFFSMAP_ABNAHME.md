# Interior V2 – Schiffsmap und visueller Raumabgleich

## Integration

Die fünf Dateien in [ship_interiror](../ship_interiror/) werden direkt als Schnittansichten verwendet. Die Zeichenfläche und die individuell nachgezeichneten Raumkonturen nutzen dieselbe proportionale Transformation. Die Konturen dienen auch als Trefferflächen. Dezente Beschriftungen, Hover- und Auswahlkonturen markieren die Räume. Der schmale Korridor hat zusätzlich einen separaten Touchzugang.

Räume, die im jeweiligen Schnittbild noch nicht erscheinen, stehen in einer Zugangsliste neben dem Schiff. Gesperrte Zugänge zeigen die benötigte Rumpfstufe. Bei einem fehlenden oder unlesbaren Schnittbild bleiben alle Zugänge über diese Liste erreichbar. Die bestehende Freischaltungslogik entscheidet weiterhin über den Zugang. Bereits erworbene Räume bleiben auch auf niedrigeren Rümpfen erreichbar.

Die PNGs bleiben unverändert. Es werden nur die aktuell benötigten Bilder geladen. Die Caches für Originale, skalierte Bilder und Konturen sind begrenzt.

## Bildprüfung

Alle fünf Dateien sind RGBA-PNGs mit transparenten Ecken. Die vollständige Bildfläche bleibt erhalten. Die Grenzen bei Alpha ab 128 wurden gemessen.

| Rumpf | Auflösung | Begrenzung links, oben, rechts, unten |
| --- | --- | --- |
| R8 | 1536 × 1024 | 34, 15, 1525, 1024 |
| R9 | 1536 × 1024 | 36, 6, 1531, 1017 |
| R10 | 1536 × 1024 | 41, 111, 1523, 964 |
| R11 | 1536 × 1024 | 26, 43, 1526, 958 |
| R12 | 1672 × 941 | 10, 24, 1660, 934 |

Bei R8 berühren 21 Randpixel mit Alpha ab 128 den unteren Bildrand. Die Darstellung schneidet die Quelldatei nicht zusätzlich zu. Der Rand kann bei einer späteren Grafikrevision geprüft werden.

## Direkter Raumvergleich

Die Kontaktbögen zeigen den jeweiligen R12-Ausschnitt neben allen 28 vorhandenen Einzelgrafiken und deren Stufen. Die Einzelansichten haben eine Innenperspektive, die Schnittbilder eine schräge Außenperspektive. Die Bewertung bezieht sich auf erkennbare Einrichtung, Architektur und Farbstimmung beim Wechsel zwischen den Ansichten.

[Vergleich Korridor bis Fertigung](../artifacts/INTERIOR_V2_FINAL/raumvergleich_1.png) · [Vergleich Reaktor bis Quartier](../artifacts/INTERIOR_V2_FINAL/raumvergleich_2.png)

| Raum | Architektur und Einrichtung | Farbgebung und Kontinuität | Einstufung |
| --- | --- | --- | --- |
| Korridor | Der lange geschlossene Tunnel passt funktional zum Deckgang. | Dunkelblau passt, der durchgehende cyanfarbene Bodenstreifen fehlt. | Kleinere Anpassungen erforderlich |
| Verbindungsknoten | Die Einzelansicht zeigt eine hohe Energiesäule, der Schnitt eine freie runde Bodenfläche. | Mehrfarbige Ebenen und Säule weichen von der cyanfarbenen Plattform ab. | Neuproduktion erforderlich |
| Kommandozentrale | Konsolen und zentrale Bedienposition sind vorhanden. | Magenta-Hauptanzeigen lassen sich an die cyanfarbene Konsole angleichen. | Kleinere Anpassungen erforderlich |
| Forschungszentrum | Grüne Tanks und Labortische stimmen grundsätzlich überein. | Cyan-Grün passt. Die sichtbaren Roboterarme fehlen als eindeutiges Detail. | Kleinere Anpassungen erforderlich |
| Fertigungsbucht | Die orangefarbenen Fertigungsarme und Arbeitsflächen sind in beiden Ansichten erkennbar. | Orange und dunkle Metallflächen passen. Die oberen Stufen wirken umfangreicher. | Unverändert verwendbar |
| Reaktorkammer | Zentraler Energiekern und Rohrleitungen stimmen funktional überein. | Die Einzelstufen zeigen überwiegend Magenta, der Schnitt einen cyanfarbenen Kern. | Kleinere Anpassungen erforderlich |
| Hangardeck | Der große Durchgang ersetzt in der Einzelansicht den gut sichtbaren Jäger und Kran der Bucht. | Blaues Dunkelbild weicht vom warmen Amberlicht ab. | Kleinere Anpassungen erforderlich |
| Navigation | Leitstände und Hologramm passen zum Navigationszweck. | Blau und Cyan passen. Das zentrale Galaxie-Hologramm sollte deutlicher sein. | Kleinere Anpassungen erforderlich |
| Verteidigungszentrale | Die Einzelansicht nutzt Schildanzeigen, der Schnitt eine rote Hologrammkuppel. | Die blaue Anzeige der Einzelansicht sollte um die rote Kuppel ergänzt werden. | Kleinere Anpassungen erforderlich |
| Mannschaftsquartier | Kojen und Tisch passen. Sofa und Pflanzen sind im Schnitt klarer ausgeprägt. | Warmes Braun passt, der ältere Zeichenstil ist flächiger. | Kleinere Anpassungen erforderlich |

Die Beschwörungskammer besitzt keine Einzelgrafik in diesem Ordner. Ihr bestehender Bildschirm bleibt erhalten. Für die Räume wurden keine Grafiken ersetzt.

## Pygame-Aufnahmen

[960 × 540 R8](../artifacts/INTERIOR_V2_FINAL/R08_960x540.png) · [R9](../artifacts/INTERIOR_V2_FINAL/R09_960x540.png) · [R10](../artifacts/INTERIOR_V2_FINAL/R10_960x540.png) · [R11](../artifacts/INTERIOR_V2_FINAL/R11_960x540.png) · [R12](../artifacts/INTERIOR_V2_FINAL/R12_960x540.png)

Weitere Aufnahmen für 1280 × 720 und das gedrehte 540 × 960 liegen im selben [Aufnahmeordner](../artifacts/INTERIOR_V2_FINAL/). Die Bilder stammen aus dem Pygame-Zeichenpfad mit isolierten Daten. Die Prüfung umfasst die Bilddarstellung und automatisierte Eingaben, keine manuelle Android-Geräteprüfung.

Die Konturen wurden auf den Originalrastern und den drei Anzeigeformaten auf Überschneidungen geprüft. Die vorhandenen Interior-Tests sowie neue Tests prüfen Raumzugänge, Touch-Rotation, Altprofile und den Ausfall der Schnittgrafik.

## Testergebnis

Die vollständige isolierte Suite wurde mit 73 Modulen und 731 Tests erfolgreich abgeschlossen. Es gab keine Fehler, Fehlschläge oder übersprungenen Tests. Die fünf neuen Tests prüfen die Bilddaten, nicht überlappende Konturen, rotierte Touch-Eingaben, Altprofile und den Bildausfall. Die bestehenden elf Interior-Tests bestehen ebenfalls.

[Suite-Zusammenfassung](../artifacts/INTERIOR_V2_FINAL/suite_summary.json) · [Testprotokoll](../artifacts/INTERIOR_V2_FINAL/full_suite.log)

[Hover](../artifacts/INTERIOR_V2_FINAL/R12_hover_fertigung.png) · [Auswahl nach Rückkehr](../artifacts/INTERIOR_V2_FINAL/R12_auswahl_fertigung.png) · [Beschwörungskammer](../artifacts/INTERIOR_V2_FINAL/R12_beschwoerungskammer.png)

Die grafische Bewertung ist eine Sichtprüfung der vorhandenen Bilder. Die Pygame-Aufnahmen wurden im Headless-Modus gerendert. Ein manueller Test auf einem Android-Gerät steht aus.
