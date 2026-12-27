# CHM-02 – Beschwörungsdarstellung

Sechs getrennte transparente 16-Frame-Sheets bilden Aktivierung, Akkumulation, Seltenheit, Materialisierung, Enthüllung und Abschluss ab. Die Enthüllung verwendet vorhandene individuelle Effekte. Bei Mehrfachziehungen werden die bereits feststehenden Ergebnisse nacheinander gezeigt. Überspringen verändert weder Ziehung noch Guthaben.

[Gerenderte Phasen](../artifacts/CHM02/) entstanden im Pygame-Renderer mit Dummy-Display. Die Grafik ist prozedural erzeugt. Eine manuelle Spielabnahme steht aus.

Die Laufzeit verwendet abgeleitete, zellgenaue Atlanten und einen auf 96 MiB begrenzten Oberflächen-Cache. Eine lokale 960×540-Probe mit Lyra benötigte rund 528 ms beim ersten Aufruf, 14,6 ms je warmem Bild und 21,7 MiB Cache. Die Messung gilt für diesen Rechner und diese Szene.

Tests: `python -B -m unittest discover -s tests -p test_champion_presentation.py` (3 Tests). Die ursprünglichen Ziehungswahrscheinlichkeiten und Kosten bleiben unverändert.
