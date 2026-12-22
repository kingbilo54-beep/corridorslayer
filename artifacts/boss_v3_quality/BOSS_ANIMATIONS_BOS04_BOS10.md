# Bossanimationen BOS-04 bis BOS-10

## Umfang und Befund

Der aktuelle V3-Katalog enthält zwölf Bosse, jeweils mit zwei Formen. Die 239 registrierten Körperclips wurden auf wiederkehrende beziehungsweise ähnliche Bilder geprüft. Der automatische Bildvergleich markierte die Leerlauffolge von Shadow Weave in Form 2 als möglichen Rücklauf. Die Sichtprüfung der Bildfolgen und der Renderer-Ausgaben ergänzt diesen Vergleich.

## Umsetzung

- 24 Bewegungsfolgen mit je acht neu gezeichneten Posen. Sieben Bosse nutzen einen wegabhängigen Schrittzyklus, zwei einen Flügelschlag und drei eine Schwebefolge. Die Bewegung läuft in einer Richtung durch die Posen.
- 24 Leerlauffolgen mit je acht Posen, 24 Todesfolgen mit je acht neuen Posen und einer Anschluss-Pose, zwölf Transformationen mit je acht neuen Posen und zwei Anschluss-Posen. Insgesamt wurden 672 neue Zwischen- und Bewegungsposen erzeugt.
- Neue Originalquellen, gepackte PNGs und Zuordnungen liegen getrennt unter [bosses_V3_motion_poses](../../boss_battle_spritesheets/bosses_V3_motion_poses/). Die bisherigen V3-Grafiken blieben erhalten.
- [boss_v3_art.py](../../boss_v3_art.py) richtet die Körper an gemeinsamen Ankern aus und spielt Angriffsposen vorwärts am bestehenden Kontaktfenster ab. [boss_v3_motion.py](../../boss_v3_motion.py) führt die Bewegungsuhren. Kampfwerte, Auslöser und Gegnerzuordnungen blieben unverändert.
- Bestehende individuelle Angriffs-, Treffer- und Erholungsbilder bleiben in Verwendung. Einige Folgen besitzen weiterhin nur vier Originalposen. Für diese Folgen wurde die Wiedergabe geprüft und angepasst, es wurden keine zusätzlichen Angriffszwischenbilder gezeichnet. Die natürliche Wirkung dieser kurzen Folgen bleibt eine Aufgabe für die weitere Sichtprüfung im Spiel.

## Prüfung

- [Bewegungsvorschauen beider Formen](../boss_v3_motion_v2/) aus dem Pygame-Kampfrenderer mit laufender Simulation. Die [Messdaten](../boss_v3_motion_v2/measurements.json) stammen aus jeweils fünf Sekunden. Je nach Boss wurden 0,311 bis 1,055 Zyklen pro Sekunde beobachtet.
- [Sequenzvorschauen](../boss_v3_sequences/) zeigen die registrierten Körperfolgen im Kampfrenderer mit gezielt ausgewählten Posen. Die Bildreihen zur Sichtprüfung liegen neben diesem Bericht als `*_review_*.jpg` sowie `actions_*.jpg` vor. Die Sequenzvorschauen sind eine gesteuerte Bildprüfung und ersetzen keinen manuellen Kampftest.
- Vollständige Testsuite 668 bestanden, keine Fehler oder übersprungenen Tests. [Protokoll](full_suite.log). Die 17 gezielten V3-Tests bestanden nach der abschließenden Aufbereitung der Bilder erneut.

## Grenzen und Roadmap

Die neuen Posen wurden einzeln und in gerenderten Folgen gesichtet. Bei generierten Bildern können sich feine Konturen und Oberflächendetails zwischen Posen unterscheiden. Die tatsächliche Wirkung bei manueller Spielsteuerung wurde nicht geprüft. Die ursprüngliche Zuordnung der einzelnen Kennungen BOS-04 bis BOS-10 war im Projektstand nicht auffindbar. Die bestehende [Roadmap](../../ROADMAP.md) führt deshalb den belegten Gesamtstand auf und lässt den Einzelabgleich offen.
