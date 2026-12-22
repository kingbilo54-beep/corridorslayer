# SHP-01 – Rumpf-Modul-Kompatibilität

**Status** Verbindliche Konzeptgrundlage für SHP-02 bis SHP-05 und die spätere Interior-Planung. Die folgenden Grenzen und Freischaltungen sind Vorschläge zur späteren Umsetzung. Kaufregeln, Werte, Preise, Spielstände und Grafiken bleiben in dieser Etappe unverändert.

Der [Schiffskonstruktionsstandard](SHP_01_SCHIFFSKONSTRUKTION.md) beschreibt die fünf Ebenen. Das [Ebenenschema](SHP_01_EBENEN.svg) bleibt die Grundlage für die Darstellung.

## 1. Ausgangsdaten

Die acht Außenmodule beginnen regulär auf Stufe 1. [game_data.xlsx](../game_data.xlsx) führt Kanone, Antrieb, Schild, Hangar, Radar und Reparatur jeweils bis 15. Der Reaktor verwendet den Standardwert 15 aus [module_system.py](../module_system.py). Die Panzerung beziehungsweise das Hüllenmodul verwendet die Obergrenze 27 aus [hull_progression.py](../hull_progression.py). Der separate Schiffsrumpf endet bei 12.

[upgrade_unlocks.py](../upgrade_unlocks.py) enthält heute globale Modul- und Rumpfbedingungen für Spielerlevel, einmalig abgeschlossene Missionen, Sektoren, Kerne und teilweise Module. Der aktuelle Rumpfkauf verlangt bei R8 unter anderem K8, Hu8 und Re7. Die folgende Matrix schlägt für den späteren Umbau eine andere Modulbedingung vor. Globale Fortschrittsbedingungen und Preise bleiben als Ausgangspunkt erhalten.

## 2. Maximale installierbare Modulstufen

K = Kanone, A = Antrieb, S = Schild, Hu = Panzerung/Hülle, Re = Reaktor, Ha = Hangar, Ra = Radar, Rep = Reparatur. Die Zahlen sind konstruktive Obergrenzen. Jede Stufe zwischen 1 und der jeweiligen Grenze ist grundsätzlich kompatibel. Ein Kauf erfordert zusätzlich die vorhandenen globalen Bedingungen, Credits und gegebenenfalls Kerne.

| Rumpf | K | A | S | Hu | Re | Ha | Ra | Rep | K/A-Paare innerhalb der Grenzen |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 2 | 3 | 4 | 3 | 4 | 3 | 3 | 4 | 4 | 12 |
| 3 | 4 | 5 | 4 | 6 | 4 | 4 | 5 | 6 | 20 |
| 4 | 5 | 6 | 6 | 8 | 5 | 6 | 6 | 7 | 30 |
| 5 | 6 | 7 | 7 | 10 | 6 | 7 | 7 | 8 | 42 |
| 6 | 7 | 8 | 8 | 11 | 7 | 8 | 8 | 9 | 56 |
| 7 | 8 | 9 | 9 | 12 | 8 | 9 | 9 | 10 | 72 |
| 8 | 9 | 10 | 10 | 13 | 9 | 10 | 10 | 11 | 90 |
| 9 | 10 | 11 | 11 | 14 | 10 | 11 | 11 | 12 | 110 |
| 10 | 11 | 12 | 12 | 18 | 11 | 12 | 12 | 13 | 132 |
| 11 | 13 | 14 | 14 | 23 | 13 | 14 | 14 | 14 | 182 |
| 12 | 15 | 15 | 15 | 27 | 15 | 15 | 15 | 15 | 225 |

K10 ist erstmals auf R9 zulässig. R1 erlaubt ausschließlich K1. Die anderen Module dürfen auf R1 bis 2 ausgebaut werden, sofern die bestehenden Kaufbedingungen erfüllt sind. Frühere Rümpfe behalten ihren Nutzen durch die Wahl zwischen Waffen, Antrieb, Schutz und Unterstützung.

