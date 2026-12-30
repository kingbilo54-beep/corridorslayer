# CORRIDOR SLAYER · MOD-01 bis MOD-08

Der Einstieg führt über Hauptmenü → Spielmodi. MOD-01 und MOD-03 waren bereits spielbar. Die sechs weiteren Punkte wurden einzeln auf `codex/combat-campaign-revamp` veröffentlicht. Die Master-Roadmap enthält alle 120 Kennungen.

| Punkt | Umfang | Commit | Gezielte Tests |
|---|---|---|---:|
| MOD-02 | Boss Rush mit drei Routen, vier Graden, acht individuellen Zielen und getrennten Rekorden | 0d00011 | 82 |
| MOD-04 | Fortress Defense mit zwei Standorten und zwei Graden | 20f0b05 | 51 |
| MOD-05 | Anomalien mit zwei Routen, zwei Graden und wechselnden Feldern | 1307d78 | 97 |
| MOD-06 | Modusbudgets, automatische Erstprämien, Meilensteinanzeige | 92abf5c | 88 |
| MOD-07 | Freischaltungen, NG+ und Wiederaufnahme | ff8a58b | 54 |
| MOD-08 | Taktische Hinweise und sechs Nexus-Richtungen im Vergleich | 159eb70 | 99 |

Die Testgruppen überschneiden sich. Die vollständige Regression mit 103 isolierten Testmodulen ergab **991 bestandene Tests und 0 fehlgeschlagene Module**. Die Prüfläufe nutzten temporäre Daten, Pygame mit Dummy-Treibern und automatisierte Eingaben.

## Spielablauf und Entscheidungen

- **Boss Rush** öffnet nach S6, Durchbruch nach S10 und Duell Normal, Meisterserie nach S15 und Durchbruch Normal. Ein Abschluss öffnet den nächsten Grad derselben Route. Nach einem erfolgreichen Präzisionsziel wählen Spieler eine Siegelprämie, 6 % Reparatur oder einmalig eine verbrauchte Verteidigungsladung. Die letzte Begegnung vergibt die Prämie direkt. Der Prüfpunkt ist jeweils nach zwei Siegen erreichbar. [Entscheidungsvorlage](MOD_02_BOSS_RUSH_KONZEPT.md)
- **Fortress Defense** öffnet nach S3, die Zitadelle nach S9. Der Kern beginnt mit 100 Punkten. Ungeschützte Kontakte mit Hüllenverlust kosten 8 Punkte, Projektile 12. Schildimpuls, Ausweichen und vollständige Absorption schützen. Jede intakte Welle gibt 25 % des Basisbetrags zusätzlich. Kernverlust beendet den Einsatz. [Regeln](../fortress_defense.py)
- **Anomalien** öffnen nach S5, Instabilität nach S12. Die Felder wechseln alle 8 bzw. 5 Sekunden. Kanone oder Drohnen erhalten ×1,5, die jeweils andere Quelle ×0,5. Schutz und Überladung verändern Gegnerschaden um ×0,5 bzw. ×1,5. Zwei genutzte Felder pro Gruppe geben 25 % der Basis zusätzlich. [Regeln](../anomalies.py)
- Beide neuen Gruppenmodi haben je drei Begegnungen. Der zweite Grad wird pro Route nach dem ersten Sieg verfügbar. Die vorläufigen 24-h-Budgets liegen bei 24.000 Credits und 4 Data Cores für Fortress Defense und 30.000 Credits und 5 Data Cores für Anomalien. Boss Rush nutzt 60.000 Credits und 12 Data Cores. 20 einmalige Abschlussprämien werden direkt gebucht. [Abrechnung](../mode_series.py)
- Ein Slot kann einen dieser drei Serienläufe offen halten. Bei Unterbrechung wird der aktuelle Kampf vom gespeicherten Beginn erneut gespielt. Bereits verbrauchte Reparaturzellen bleiben verbucht. Ein Wiederanlauf während eines Kampfes schließt den Zeitrekord aus. Die sichere Ausfahrt nach dem zweiten Sieg behält die gesicherten Erträge. [Bedienung](../mode_series_ui.py)

## Laufzeitprüfung

| Probe | Ergebnis |
|---|---|
| Duell Normal, R6, K7, ohne SP | 133,7 s, drei Siegel, 620 Credits, 1 Core und 3 Juwelen. Neustart nach Boss 2 mit 60 Credits und 86,1 % Hülle erfolgreich. |
| Außenposten, R4 | Ohne Schild in Welle 2 verloren. Mit Schild nach 96,8 s gesiegt, 40 Kernpunkte. |
| Außenposten, R6 | 78,3 s, 100 Kernpunkte, 732 Credits, 1 Core und 2 Juwelen. |
| Resonanz, R6 | 72,7 s, zwei Anpassungen, 1.050 Credits, 1 Core und 2 Juwelen. Gespeicherte Wallet geprüft. Wiederholung mit ausgelösten Abschlüssen ergab 400 Credits. |

Die Serienmenüs wurden bei 960 × 540, 1280 × 720, 540 × 960 und 640 × 360 auf vollständig sichtbare, getrennte Klickflächen geprüft. Die 18 vergleichenden PvE-Läufe nutzen ein R12-Schiff mit Kanone 12 und jeweils 24 SP. [Build-Vergleich](MOD_08_BUILDVERGLEICH.md)

Offen sind die manuelle Abnahme, die tatsächlichen Einnahmen über längere Sitzungen und die Balance bei hohen Ausbauständen. Alle sechs R12-Profile überstanden Zitadelle und Instabilität schadlos. Die Boss-Rush-Probe mit K15 zeigte ebenfalls zu geringe Gefahr. Weitere Prüfungen betreffen NG+, die 15 Nexus-Paare und die mobile Speicherlast. [Roadmap 2](../ROADMAP_2_BACKLOG.md)
