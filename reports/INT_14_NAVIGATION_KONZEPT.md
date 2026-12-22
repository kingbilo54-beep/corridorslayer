# INT-14 – Navigationszentrale und Expeditionen

**Stand** · Implementiert und automatisiert geprüft. Die Navigation ist über das bestehende Interior zugänglich. Der Expeditionskern in [expedition_system.py](../expedition_system.py) dient zugleich als Grundlage für MOD-03. Ein separater Einstieg außerhalb des Interiors bleibt offen.

## Ausbau und Zugang

| Rang | Rumpf | Kampagnenstand | Credits / Cores | Funktion |
| --- | --- | --- | --- | --- |
| I | R9 | 2 | 12.000 / 4 | Zwei Wegpunkte, sichere und riskante Routen |
| II | R10 | 3 | 38.000 / 10 | Dritter Wegpunkt und Anomalien |
| III | R11 | 4 | 95.000 / 20 | Weitere Route und Vorschau auf die nächsten Zielarten |
| IV | R12 | 5 | 220.000 / 40 | Wahl zwischen Bergungs- und Vermessungsvertrag |
| Gesamt | | | **365.000 / 74** | Käufe erfolgen nacheinander |

Der höchste erreichte Kampagnenstand und der Rumpf werden mit den bestehenden Raumprüfungen kontrolliert. Bereits erworbene Ränge bleiben erhalten. Die reguläre Kampagne verlangt keine Expedition.

## Ablauf

Im Raum werden Sektor und ab Rang IV Vertragsart gewählt. Der Einsatz erhält eine persistente Nummer und daraus einen reproduzierbaren Startseed. Optionen werden beim Start festgelegt. Eine Route führt durch normale PvE-Wellen mit sektorabhängigem Gegnerpool. Risiko 0 ergänzt keine Gegner, Risiko 1 zwei und Risiko 2 vier. Die drei möglichen Ziele haben eigene Bedingungen.

- Bergung verlangt zwei markierte Fundstellen. Die vorhandene Zeiger- oder Touchsteuerung aktiviert sie.
- Vermessung verlangt insgesamt drei Sekunden Signalaktivität. Erneutes Antippen pausiert die Erfassung.
- Eine Anomalie markiert nach 1,5 Sekunden ein Ziel. Wird es nicht rechtzeitig besiegt, erscheinen nach höchstens acht weiteren Sekunden oder beim Wellenende zwei zusätzliche Gegner. Die Zielauswahl bleibt nutzbar.

Die Ausfahrt sichert abgeschlossene Wegpunkte. Abbruch oder Niederlage verwirft den ungesicherten Einsatz. Die bestehenden Kampagnen-, Quest-, XP- und Forschungsbelohnungen werden dabei nicht zusätzlich vergeben. Eine erneute Wahl bereits abgeschlossener Wegpunkte ist ausgeschlossen.

## Ertrag und Fundbuch

Die feste Bemessung je Wegpunkt beträgt B(s) = max(1, 3 × N(s)). N(s) ist der Wert von idle_nominal_reward(5, 12, s). Diese Funktion dient ausschließlich als sektorbezogene Referenz. Die Idle-Auszahlung bleibt unverändert. Der Faktor 3 ersetzt den ursprünglichen Entwurf mit Faktor 10, weil die ersten Vergleichsläufe sonst etwa das 2,9- bis 4,7-Fache regulärer Wiederholungsmissionen pro Minute ergaben.

Die Auszahlung ist der ganzzahlige Wert von NG+-Faktor × Summe aus B(s) × (1 + 0,25 × Risiko). Der NG+-Faktor wird einmal angewandt. Der erste ausgezahlte Einsatz mit Risiko 2 je Sektor gibt zusätzlich einen Core. Der Nachweis gilt über NG+ hinweg. Die höchstens 15 Cores lassen sich nicht durch Neustarts vervielfachen. Das Fundbuch zeigt die einmalig erfassten Fundarten je Sektor.

## Bestandsschutz und Fortsetzen

[Raumverwaltung](../module_system.py) speichert Einsatzplan, Wegpunktfolge und Prüfpunkt zusammen mit dem Profil. Nach Neustart wird der zuletzt abgeschlossene Wegpunkt wiederhergestellt. Ein laufender Wegpunkt beginnt erneut. Hülle, verbrauchte Einsätze, Laufzeitressourcen und relevante Abklingzeiten werden an der Grenze wiederhergestellt. Geänderte Ausrüstung oder Dienstposten verhindern die Fortsetzung dieses Prüfpunktes. Ein offener Einsatz kann verworfen werden.

