# SHP-06 – Waffeneffekte

## Umsetzung

- Die fünf vorhandenen Effektfamilien für Kanonenstufen 1–15 werden im modularen Kampfpfad für Projektil, Mündungsfeuer und Einschlag verwendet. Fehlende Dateien fallen auf die bisherigen Effekte zurück.
- Das Feuersheet enthält den beweglichen Lauf bereits. Der modulare Aufbau bewegt die ganze Waffenaufnahme daher nicht zusätzlich. Die Animation beginnt am Auslöseframe, der auch den Projektilursprung bestimmt. Mündungsfeuer folgt dem sichtbaren Lauf bei Bewegung und Ausweichen.
- Einschläge starten bei tatsächlichem Projektilkontakt. Die Effektgröße wurde für die Kampfansicht angepasst. Trefferzonen und Kampfwerte bleiben unverändert.
- Nur die ausgerüstete Effektfamilie wird beim Rundenstart vorbereitet. Die Oberflächencaches sind speicherbegrenzt und verwenden auf Android kleinere Grenzen.

Geändert wurden `main.py`, `pve_system.py`, `combat_fx.py`, die neue Datei `modular_weapon_fx.py` sowie die zugehörigen Tests und Dokumentation. Der Wiedergabepfad für ältere Grafiken bleibt erhalten.

## Sichtprüfung

Die folgenden Aufnahmen stammen aus `Game.update` und `Game.draw` mit SDL-Dummy und temporären Spieldaten bei 960 × 540. Der Test verwendet ein stehendes Ziel. Die Ausweichsequenz nutzt die vorhandene Ausweichfunktion. Die Detailaufnahme ist zur Prüfung vergrößert.

- [Fünf Familien in Kampfgröße](../artifacts/SHP06_FINAL/visual/waffenfamilien_kampf.png)
- [K15 auf R12 beim Feuern](../artifacts/SHP06_FINAL/visual/kampf_A15_feuer.png)
- [K15 auf R12 beim Einschlag](../artifacts/SHP06_FINAL/visual/kampf_A15_einschlag.png)
- [Feuern und Ausweichen](../artifacts/SHP06_FINAL/visual/kampf_A15_feuer_ausweichen.gif)
- [Vergrößertes Mündungsdetail](../artifacts/SHP06_FINAL/visual/detail_feuer.png)

Die Vorschauen lassen sich mit `python -B tools/shp06_runtime_review.py` erneut erzeugen. Eine manuelle Spielprüfung wurde nicht durchgeführt.

## Regressionen

81 Tests aus neun relevanten Modulen bestanden. Abgedeckt sind Effektdateien und Anker, Zeitsteuerung, einmalige Effektausgabe, begrenzte Caches, Schiffsaufnahmen, Werftvorschau, Hauptkanone, Kollisionspfad und Arsenal. Die vollständige Testsuite wurde für diesen Auftrag nicht ausgeführt.

## Zurückgestellt

SHP-04 und SHP-05 sind funktional akzeptiert. Optische Feinarbeit an der Lichtwirkung kleiner Darstellungen und an den Übergängen der überdeckenden Ebenen bleibt zurückgestellt. Rümpfe, Antriebe und ihre Originalgrafiken wurden für SHP-06 nicht überarbeitet. SHP-07 wurde nicht begonnen.
