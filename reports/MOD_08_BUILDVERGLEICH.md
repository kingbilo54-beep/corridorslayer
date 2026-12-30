# MOD-08 · Spezialisierungen im PvE

18 automatisierte Serien mit identischer R12-Ausrüstung, Kanone 12, 24 SP je Einzelbaum, Lunara, Ingenieur, Lyra, Nova und Kuroi. Zwei Belagerungsdrohnen, zwei Jäger, Schutz und Technik. F11, Energie 3/3/2, Stoßanker und Strahlverteiler. Ausgangsprofil und Steuerung gemäß [MOD-02](../tools/probe_mod02.py). 30 Hz, Entscheidungen alle 0,1 s, fester Standort, Seed 1901 für den Serienstart. Feuerpause bei Konter und Absorption, manuelle Modulwahl, Schild bei angekündigten normalen Angriffen, Champions bei Verfügbarkeit. Bei jedem Abschnitt werden Hülle und Laufzeiten übernommen. Kein Kauf, keine Versorgung.

| Nexus | Meisterserie 5–7 in s | Hüllenschaden vor Heilung | Siegel | Zitadelle Belagerung in s | Instabilität Instabil in s | Anpassungen |
|---|---:|---:|---:|---:|---:|---:|
| Arsenal | 96,47 | 21,51 % | 1 | 78,30 | 78,27 | 0 |
| Drohnenkommando | 144,37 | 30,92 % | 2 | 82,33 | 84,40 | 1 |
| Bastion | 139,97 | 19,15 % | 2 | 82,33 | 84,77 | 2 |
| Überleben | 140,23 | 37,56 % | 3 | 77,40 | 84,80 | 2 |
| Kommandant | 139,57 | 29,25 % | 1 | 82,13 | 84,40 | 1 |
| Logistik | 140,60 | 37,56 % | 3 | 82,30 | 80,47 | 2 |

Alle Serien endeten mit drei Siegen. Die Bossserie startet für diesen Vergleich bei Position 5 mit voller Hülle. Arsenal gewinnt beim Tempo, Bastion beim Hüllenschutz. Überleben und Logistik sichern alle drei Ziele. Die Auswertung hängt von Steuerung und SP ab. Bei 36 SP hatte Arsenal in der früheren Probe alle drei Siegel. Drohnenkommando brachte in der Bossserie 114.542 Drohnenschaden gegenüber 48.172 bei Arsenal. Die vergleichsweise geringe zusätzliche Wirkung auf Generatoren bleibt offen. [Messwerte](MOD_08_PVE.json) · [Gradproben](MOD_02_GRADPROBEN.json)

Zitadelle und Instabilität endeten für alle Schiffe mit voller Hülle. Besonders in der Verteidigung fehlt bei diesem Ausbau noch Angriffsdruck. Mit R4 war der Schildimpuls für den Kern entscheidend. In Anomalien erhöht die Wahl der richtigen Schadensquelle die Zahl der wertvollen Anpassungen. Logistik wirkt über den vorhandenen Creditbonus, Kommandant über Unterbrechungen und Champion-Abklingzeiten. Die festen Regeln und die Auswahl der gegnerischen Gruppen hängen allein vom Einsatz ab.

Die Modeinführung enthält Hinweise auf Zielwahl, Schutz und Feldwechsel. Die spätere Balanceabnahme umfasst die fünf Spielmodi mit realen Bedienzeiten, vollständigen Ausrüstungsvarianten, mehreren Seeds, NG+ und den 15 Zweierkombinationen. [Endless-Referenz](MOD_01_BUILD_AUSWERTUNG.md)
