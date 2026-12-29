# MOD-01 – Implementierung und Prüfung

## Umfang

Endless ist über die Moduswahl nach S1/15 zugänglich. Startsektor und NG+ sind auf freigeschrittene Werte begrenzt. Druck 1 und 2 erfordern erstmals W50 beziehungsweise W150. Die Herausforderung ist optional und nicht stapelbar. Am Prüfpunkt kann sie für den nächsten Abschnitt gewechselt werden. Fehlen die benötigten Gegnerrollen im Startsektor, werden entsprechende Varianten übersprungen und begründet angezeigt. Die sechs Wellentypen umfassen Schwarm, Belagerung, Elite, Störung, gemischt und Boss. Die Auswahl nutzt feste Rollen und den zulässigen Sektorpool. Bossvorlagen stammen aus belegten Abschlüssen; ältere abgeschlossene Sektoren werden aus dem Kampagnenfortschritt abgeleitet. Auswahl und Regeln hängen nicht von Ausrüstung oder SP ab.

[Regeln und V4-Kurve](../endless_system.py), [PvE-Direktor](../endless_combat.py), [Bedienung](../endless_ui.py) und [Regressionsfälle](../tests/test_endless.py) sind die zentralen Stellen. Die reguläre Kampagne und Wirtschaft V3 bleiben unverändert.

## Regeln und Zustand

Für w ≥ 1 gelten k=(w−1)/100, z=ln(1+k), t=max(0,(w−150)/100), q=0…2. Die normale HP-Kurve ist (1+0,35z+0,65k^1,35)(1+0,025t²)(1+0,15q)/(1+0,15t). Der Schadensfaktor ist (1+0,30z+0,85k^1,45)(1+0,006t²)(1+0,20q)/(1+0,45t). Bossfaktoren ergänzen die stufenweise Steigerung und teilen nochmals durch 1+0,35t beziehungsweise 1+0,60t. Die konkrete Begegnungsbasis wird aus dem Startsektor und der gewählten, bereits besiegten Bossvorlage abgeleitet. Angriffsfenster und individuelle Bossmechaniken bleiben erhalten.

Bis W200 findet alle zehn Wellen ein Bossprüfpunkt statt, danach alle fünf. Die Versorgung erlaubt eine Auswahl je Prüfpunkt, dieselbe Option frühestens am übernächsten Prüfpunkt. Die reguläre Reparatur beträgt 5 % der Maximalhülle, zusätzlich stehen bei erfüllten Bedingungen Reparatur, eine Verteidigungsladung, eine Leihzelle, Scan, Munition oder 20 Kommandopunkte zur Wahl. Leihgaben gelten nur im Lauf.

Der aktive Slot speichert Lauf-ID, Regeln, Rekord, Ausrüstungssignatur, Abrechnungen und den Zustand an Wellengrenzen. Hülle, Cooldowns, Verbrauch, Schuld, Drohnen- und Championzustände werden übernommen. Bei Unterbrechung wird die zuletzt gespeicherte Welle neu begonnen; eine unterbrochene laufende Welle wird nicht mitten im Angriff rekonstruiert. Geänderte Ausrüstung verhindert die Fortsetzung; am gesicherten Prüfpunkt ist eine Ausfahrt möglich. Bei Niederlage oder Aufgabe verfällt nur der ungesicherte Abschnitt.

## Abrechnung

B(s)=floor(40+25(s−1)−15/16·max(0,s−7)²+0,5). Normale Wellen ergeben B, Bosswellen 5B und einen Core. Ein erstmaliger profilweiter Wellenabschluss vergibt ein Juwel über die bestehende Quantum-Wallet. Herausforderungen geben 10 % und Logistik höchstens 15 % zusätzliche Abschnittscredits. Wiederholbare Auszahlungen teilen je Slot ein rollierendes 24-Stunden-Budget von 100.000 Credits und 12 Cores. Die sechs separaten Endless-Meilensteine liegen bei W25/50/100/200/500/1000. Ihre Credits verwenden den festen Referenzwert B(1)=40 als Basis, unabhängig vom Startsektor; Kampagnenmeilensteine für verschiedene Missionen sind ebenfalls abholbar. Erstabschluss und Wallet werden gemeinsam gespeichert, Abschnittserträge am Prüfpunkt. Variantenwechsel setzt den Erstabschlussnachweis nicht zurück. Läufe mit wechselnder Herausforderung erhalten eine eigene gemischte Rekordklasse. Lokale Systemzeit bleibt ohne vertrauenswürdigen Server manipulierbar.

Die eigenständige Meilensteinansicht enthält Kampagne, Endless, Schiffsausbau, Champions, Spielmodi und Langzeitziele. Bestehende Einträge bleiben zugänglich.

