# INT-08 und INT-09 – Umsetzung und Prüfung

## Umfang

Vier Forschungsstufen und elf Katalogeinträge sind definiert. F01–F07 sowie F09/F10 sind erforschbar, fertigbar und ausrüstbar. F08/F11 wurden anschließend mit INT-12/13 freigeschaltet. Siehe [aktuellen Stand](INT_12_13_IMPLEMENTIERUNG.md). Die bestehenden Labor-Scans, Reparaturzellen und Werftstufen bleiben erhalten.

- [interior_research.py](../interior_research.py) enthält Katalog, Voraussetzungen, Zeit- und Missionsfortschritt, Rezepte und Platzprüfung.
- [research_combat.py](../research_combat.py) enthält die gefechtsgebundenen Geräte, Ladungen, Sperren und Effekte. [pve_system.py](../pve_system.py) bindet sie in den regulären Schaden, die Projektile und die Drohnen ein.
- [module_system.py](../module_system.py) speichert Forschung, Bestand und Ausrüstung je Profil. Bei fehlgeschlagener Kauf-Speicherung wird die Änderung zurückgenommen. Altprofile ohne Forschungsdaten beginnen mit der Standardausrüstung.
- [main.py](../main.py) bietet Forschung, Fertigung und Ausrüstung in Labor und Fertigungsbucht sowie die Gerätebedienung im Gefecht. Die Kampfvisualisierung nutzt vorhandene Darstellung und provisorische Effekte.
- [skilltree_v2/arsenal.py](../skilltree_v2/arsenal.py) verhindert Salventakt-Auslösung für Spezialmunition.

## Ablauf

Ein bezahlter Forschungsplatz zählt Echtzeit auch während der Abwesenheit. Pausen zählen nicht. Bis zu fünf unterschiedliche Missionssiege geben je 20 % Projektzeit. Abbruch erstattet den noch nicht verbrauchten Kostenanteil abgerundet. Fertigung ist unmittelbar; Umrüstungen verbrauchen abgelegte Ausgangsgeräte. Es gibt je einen Platz für Hauptwaffe, Munition und Zusatzgerät. Der Standardeinsatz bleibt ohne Kauf möglich.

Die Druckkanone verwendet 1,55-fachen Haupttreffer, 1,65-faches Intervall und 0,8-faches Flugtempo. Die Thermallanze integriert 0,90 × D/T über 0,25-s-Takte. Spezialmunition löst keine zusätzliche Kritprobe aus. Relais verteilt vorhandenen Strahlstrom, Minen ersetzen einen Bomber-Schuss, und das Frontfeld schützt nur gegen passende direkte Projektile. Verbundgeräte teilen ihre Ladungen und Sperren.

## Vergleich im regulären PvE-Pfad

Automatisierte Läufe bei 30 FPS, Seeds 1729 und 1901, identischer Ausrüstung pro Profil und gleicher Schildimpuls-Regel. Tabellen zeigen Mediane aus zwei Siegen je Zeile. Die Seeds starten gleich; unterschiedliche Waffen können den späteren Zufallsverlauf verändern. Dies ist eine begrenzte Stichprobe, keine manuelle Spielabnahme.

| Begegnung / Arsenal | Waffe | Zeit | Resthülle |
| --- | --- | ---: | ---: |
| S9/1, R9, 0 SP | Standard / Druck / Thermallanze | 25,27 / 25,43 / 25,81 s | 99,84 / 99,85 / 99,84 % |
| S11/10, R10, 0 SP | Standard / Druck / Thermallanze | 43,00 / 46,20 / 46,31 s | 88,59 / 87,84 / 86,59 % |
| S15/15, R12, 0 SP | Standard / Druck / Thermallanze | 68,83 / 71,27 / 72,72 s | 45,12 / 43,65 / 34,08 % |
| S9/1, R9, 6 SP | Standard / Druck / Thermallanze | 23,43 / 23,70 / 24,89 s | 99,91 / 99,92 / 99,81 % |
| S11/10, R10, 6 SP | Standard / Druck / Thermallanze | 33,42 / 33,62 / 40,30 s | 94,33 / 94,35 / 91,17 % |
| S15/15, R12, 6 SP | Standard / Druck / Thermallanze | 46,58 / 49,57 / 61,09 s | 65,62 / 60,06 / 43,76 % |
| S15/15, R12, 36 SP | Standard / Druck / Thermallanze | 33,40 / 34,67 / 50,97 s | 77,62 / 77,37 / 53,73 % |