Die Matrix erlaubt 973 Rumpf/Kanone/Antrieb-Kombinationen gegenüber 2.700 bei völlig freien Stufen. Die rechnerische Obergrenze über alle acht Module beträgt 7.731.881.637 Profile. Diese Zahl ignoriert Freischaltungen und Kaufvoraussetzungen. Sie ist keine Anzahl zu zeichnender Schiffe.

## 3. Rumpffreischaltungen

Die folgende Tabelle ersetzt im Konzept ausschließlich den Modulteil der bisherigen Rumpfbedingungen. Für jeden Zielrumpf gelten die feste K-Mindeststufe und **eine** der mit Schrägstrichen getrennten Alternativen. Alle Bedingungen des vorherigen Rumpfs müssen erfüllt sein. In der letzten Spalte stehen die bestehenden globalen Mindestwerte in der Reihenfolge Spielerlevel / einmalige Missionen / abgeschlossene Sektoren / Data Cores. Credits und Rabatte folgen weiterhin der vorhandenen Kaufberechnung.

| Zielrumpf | Kanone mindestens | Eine Alternative genügt | Globale Bedingungen |
| ---: | --- | --- | --- |
| 1 | – | – | Start |
| 2 | – | A ≥ 2 / S ≥ 2 / Hu ≥ 2 / Re ≥ 2 / Ha ≥ 2 / Ra ≥ 2 / Rep ≥ 2 | 2 / 3 / 0 / 0 |
| 3 | K ≥ 2 | A ≥ 2 / S ≥ 2 / Hu ≥ 3 / Re ≥ 2 / Ha ≥ 2 / Ra ≥ 2 / Rep ≥ 2 | 4 / 6 / 0 / 0 |
| 4 | K ≥ 3 | A ≥ 3 / S ≥ 3 / Hu ≥ 4 / Re ≥ 3 / Ha ≥ 3 / Ra ≥ 3 / Rep ≥ 3 | 6 / 9 / 0 / 0 |
| 5 | K ≥ 4 | A ≥ 4 / S ≥ 4 / Hu ≥ 5 / Re ≥ 4 / Ha ≥ 4 / Ra ≥ 4 / Rep ≥ 4 | 9 / 17 / 1 / 0 |
| 6 | K ≥ 5 | A ≥ 5 / S ≥ 5 / Hu ≥ 6 / Re ≥ 5 / Ha ≥ 4 / Ra ≥ 5 / Rep ≥ 5 | 12 / 45 / 3 / 1 |
| 7 | K ≥ 5 | A ≥ 6 / S ≥ 6 / Hu ≥ 7 / Re ≥ 6 / Ha ≥ 5 / Ra ≥ 6 / Rep ≥ 6 | 15 / 60 / 4 / 1 |
| 8 | K ≥ 6 | A ≥ 7 / S ≥ 7 / Hu ≥ 8 / Re ≥ 7 / Ha ≥ 6 / Ra ≥ 7 / Rep ≥ 7 | 18 / 75 / 5 / 1 |
| 9 | K ≥ 7 | A ≥ 8 / S ≥ 8 / Hu ≥ 9 / Re ≥ 8 / Ha ≥ 7 / Ra ≥ 8 / Rep ≥ 8 | 21 / 90 / 6 / 2 |
| 10 | K ≥ 8 | A ≥ 9 / S ≥ 9 / Hu ≥ 10 / Re ≥ 9 / Ha ≥ 8 / Ra ≥ 9 / Rep ≥ 9 | 24 / 110 / 7 / 2 |
| 11 | K ≥ 10 | A ≥ 11 / S ≥ 11 / Hu ≥ 13 / Re ≥ 11 / Ha ≥ 10 / Ra ≥ 11 / Rep ≥ 11 | 27 / 130 / 8 / 3 |
| 12 | K ≥ 12 | A ≥ 13 / S ≥ 13 / Hu ≥ 16 / Re ≥ 13 / Ha ≥ 12 / Ra ≥ 13 / Rep ≥ 13 | 30 / 150 / 10 / 4 |

