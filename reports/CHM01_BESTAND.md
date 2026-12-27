# CHM-01 – Bestandsaufnahme

Die sechs gelieferten Pakete wurden anhand ihrer jeweiligen Metadatenformate geprüft. [Inventar](CHM01_ASSET_INVENTORY.json) enthält Raster, Framezahl, Geschwindigkeit, Anker und Loop-Status. [Kontaktübersicht](../artifacts/CHM01/asset_contact_sheet.png) zeigt Master, Porträt und erste Idle- und Beschwörungsframes.

Die aktive Registry enthält Ingenieur (R), Lyra (E) und Nova (E). Kuroi, Lunara (Quellordner luna) und Solaris besitzen neue Bildpakete ohne freigegebene spielmechanische Werte. Der bisherige Ziehungspool enthält daneben zwölf als Drohnen bezeichnete Einheiten. Die vorhandenen passiven Sammlungsboni und gespeicherten Besitzstände müssen bei Änderungen erhalten bleiben.

Prüfung: `python -B champion_assets.py` verifiziert PNG-Integrität und Geometrie, `python -B -m unittest discover -s tests -p test_champion_assets_v2.py` prüft die sechs Pakete. Die Sichtprüfung der Kontaktübersicht ist keine Spielabnahme.
