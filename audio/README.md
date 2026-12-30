# CORRIDOR FM · Import

Der eingebaute Soundtrack liegt als eigene Partitur in `corridor_score.py`. Das leere Importverzeichnis ist für zusätzliche Produktionen vorgesehen. Kein automatischer Dateiscan.

Nach Prüfung des Rechteumfangs eine PCM16-Mono-WAV in Mixerfrequenz (üblicherweise 44.100 Hz) mit vollständigen Takten und einen UTF-8-Rechtenachweis neben die JSON-Datei legen. Die Datei enthält eine Liste von Einträgen mit `id`, `title`, `author`, `file`, `rights`, `sha256`, `bpm`, `bars` und `station`. ID eindeutig, BPM 60–180. Dateinamen ohne Verzeichnisse. Der Nachweis muss Nutzung, Bearbeitung und Weitergabe im Spiel abdecken. Der Hash schützt vor versehentlicher Ersetzung und ersetzt die redaktionelle Freigabe nicht.

Bei einem zusätzlichen Titel die Senderzuordnung und das Cover prüfen. Fehlende individuelle Illustrationen werden durch die eigene grafische Senderkarte ersetzt.