Die Alternativen gelten für den jeweiligen Rumpfkauf. Ein gewählter Entwicklungsschwerpunkt legt spätere Käufe nicht fest. Ein defensiver oder unterstützender Ausbau kann die Wahlbedingung erfüllen. Für R8 gilt K6 als Mindestanforderung, obwohl R8 bereits K9 zulässt.

### Prüfung der Erreichbarkeit

Die Matrix und die Rumpfbedingungen wurden mit den vorhandenen globalen Bedingungen im Arbeitsspeicher geprüft. Für jeden Übergang R1 → R2 bis R11 → R12 liegt die verlangte Kanone innerhalb der Grenze des vorherigen Rumpfes. Mindestens eine Alternative ist ebenfalls vor dem Kauf des Zielrumpfs erreichbar. Die globalen Modulbedingungen bis zur benötigten Stufe überschreiten dabei nicht die globalen Bedingungen des Zielrumpfes. Alle Modulgrenzen steigen monoton und R12 erreicht die bestehenden Höchststufen.

Für Hu über 15 verwendet der aktuelle Kaufpfad die globale Bedingung der Modulstufe 15. Dadurch kann eine konstruktiv erlaubte Stufe später verfügbar werden. Die wirksame Grenze zum jeweiligen Zeitpunkt ergibt sich aus dem kleineren Wert von Rumpfgrenze und global erreichbarer Modulstufe. Die Option Hu16 für R12 erfordert zusätzlich Spielerlevel 32, 160 Missionen und 10 Sektoren. Die übrigen Alternativen für R12 stehen an der globalen R12-Schwelle grundsätzlich zur Verfügung.

Die Prüfung belegt die strukturelle Erreichbarkeit. Sie misst keine Kaufzeit oder Kampagnensiege. Vor einer Umsetzung sind die bestehenden Wirtschaftssimulationen mit offensiven, defensiven, Drohnen- und ausgewogenen Profilen zu wiederholen. Der Abschluss mit R8–R10 bleibt Ziel. Er hängt auch von Kosten, Einkommen und Kampfleistung ab.

## 4. Grafikplanung

### Vorhandener Bestand

- [Rumpfbilder](../fortress/) für R1–R12 liefern die Silhouetten. Eingemalte Waffen und Antriebe müssen bei einer Trennung überarbeitet werden.
- [Waffenkatalog](../Corridor_Slayer_Spielerwaffen/) enthält zwölf gestaltete Kanonen mit den Ansichten standard und spaet sowie Feuer-, Mündungs-, Projektil- und Einschlagsbildern. [player_weapon_art.py](../player_weapon_art.py) begrenzt den Bildkatalog auf 12. Numerische K13–K15 benötigen deshalb nicht automatisch neue Bilddateien.
- [Antriebsebenen](../antriebe/Antriebsgrafiken_LVL1-12/) enthalten 15 Gehäuse und je 15 Flammen- und Glow-Sheets. Die [Metadaten](../antriebe/Antriebsgrafiken_LVL1-12/meta.json) beschreiben Anker, Skalierung und acht Frames.
- [Hardpoints](../ship_hardpoints.py) und [Werftlayout](../main.py) liefern vorläufige Montagepunkte. Sie müssen für neu gezeichnete Rümpfe visuell abgeglichen werden. Die modularen Aufnahmen und Vordergrundmasken fehlen als eigene Ebenen.

### Visuelle Entwicklungsstufen

Die numerischen Stufen bleiben unverändert. Drei Stufen teilen sich jeweils ein Grundmotiv. Innerhalb einer Gruppe sind dezente Energieakzente möglich. Eine sichtbare Veränderung entsteht bei jedem neuen Rumpf und an den Grenzen der Motivgruppen.