Aufgelaufene Bastionsschuld wird beim Abschluss jedes Wegpunkts bezahlt. Dadurch kann eine Ausfahrt den fälligen Schaden nicht umgehen.

Auszahlung, Fundnachweise und Abschlusskennung werden gemeinsam gespeichert. Schlägt das Schreiben fehl, bleibt der vorherige Wallet- und Einsatzstand bestehen. Die letzten 64 Abrechnungskennungen schützen vor doppelter Auszahlung. Alte Profile erhalten ein leeres Expeditionsarchiv.

## Schnittstellen

[Raumoberfläche](../interior_ops_ui.py) und [Kampfintegration](../pve_system.py) verwenden bestehende Kampfsteuerung, Hangar, Kommando, Forschung und Verteidigung. Es gibt keine zusätzlichen Kampftasten. Reguläres Personal kann eine zusätzliche Route anbieten. Lyra als Navigationsoffizier ergänzt einmalig eine sichere Alternative und zeigt die tatsächlich zulässigen Gegnerfamilien.

Der Routenkern enthält keine Abhängigkeit von einem eigenen Spielmodus-Menü. Ein späterer MOD-03-Einstieg kann denselben Plan, dieselben Wegpunkte und dieselbe Abrechnung verwenden. Eine eigenständige Modusauswahl bleibt offen.

## Prüfung und Grenzen

[Vergleichswerkzeug](../tools/int14_15_pve.py) verwendet den echten PvE-Updatepfad bei 30 FPS, Seeds 1901 und 1729. [Expeditions- und Bossläufe](INT_14_15_PVE.csv) sowie [reguläre Wiederholungsmissionen](INT_14_15_KAMPAGNEN_REFERENZ.csv) enthalten die Rohdaten. Die Referenz besteht aus den Missionsstufen 4, 8 und 12, ohne Erstabschluss-, Quest- oder Offline-Erträge. Die Steuerung aktiviert vorhandene Fähigkeiten automatisiert und wählt Ziele vorgegeben aus.

Die Stichprobe ist klein und verwendet vorbereitete Ausrüstung. Menschliche Bedienzeiten, Ausstiege unter Druck und schwächere Builds können die Wirtschaft verschieben. Die Auszahlungen sind keine Garantie für einen Kaufzeitpunkt.


### Wirtschaftlicher Vergleich

Die Tabelle zeigt Credits je aktiver Minute aus zwei Seeds. Für die Kampagne wurden die drei regulären Wiederholungsmissionen 4, 8 und 12 zusammengerechnet. Die Expeditionen nutzen die sichere Route ohne Dienstposten. Zusätzliche Quellen bleiben unberücksichtigt.

| Profil | Kampagne | Expedition | Credits pro Expedition |
| --- | ---: | ---: | ---: |
| Früh, S3/R9 | 452–480 | 516–632 | 480 |
| Mitte, S8/R11 | 3.106–3.477 | 3.034–3.137 | 3.024 |
| Spät, S15/R12 | 3.809–3.957 | 3.403–3.743 | 5.769 |

Im späten Profil zahlt Risiko 2 insgesamt 8.653 Credits aus und dauerte median 115,77 s. Die sichere Route benötigte 97,10 s. Die ersten Risikofunde liefern einmal je Sektor einen Core. Die Gegenleistung für das höhere Risiko sind zusätzliche Gegner und der mögliche Verlust der ungesicherten Auszahlung.

Alle Navigations- und Quartierränge zusammen kosten 615.000 Credits und 126 Cores. Nur aus Expeditionen lassen sich höchstens 15 Cores gewinnen. Mindestens 111 Cores müssen bei vollständigem Ausbau aus anderen Quellen kommen. Bei unveränderten späten sicheren Einsätzen entsprächen die Credits allein rund 107 erfolgreichen Expeditionen oder ungefähr 173 Minuten Kampfzeit. Kaufreihenfolge, Ladezeiten, Niederlagen und andere Einnahmen sind dabei ausgeklammert.

## Abschlussprüfung

Die vollständige Suite bestand mit 843 von 843 Tests. Die 29 gezielten Interior-Tests prüfen unter anderem Routen, Fundbuch, Speicherung, Abrechnung, Vorschau und Wegpunktgrenzen. Die Prüfung lief mit SDL-Dummy und einem temporären Datenverzeichnis. Eine manuelle Touch- und Gameplay-Abnahme steht aus.