Die Haftkassette erreichte mit Druckkanone in R12 bei 6 SP 47,28 s und 67,37 % Resthülle. Die reine Druckkanone erreichte 49,57 s und 60,06 %. Das Strahlprofil verliert mit Arsenal besonders viel durch den ausbleibenden Mehrfachlauf. Gegen bewegliche Ziele kann sofortiger Kontakt helfen, in diesen Läufen überwog dieser Vorteil nicht. Die Druckkanone liegt näher an der Standardwaffe. Haftmunition kann den Unterschied teilweise ausgleichen und kostet zusätzliche Forschung und Fertigung. Bei A4 Rang 1 braucht die Standardkanone rechnerisch weniger als 66,7 % Haupt- und Zusatztreffer, damit ein durchgehend anliegender Strahl den direkten Rohschaden überholt. Bei A4 Rang 2 liegt die Schwelle bei 52,9 %. Die Rechnung setzt gleiche Trefferquoten aller Projektile voraus. Eine allgemeine Schadensänderung wurde aus dieser kleinen Stichprobe und außerhalb der freigegebenen Formel nicht abgeleitet.

Messdateien: [0 SP](../artifacts/INT08_09/pve_no_arsenal.csv), [6 SP](../artifacts/INT08_09/pve_comparison.csv), [36 SP](../artifacts/INT08_09/pve_full_arsenal.csv), [Geräte](../artifacts/INT08_09/device_comparison.csv). Der Gerätevergleich verwendet für alle Varianten dieselbe Flotte mit einem Bomber. Das Frontfeld absorbierte im Finale über beide Seeds zusammen 4.752 Schaden. Relais benötigt ein zweites lebendes Ziel und ausreichenden Kontakt. In den natürlichen Läufen wurden keine Relais-Schadenstakte beobachtet, ein Verbundminenstart wurde erreicht. Der gezielte Regressionstest prüft die tatsächliche 60/40-Aufteilung und das Ende bei Feuerpause.

## Reproduktion

```powershell
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
python -B tools/int08_09_pve.py --sp 6 --seeds 1729 1901
python -B tools/int08_09_pve.py --devices --sp 6 --seeds 1729 1901
python -B -m unittest discover -s tests -v
```

[Programmeingang](../tools/int08_09_pve.py) enthält Profile, Steuerung und CSV-Ausgabe. [Forschung](../artifacts/INT08_09/research_960x540.png), [Fertigung](../artifacts/INT08_09/craft_960x540.png) und [Ausrüstung](../artifacts/INT08_09/equip_960x540.png) wurden im Pygame-Renderer aufgenommen. Die UI-Tests prüfen 960 × 540, 1280 × 720 und 540 × 960.

## Tests und offene Punkte

Vollständige Suite: **800/800 bestanden**. Die 19 neuen Forschungs- und Gerätetests sind enthalten. Ein zuvor gefundener HUD-Fallback für ältere Testobjekte wurde korrigiert und erneut geprüft.

Die damaligen Vergleichsläufe enthielten F08/F11 noch nicht. Die provisorischen Effekte benötigen eine manuelle Sichtprüfung im Spiel. Besonders Thermallanze und Relais sollten mit beweglichen Zielen und längeren Gegnergruppen weiter beobachtet werden. Die automatisierten Läufe belegen keinen generellen Vorteil dieser Geräte.