| Motivstufe | Numerische K/A-Stufe | Beispiel vorhandener Quelle | Erster Rumpf mit K / A innerhalb der Grenze |
| --- | --- | --- | --- |
| 1 | 1–3 | Kanone 1 / Antrieb 1 | R1 / R1 |
| 2 | 4–6 | Kanone 4 / Antrieb 4 | R3 / R2 |
| 3 | 7–9 | Kanone 7 / Antrieb 7 | R6 / R5 |
| 4 | 10–12 | Kanone 10 / Antrieb 10 | R9 / R8 |
| 5 | 13–15 | Kanone 12 als Vorlage / Antrieb 13 | R11 / R11 |

Die Quellen sind Kandidaten für Sichtprüfung und Anpassung. Die tatsächliche Nutzung setzt passende Perspektive, Anker und Maßstab voraus. Die zwei Waffenansichten bleiben getrennt. Für Antrieb und Effekte ist zunächst eine gemeinsame, passend gedrehte Ansicht vorgesehen.

### Zielumfang der Dateien

| Ebene oder Effekt | Anzahl PNG-Dateien | Annahme |
| --- | ---: | --- |
| Grundrümpfe | 12 | Ein sauberer Rumpf je Stufe |
| Aufnahmen | 12 | Eine transparente gemeinsame Sockelebene je Rumpf |
| Vordergrundpanzerung | 12 | Eine gemeinsame Verdeckungsmaske je Rumpf |
| Kanonen-Grundbilder | 10 | Fünf Motive in zwei Ansichten |
| Kanonen-Feuersheets | 10 | Fünf Motive in zwei Ansichten |
| Projektile | 5 | Ein Motiv je Waffenstufe, für beide Ansichten nutzbar |
| Mündungsfeuer | 5 | Ein Sheet je Motiv, gemeinsam nutzbar |
| Einschlag | 5 | Ein Sheet je Motiv |
| Antriebsgehäuse | 5 | Ein Gehäuse je Motiv, gemeinsam nutzbar |
| Flammen-Sheets | 5 | Ein Sheet je Motiv |
| Glow-Sheets | 5 | Ein Sheet je Motiv |
| **Summe** | **86** | Unter den genannten Annahmen |

86 ist der Zielumfang dieser sparsamen Aufteilung einschließlich wiederverwendeter Dateien. Es sind keine 86 neu zu zeichnenden Bilder. Bestehende Quellen können nach Prüfung einzelne Positionen abdecken. Falls der Antrieb für R11/12 eine eigene Perspektive benötigt, kommen 15 Dateien hinzu. Zusätzliche Innenausbau-Überlagerungen sind in dieser Zahl noch nicht enthalten.

Aufnahmen und Masken bleiben je Rumpf fest. Module und Effekte werden über dieselben lokalen Anker eingesetzt. Es entstehen keine vollständigen Schiffszeichnungen für jede Kombination. Die Masken müssen alle zulässigen Module verdecken können, ohne Mündungen oder Düsen zu verdecken. Sonst sind kleinere Teilmasken nötig und die Dateizahl steigt.

## 5. Gestaffelter Innenausbau

Für neue Profile öffnet sich die Interior-Ansicht ab R8. Der zentrale Korridor und die Junction dienen ab dann der Navigation. Die acht vorhandenen Raumtypen erhalten folgende vorgeschlagene Zugangsschwellen.

| Rumpf | Neu zugängliche Räume | Konstruktive Außenreserve |
| --- | --- | --- |
| 8 | Kommandozentrale, Hangardeck | Antennensockel und Hangarbucht |
| 9 | Navigation, Forschungslabor | Navigationssensor und Forschungs-Messkopf |
| 10 | Verteidigungsleitstand | Geschützte Emitteraufnahme |
| 11 | Reaktorkammer, Mannschaftsquartier | Energieanschluss und zusätzliche Decksektion |
| 12 | Fertigungsbucht | Geschlossenes Fertigungssegment mit späterer Öffnung |

