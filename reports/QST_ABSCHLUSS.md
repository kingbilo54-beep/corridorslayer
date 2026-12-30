# CORRIDOR SLAYER · QST-01 bis QST-07

Die Menüs Tagesaufgaben, Wochenaufgaben und Ziele nutzen den RPG-Block des aktiven Slots. Die sieben Aufgaben wurden einzeln auf `codex/combat-campaign-revamp` veröffentlicht.

| Punkt | Umsetzung | Commit |
|---|---|---|
| QST-01 | Vier Tagesaufgaben, feste Auswahl je Periode, Erhalt alter Rotationen | ef9795a |
| QST-02 | Fünf Wochenaufgaben, ISO-Woche, aktive Abschüsse | a3960ac |
| QST-03 | Profilnachweise für Werft, Nexus, Champions, Räume, Forschung, Expedition und Serienabschlüsse | 656dcc8 |
| QST-04 | Zehn Masteries im Reiter Langzeitziele | f87e289 |
| QST-05 | 15 Sektorziele aus unterschiedlichen Missionskombinationen | c63cfe9 |
| QST-06 | Gemeinsame Abholung, Rücknahme bei Speicherfehler, Kartenstatus | d13aea8 |
| QST-07 | Modusabschlüsse als Alternative zu Kampagnenmissionen | 6b3ba0d |

Die Nachprüfungen ergänzten Freischaltungen und korrigierten die SP-Berechnung und die Kartenpositionierung in `0246f3c` und `33f9ae7`. Alle sieben Einzelcommits und beide Korrekturen wurden remote geprüft.

## Fortschritt und Abrechnung

Die Auswahl wird einmal je Tag bzw. ISO-Woche gespeichert. Eine rückwärts gestellte Uhr löst keinen neuen Zeitraum aus. Vor dem ersten Sektorabschluss sind die vier bzw. fünf verfügbaren Aufgaben fest. Danach kommt je ein Bossziel in den Pool. Bestehende alte Perioden bleiben bis zum regulären Wechsel erhalten. Damit können ältere Aufgaben noch bis zum Wechsel einen Modulaufstieg oder Elitegegner verlangen.

Die Missionenzähler akzeptieren alternativ einen gesicherten Endless-Bossprüfpunkt, eine erfolgreiche Expeditionsausfahrt oder einen Vollabschluss in Boss Rush, Fortress Defense oder Anomalien. Die jeweiligen Modusabrechnungen speichern den Questfortschritt mit. Sektorziele zählen jede vorgegebene Mission einmal. Der Status der 20 automatischen Serienprämien stammt aus den bereits gespeicherten Abschlüssen.

Die Masteries verwenden nachgewiesene Ausbaustände, investierte SP, Sternstufen, Forschung, unterschiedliche Missionen, Endless-Tiefe, Expeditionen und unterschiedliche Serienabschlüsse. Die höchsten nachgewiesenen Stände bleiben nach einem Reset erhalten. Gesperrte Ziele erhalten einen Platzhalter.

## Wirtschaft

Rechnerische Spannen für neue Rotationen einschließlich Abschlussbonus. Die Werte basieren auf allen Kombinationen der verfügbaren Ziele. Spielerlevelprämien sind separat.

| Zeitraum | Credits | Data Cores | Juwelen | XP |
|---|---:|---:|---:|---:|
| Tag | 840–1.000 | 1 | 3–5 | 1.330–1.550 |
| Woche | 7.450–8.350 | 2–3 | 62–74 | 15.400–17.200 |

Die 15 neuen Sektorziele ergeben einmalig 6.000 Credits. Die zehn Masteries ergeben zusammen 2.400 Credits, vier Cores und sechs Juwelen. Die fünf zusätzlichen Meilensteine ergeben 1.200 Credits und einen Core. Die Budgetgrenzen der Spielmodi gelten für deren eigene Erträge. Questprämien werden je Zeitraum höchstens einmal abgeholt.

## Prüfung

Die neue Regression deckt Rotationen, Uhrwechsel, alte Spielstände, Nachweise, Sektorwiederholungen, Abholung und Speicherausfälle ab. Mit einem temporären Slot wurden Tages- und Wochenmenü bei 960 × 540, 1280 × 720 und 540 × 960 geöffnet. Nach simulierten Fortschrittsereignissen wurden eine Tageskarte mit 140 Credits und der Bonus mit 240 Credits jeweils zweimal angetippt. Nach Neustart standen 380 Credits und beide Abholmarken im Slot.

Die erste vollständige Regression fand Probleme im Nexus-Profil und in der Kartenanordnung. Die anschließenden gezielten Tests bestanden. Die abschließende vollständige Regression ergab **1.001 bestandene Tests in 104 Modulen, 0 fehlgeschlagene Module**. Bei gemeinsamen Testläufen meldete Windows eine geöffnete temporäre Logdatei beim Aufräumen. Die vollständige Suite nutzt getrennte Prozesse mit explizitem Schließen der Protokolle.

[Regression](../tests/test_qst.py) · [Questlogik](../quest_system.py) · [Meilensteine](../milestone_system.py) · [Master-Roadmap](../MASTER_ROADMAP.md)