**Aktueller Stand** – Die obigen Abschnittswerte und Obergrenzen beschreiben die Einführung. Für wiederholbare Erträge gelten jetzt der [Wellenfaktor und die gestaffelten Limits](MOD_01_WIRTSCHAFT.md). Juwelen und einmalige Meilensteine bleiben unverändert.

## Laufzeitmessung vor der Wirtschaftskorrektur

[Messdaten](MOD_01_RUNTIME_VALIDATION.json) stammen aus dem produktiven PvE-Update mit 30 Hz, Seed 1901 und automatischer Fähigkeitssteuerung. Reproduzierbar mit `python -B tools/validate_endless.py --out <Datei.json>`. Je Profil werden bis zu zehn zusammenhängende Wellen ab W1 und separat ab W91 gespielt. W91 startet mit voller Hülle und ist keine Fortsetzung des W1-Laufs. Die gemessenen Raten sind gesicherte Abschnittserträge pro aktiver Stunde vor weiteren Budgetkürzungen; der Test setzt den Erstabschlussnachweis für den Vergleich zurück.

| Profil / Sektor | Start | Ergebnis | Zeit | Credits/h | Cores/h |
| --- | ---: | --- | ---: | ---: | ---: |
| Früh / S1 | W1 | 10/10 | 389 s | 5.180 | 9 |
| Früh / S1 | W91 | Niederlage | 57 s | 0 | 0 |
| Mitte / S7 | W1 | 10/10 | 484 s | 19.773 | 7 |
| Mitte / S7 | W91 | 10/10 | 787 s | 12.164 | 5 |
| Spät / S15 | W1 | 10/10 | 527 s | 31.550 | 7 |
| Spät / S15 | W91 | 10/10 | 758 s | 21.934 | 5 |

Die einfachen Abschnitte lieferten vor der Korrektur mehr Credits pro Stunde als W91. Der [Vergleich mit der aktuellen Auszahlung](MOD_01_WIRTSCHAFT.md) übernimmt diese Kampfzeiten und ergänzt weitere PvE-Proben. Die früheren [Build-Proben](MOD_01_BUILD_AUSWERTUNG.md) belegen keine ausgeglichene Langzeitverteilung aller Ausrüstungsvarianten. Die automatisierten Proben enthalten kein manuelles Ausweichen und bilden keine belastbare Siegquote ab. Durchgehende Läufe bis W500/1000 benötigen weitere Laufzeit- und Spielabnahme.

## Oberfläche und Prüfung

Pygame-Aufnahmen aus dem regulären Einstieg und temporären Profilen bei 960 × 540

- [Auswahl](../artifacts/MOD01/setup.png)
- [Kampf](../artifacts/MOD01/combat.png)
- [Prüfpunkt](../artifacts/MOD01/checkpoint.png) – für die Ansicht gezielt vorbereiteter Zustand

Die Prüfungen umfassen Regeln, Freischaltungen, deterministische Auswahl, Treffer- und Zustandsübergänge, Abrechnung, Schreibfehler, Slots, Wiederaufnahme und UI-Aktionen. Der isolierte Pygame-Smoke-Test öffnete einen neuen Testslot, spielte Wellen, lud den Slot erneut und prüfte Prüfpunkt und Ausfahrt. Synthetische Maus- und Touchereignisse prüften Start, Feuerpause, Schildimpuls und Herausforderungswechsel. Die visuelle Bedienung mit Touch und ein vollständiger manueller Langzeitlauf stehen noch aus.

Die vollständige Regression bestand mit **976/976 Tests**, ohne Fehler oder übersprungene Tests. Sie wurde in getrennten Prozessen ausgeführt, damit Video- und Grafiktests den Speicher nicht dauerhaft belegen. Der bestehende Meilensteintest prüft nun alle Kategorien und die Scrollgrenzen.

## Laufzeit und Speicher

Headless-Pygame, 60 Frames je Auflösung, gemessen wurden Update und Zeichnen ohne Display-Flip. Der gesamte Prozess belegt einschließlich bestehender Spielressourcen den angegebenen Working Set. Die Probe enthält einen frühen laufenden Kampf und ist keine Lastgrenze für späte Wellen.

| Auflösung | Mittel | P95 | Working Set |
| --- | ---: | ---: | ---: |
| 960 × 540 | 6,27 ms | 9,80 ms | 754,5 MiB |
| 1280 × 720 | 11,06 ms | 15,58 ms | 758,4 MiB |
| 540 × 960, rotiert | 15,79 ms | 27,57 ms | 762,8 MiB |