Ein Raumzugang bedeutet keine kostenlose Raumstufe. Für die drei vorhandenen funktionalen Räume Kommando, Labor und Fertigung gelten weiterhin die jeweiligen Rang-, Kosten- und Fortschrittsbedingungen aus [fortress_room_system.py](../fortress_room_system.py) und [module_system.py](../module_system.py). Der künftige Zugang muss zusätzlich geprüft werden. Die übrigen Räume sind heute überwiegend Navigationsansichten. Ihre späteren Funktionen bleiben separat zu entscheiden.

Sechs mögliche Außenüberlagerungen für Hangar, Forschung, Kommando, Reaktor, Verteidigung und Fertigung werden zunächst nur als freie Flächen mit Ankern vorgesehen. Bestehende Module nutzen nach Möglichkeit dieselbe Aufnahme. Eine spätere Ausbaustufe kann eine geschlossene Abdeckung durch ein freigegebenes Außenbild ersetzen. Eine Überlagerung je Bereich ergibt sechs zusätzliche Dateien, bei zwei getrennten Ansichten bis zu zwölf. Produktion und funktionale Effekte sind nicht Bestandteil dieser Etappe.

## 6. Verlustfreie Behandlung vorhandener Profile

- Beim späteren Laden bleibt jede erworbene Modulstufe samt Rumpf, Wirkung, Ressourcen und Raumfortschritt erhalten. Es gibt keine automatische Herabstufung und keine Erstattung anstelle des vorhandenen Moduls.
- Liegt eine erworbene Stufe über der neuen Rumpfgrenze, bleibt sie aktiv. Das nächste Upgrade ist erst möglich, wenn der Rumpf die **nächste** Stufe zulässt und die übrigen Bedingungen erfüllt sind. Beispiel R3 mit vorhandenem K8 behält K8. K9 wird erst bei zulässiger Rumpfgrenze angeboten.
- Die Rumpfbedingungen prüfen die tatsächlich erworbenen Stufen. Ein vorhandener Überstand darf einen Mindestwert erfüllen. Der Kauf eines höheren Rumpfes bleibt möglich, auch wenn ein anderes Modul noch oberhalb seiner Grenze liegt. Der Überstand erhöht die Grenze für weitere Käufe nicht.
- Bereits ausgebaute Interior-Räume bleiben für Altprofile zugänglich, auch vor R8. Neue Raumkäufe folgen der künftigen Staffelung. Bereits gespeicherte Ränge und Wirkungen bleiben erhalten. Für Profile ohne gebaute Räume gilt die neue Zugangsschwelle.
- Unbekannte oder außerhalb der heutigen absoluten Höchstwerte liegende Daten werden zur Prüfung gemeldet. Keine stille Korrektur. Vor späterer Aktivierung sind Sicherung, schreibfreie Vorschau, wiederholbares Laden und Tests mit isolierten Kopien vorzusehen.

Die Strategie erfordert eine spätere Entscheidung über die Darstellung der Sonderfälle in der Werft. In dieser Etappe wird kein Profil geladen oder geändert.

## 7. Entscheidungen vor SHP-02

1. Matrix und Wahlbedingungen einschließlich der K6-Schwelle für R8 freigeben.
2. Perspektiven und Masken an R1 und R11 als zwei Referenzen prüfen. Danach den Umfang der gemeinsamen Antriebsansicht festlegen.
3. Bestehende Bildteile pro Motiv sichten und die tatsächlich neu zu zeichnenden Ebenen bestimmen.
4. Preis- und Fortschrittssimulation mit R8–R10 und Bestandsprofilen durchführen, bevor Kaufregeln aktiviert werden.
5. Die Innenraum- und Außenanschlüsse mit der späteren Forschungs-, Fertigungs- und Championplanung abstimmen. Das endgültige Bossbalancing folgt nach diesen Systemen. Eine spätere Verstärkung bleibt vorgesehen.
