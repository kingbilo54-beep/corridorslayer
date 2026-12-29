# MOD-02 · Boss Rush – Entscheidungsvorlage

**Übernommen sind drei feste Routen, Präzisionsziele, Siegel, Versorgung, Prüfpunkte und getrennte Rekorde.** Jede Route erhält vier eigenständige Grade. Die Serie, die Reihenfolge der Bosse und der gemeinsame Schiffsbestand bleiben erhalten. Am Turmwandler spart direkter Beschuss in der Ausgangsprobe 2,73 s, kostet aber rund 2.550 Hülle zusätzlich und lässt beide Generatoren aktiv.

### Entscheidung auf einen Blick

| Zur Freigabe | Empfehlung | Befund |
|---|---|---|
| Schwierigkeit | Normal → Veteran → Albtraum → Meister pro Route. Bis +24 % HP, ×2,50 Basisschaden, kürzere Pausen und frühere Spezialaktionen. | In den letzten drei Kämpfen verlor Arsenal auf Meister vor Heilung 15,15 % statt 3,19 % der Hülle. Die Dauer stieg um 19 %. |
| Wertung | Zwölf Rekordgruppen. Zeit, Präzision und Hüllenschutz separat erfassen. | Bei gleicher Steuerung lag Arsenal in allen drei Kategorien vorn. Gezielter Schildeinsatz ermöglichte auch Bastion + Überleben alle drei geprüften Siegel. |
| Wirtschaft | Ein gemeinsames rollierendes Budget von 60.000 Credits und 12 Data Cores (DC) je Profil als Testwert. Zwölf Einmalprämien separat. | K15 schafft III/Meister im Test schadlos in 104,21 s. Daher die wiederholbaren Cores an vollständige Serien koppeln und keine Core-Prämie für Teilausfahrten zahlen. |

**Status** · Konzept und Messungen. Kein spielbarer Modus, keine Buchung, keine Änderungen an Kampagne, Endless, Nexus, Champions oder Spielständen. Der Höchstgrad ist für das schnelle K15-Profil noch keine verlässlich gefährliche Begegnung.

## 1 · Einstieg, Gegner und Einsatzwerte

In der [Moduswahl](../game_modes.py) zeigt Boss Rush drei Routen. Zugang durch nachgewiesenen Sektorabschluss im Profil, auch bei späterem NG+. Ein bereits vollständig durchlaufener früherer Durchgang zählt. Für II und III zusätzlich die jeweils vorherige Route mindestens auf Normal abschließen. Keine Rumpfpflicht. Die Kampagne bleibt Vorbedingung für jeden neuen Archetyp.

| Route | Zugang | Feste Reihenfolge, darunterliegende Kampagnenvorlagen | H / D | Sichere Stopps nach Boss |
|---|---|---|---:|---|
| I · Duell | S6/15 | Greif 4/15 → Dreadmaw 5/15 → Mantis 6/15 | 24.000 / 120 | 2, Ziel 3 |
| II · Durchbruch | S10/15 + I Normal | Ur-Serpent 7/15 → Greif 4/15 → Mantis 6/15 → Schattenweber 9/15 → Turmwandler 10/15 | 96.000 / 460 | 2, 4, Ziel 5 |
| III · Meisterserie | S15/15 + II Normal | Greif 4/15 → Panzer 13/15 → Schattenweber 9/15 → Mantis 14/15 → Turmwandler 10/15 → Dreadmaw 15/10 → Astralkentaur 15/15 | 1.320.000 / 5.600 | 2, 4, 6, Ziel 7 |

### Vier Grade je Route

| Grad | Voraussetzung innerhalb der gewählten Route | HP-Faktor h | Schadensfaktor d | Freie Angriffspause t | Panzer offen | Turmwandler Waffe / Stampfen | Credit-Faktor |
|---|---|---:|---:|---:|---:|---:|---:|
| Normal | Routenzugang | 1,00 | 1,00 | 1,00 | 3,0 s | 3,0 / 3,8 s | 1,00 |
| Veteran | Normal beendet | 1,06 | 1,35 | 0,86 | 2,8 s | 2,7 / 3,5 s | 1,12 |
| Albtraum | Veteran beendet | 1,14 | 1,85 | 0,72 | 2,6 s | 2,4 / 3,2 s | 1,26 |
| Meister | Albtraum beendet | 1,24 | 2,50 | 0,60 | 2,4 s | 2,1 / 2,9 s | 1,40 |

Ein Vollabschluss genügt unabhängig von Siegeln und Verbrauch. Ausfahrt und Niederlage schalten keinen Grad frei. So öffnet I/Meister keinen höheren Grad auf II. Ein Wechsel zu NG+ bewahrt die Nachweise. Auswahl, Sperrgrund und persönliche Bestleistung stehen nebeneinander.

Für Position i ab 1 mit n Bossen gilt **f = 1 − 0,05 × (n − i)**. HP je Form = **rund(H × f × h / 2)**, Basisschaden = **rund(D × f × d)**. Einmal am Ende runden. III/5 hat auf Normal 594.000 HP je Form und 5.040 Basis, auf Meister 736.560 HP und 12.600 Basis. Jeder Generator hat entsprechend 59.400 bzw. 73.656 eigene HP. III/7 erreicht auf Meister 818.400 HP je Form und 14.000 Basis. Keine weitere Skalierung mit NG+, Ausrüstung, Spielzeit oder Erfolgsquote.

**Druck je Grad** · Änderungen gelten kumulativ und nutzen die vorhandenen [Angriffsfolgen](../boss_attack_sequences.py).

- **Normal** übernimmt die bisherigen Vorlagen. Der Faktor t multipliziert ausschließlich die freie Wartezeit nach einer fertigen Sequenz. Die Tabellenwerte für Panzer und Turmwandler sind absolute Ersatzzeiten für deren eigene Zustände. Diese Zeiten niemals zusätzlich mit t multiplizieren.
- **Veteran** lässt den Greif in Form 2 nach dem Sturzflug zuerst mit den Krallen, dann mit den Flügeln zuschlagen. Die offene Phase des Panzers wird kürzer. Der Schadensfaktor ×1,50 während der Öffnung bleibt bestehen.
- **Albtraum** lässt Dreadmaw bei bereiter Spezialfähigkeit schon nach einem regulären Angriff statt nach zwei absorbieren bzw. Leben entziehen. Mantis prüft nach einem anrechenbaren Angriff die Konterhaltung. Der Schattenweber setzt nach dem Hinterhalt zuerst die vorhandene Beinkombination ein. Abklingzeiten bleiben wirksam.
- **Meister** eröffnet die zweite Form des Kentauren mit Sturmangriff → Lanzen → Schwung. Mantis beginnt Form 2 mit Dash und nutzt die bestehende Anschlussfolge einschließlich Distanzprüfung. Die Ur-Serpent behält Doppelbiss und Rückkehr, mit freier Pause von 0,87–1,17 s statt 1,45–1,95 s. Beim Turmwandler wirken kürzere Nachladezeiten nur, solange sein jeweiliges System aktiv ist.

Vorwarnungen, Kontaktframes, Rückkehrbewegungen, Unterbrechungsfenster, Spezial-Recovery und Transitionen laufen unverändert. Kein zweiter Angriffsstrang. Das Gegenfenster für ein Siegel verlängert die Kampfpause nicht. Der Größenunterschied der Hüllen bleibt ein verdienter Vorteil.

Die [Kampagnenvorlagen](../pve_system.py) liefern nur Verhalten, Panzerung, Angriffs- und Phasenfaktoren sowie Grafik. Die obigen Werte ersetzen die HP- und Schadensbasis genau einmal. Auch die spezielle Attackenregel des Astralkentauren aus 15/15 muss für alle Teilnehmer derselben Route identisch festgelegt sein. Für den Entwurf den Referenzangriff aus NG+0 mit ×1,85 übernehmen, kein zweiter Aufschlag. [Transformationen](../boss_phases.py) unverändert mit Schadenssperre, ohne Übertrag und ohne Zwischenprämie. Zeit läuft durch Verwandlung und Tod. Alle acht ausgewählten Archetypen haben zwei registrierte Formen. Kein Hinzufügen fiktiver Schwachstellen.

Boss Rush verzichtet auf Wellen, Pflichtgruppen und Endloswachstum. Die Abfolge ist vor dem Start vollständig sichtbar. In III folgt auf die Panzeröffnung ein Gegner mit wechselnder Reichweite. Vor dem Finale konkurrieren Generatorbeschuss, Feuerpause und Lebensentzug um Abwehr und Unterbrechungen. Die Reihenfolge bleibt für Rekorde fest. Das Team wird für die ganze Serie gewählt.

## 2 · Ein Präzisionsziel pro Sieg

Ein erfolgreicher Boss liefert höchstens **ein Siegel**. Es ist eine Wahl im laufenden Versuch, keine neue Wallet. Kriterien prüfen die reale Trefferquelle, das Angriffsereignis, den Phasenzustand und den endgültigen Hüllenverlust vor Heilung. Für mehrteilige Angriffe alle Kontakte derselben Auslösung summieren. Ein Schadensaufschub zählt zu seinem Ursprungsangriff. Ein Treffer im Gegenfenster benötigt positiven Körperschaden aus einer beliebigen regulären Quelle. Zeitfenster laufen in Simulationssekunden.

| Boss | Bedingung für das Siegel |
|---|---|
| Greif | Einen angekündigten Sturzflug mit höchstens 1 % Maximalhüllenverlust überstehen und innerhalb von 2 s nach Ende des Trefferfensters zurückschlagen. |
| Dreadmaw | Eine Absorption mit null aufgenommener Energie beenden oder sie per gültigem EMP unterbrechen. In Form 2 darf Lebensentzug insgesamt höchstens 1 % Maximalhülle abziehen. |
| Mantis | Die erste Konterhaltung ohne ausgelösten Gegenangriff überstehen und in der 2-s-Recovery treffen. Die Vorbereitung dauert 1 s, die Haltung maximal 2 s. Geschosse im Flug bleiben relevant. |
| Ur-Serpent | Beide Kontakte eines Doppelbisses zusammen unter 2 % Maximalhüllenverlust halten und in den nächsten 2 s treffen. |
| Schattenweber | Einen Hinterhalt mit höchstens 1 % Verlust überstehen und innerhalb von 2 s nach dem letzten Kontaktfenster treffen. |
| Koloss-Panzer | In einer einzelnen Erholung (je Grad 3,0 bis 2,4 s) nach dem Rollen mindestens 12 % des ersten HP-Pools abtragen. Bestehende Körpertrefferfaktoren geschlossen ×0,35, rollend ×0,65, erholt ×1,50. |
| Turmwandler | Beide realen Generatoren vor der Transformation zerstören. Jeder hat 10 % der ersten Form. Hauptwaffe bei zwei/einem/keinem Generator mit 100/60/0 % Leistung, bei Ausfall beider ×1,25 Körperschaden. Stampfen bleibt gefährlich. |
| Astralkentaur | Den ersten tatsächlich begonnenen Sturmangriff in Form 2 mit höchstens 2 % Verlust beantworten und binnen 2 s ab Ende des Kontaktfensters treffen. |

**Keine Wartepflicht.** Fällt eine Form, bevor sie die verlangte Sequenz erstmals begonnen hat, zählt die Teilaufgabe bei höchstens 2 % Hüllenschaden in dieser Form ebenfalls als erfüllt. Ein bereits ausgelöster Konter oder aufgeladener Gegenschlag lässt sich so nicht nachträglich neutralisieren. Bei ausgebliebenem Lebensentzug zählt der tatsächliche Verlust von null. Generatoren haben keine Ersatzbedingung. Ein verpasstes Siegel blockiert nie den Sieg. In der AK-Probe dauerte Dreadmaws erste Form einschließlich Anflug und Übergang 14,27 s, ohne dass die Steuerung eine Feuerpause anforderte. Deshalb bei der Implementierung die Ereignisse gegen [Angriffsfolgen](../boss_attack_sequences.py), [Mantis](../mantis_mechanics.py) und [Dreadmaw](../dreadmaw_mechanics.py) prüfen.

## 3 · Ressourcen, Risiko und Bedienung

- Start mit regulärer voller Hülle, einem realen Ausrüstungsstand und den normalen Anfangsladungen. Zwischen Kämpfen bleiben Hülle, Cooldowns, Technik- und Logistikladungen, Kommandopunkte, Reparaturzellen, Scan, Munition, Reserven, Verteidigungsladungen und Einmaleffekte erhalten. Keine Mitnahme gegnerischer Projektile, Markierungen oder zielgebundener Aktionen. Laufende Eigenbuffs und ihre Restzeiten unverändert übernehmen. Keine Regeneration durch Warten im Menü. Offene Schadensschuld vor jedem Sieg begleichen. Gleichzeitiger Tod ist eine Niederlage.
- Nach jedem Sieg mit Siegel **entweder** Prämie vormerken **oder** sofort 6 % Maximalhülle reparieren **oder** eine ausgegebene Verteidigungsladung zurückgeben. Eine Rückgabe je Lauf, keine Wiederherstellung der F11-Reserve, keine Überschreitung der Startkapazität. Pro Lauf maximal 1/2/3 Versorgungen in I/II/III. Unnütze Optionen sperren. Kein Aufsparen. Am Endboss nur Prämie. Ein verdientes, ausgegebenes Siegel zählt für die Wertung. Ohne Siegel bleibt die Reise möglich. Die Proben unten verwendeten keine solche Versorgung.
- Nach geraden Siegen automatisch verdiente Prämien sichern, dann ausfahren oder mit dem Bestand weiter. Niederlage oder Aufgabe verwirft den ungesicherten Abschnitt. Keine Wiederbelebung. Ausfahrt gibt keinen Vollabschluss. Verbrauch bereits eingesetzter Gegenstände bei Abbruch nicht zurückrollen.
- Ein aktiver Versuch pro Slot mit Lauf-ID, Regelversion, fester Reihenfolge, Zufallszustand, Loadout-Signatur und Ressourcenprotokoll. Zustand bei jedem Bossbeginn und jeder Versorgungsentscheidung atomar speichern. Bei Unterbrechung denselben Boss mit demselben Startzustand und Seed wiederaufnehmen. Angefangene, bereits protokollierte Verbräuche beim Nachspielen gegen dieselbe Reservierung verrechnen. Wiederanlauf als solcher kennzeichnen und von Zeitrekorden ausnehmen. Keine zweite Auszahlung. Bei Schreibfehler bleibt die letzte bestätigte Transaktion maßgeblich. Veränderte Konfiguration erlaubt nur Aufgabe mit bereits gesicherten Erträgen. [Endless-Sicherung](../endless_ui.py) als technisches Vorbild, getrennte Datensätze.
- HUD mit Route, Grad, Bossindex, Phasenbalken, einem kurzen Zieltext und aktuellem Siegelstatus. Modulmarken direkt an den Generatoren. Bestehende Feuerpause, Zielwahl, Champions, Befehle und Abwehr bleiben an ihren Plätzen. Keine zusätzliche Kampftaste. Zwischenbild mit Folgeboss, Ressourcen, drohendem Verlust und Versorgungswahl.
- Rekorde pro Slot, Route, Grad und Regelversion getrennt nach schnellstem Vollabschluss, meisten Siegeln und geringstem kumuliertem Hüllenschaden relativ zum Maximum. Gleichstand entscheidet die Zeit. Zusätzlich Position bei Niederlage, Phasensplits, Modulzeit und -schaden, Schaden je Quelle, Absorption, erfolgreiche Unterbrechungen, Heilung, verbrauchte Ressourcen und gesicherte/verfallene Erträge speichern. Bronze für Abschluss, Silber ab 2/4/5 Siegeln, Gold für alle. Ein eigenes sichtbares Goldabzeichen je Route und Grad belohnt präzise Wiederholungen. Bei Niederlage oder Ausfahrt nur Zwischenbestleistung speichern. Alle zwölf Rekordgruppen bleiben unabhängig, auch bei Gradwechsel und NG+.

## 4 · Numerische PvE-Proben

### Ausgangsmessungen auf Normal

**Gemessen** im bestehenden PvE-Update bei 30 Hz, aktive Gegner, automatisierte Entscheidungen mit 10 Hz, Startseed 1901 plus Bossposition, identische Starts je Vergleich. Fünf kurze Reihen einschließlich Rückkehr eines überlegenen Schiffs und 14 isolierte Turmwandler-Proben, insgesamt 39 Kämpfe. Jeder erreichte beide Formen und endete vor dem Messabbruch von 150 s. Ein Seed ist keine belastbare Siegquote. Die Reihen nutzen dasselbe Kampfobjekt mit übernommener Hülle, Timern und Verbrauch. Das Testwerkzeug setzt nur die temporären Gegnerwerte, wechselt die Begegnung und entfernt verbleibende Geschosse. Keine produktive Rush-Logik. Die neue Siegelwertung, Auszahlungen und Wiederaufnahme sind ungetestete Vorschläge.

| Route und tatsächlich verwendetes Profil | Siege | Aktive Zeit | Hüllenschaden vor Heilung | Resthülle |
|---|---:|---:|---:|---:|
| I · R6 Arsenal 24 SP | 3/3 | 79,47 s | 1.646 | 80,32 % |
| II · R9 Überleben 24 SP | 5/5 | 177,37 s | 9.230 | 100 % |
| III · R12 Arsenal + Kommandant 36+36 | 7/7 | 163,94 s | 32.799 | 92,15 % |
| III · R12 Drohnenkommando + Überleben 36+36 | 7/7 | 277,07 s | 76.483 | 100 % |
| I · dasselbe R12 mit Arsenal + Kommandant | 3/3 | 34,03 s | 0 | 100 % |

Profile in der Reihenfolge **Kanone / Antrieb / Schild / Panzerung / Reaktor / Hangar / Radar / Reparatur**. [Rumpfgrenzen](../upgrade_unlocks.py) und SP-Verteilungen geprüft. Die Zeit bis zum Erwerb wurde nicht neu simuliert.

- R6, Level 30, 7/7/5/5/6/4/5/5, 4.075 HP, drei Jäger. R9, Level 40, 9/9/8/10/8/8/8/8, 24.831 HP, eine Belagerungsdrohne und fünf Jäger, Hangar und Kommando II, Fokusfeuer und Sperrfeuer ausgerüstet. Beide ohne Champions.
- R12, Level 60, 12/13/12/16/12/12/12/12, 368.039 HP mit Lunara ohne Bastion. Hangar V mit zwei Belagerungsdrohnen, zwei Jägern, Schutz und Technik. Kommando V mit Fokusfeuer, Totaloffensive und Letzter Bastion. Reguläre Gefechtsleitung und Wartung, Reaktor II auf 3/3/2, Verteidigung III mit Stoßanker und Strahlverteiler. Standardkanone ohne Munition, F11 in Feldkonfiguration. Kapitän Lunara, Ingenieur, Lyra, Nova, Kuroi mit fünf Sternen, Level 80 und jeweiliger erster Fähigkeit. Vergleich mit Solaris statt Lunara sowie F01 statt Standard jeweils separat.
- Die Steuerung nutzt u. a. Feuerpause, Modulwahl, verfügbare Champions, Fokusfeuer, Totaloffensive und Abwehr. Feste Schiffsposition ohne manuelles Ausweichen. Ausrüstung bedeutet keine garantierte Auslösung. Alle drei Reparaturzellen blieben erhalten. F11-Reserve, zusätzliche Versorgung und manuelle Notfallrotation wurden nicht ausgeschöpft.

**Einzelprobe III/5, R12 mit 24 SP pro Baum.** Gleiche Ausrüstung, volle Hülle, beide Generatoren manuell priorisiert. Die Zeit bis zum Abschalten enthält den Anflug. Die Spalte Verlust summiert den Schaden nach Schutz vor Regeneration.

| Baum | Zeit | Beide aus | Verlust | Rest | Taktische Konsequenz |
|---|---:|---:|---:|---:|---|
| Arsenal | 30,47 s | 11,67 s | 0 | 100 % | Schnellster Abschluss. Früher Phasenwechsel kann lange Champion-Aktionen verwerfen. |
| Drohnenkommando | 43,00 s | 12,23 s | 4.932 | 98,86 % | 30.390 Drohnenschaden am Körper. Große Ziele allein garantieren keinen Modulvorteil. |
| Bastion | 44,13 s | 12,23 s | 4.380 | 99,12 % | 413.044 Maximalhülle und geringerer Verlust bei gleicher Rohbelastung wie Drohnenkommando. |
| Überleben | 42,47 s | 12,23 s | 1.856 | 100 % | Regeneration lohnt sich vor allem über die längere Serie. |
| Kommandant | 39,77 s | 12,23 s | 4.932 | 98,84 % | Drei Markierungen, drei Kettenauslösungen und neun Champion-Aktivierungen. |
| Logistik | 44,07 s | 12,23 s | 1.856 | 99,71 % | Zielbare Bosszeit speist Ladungen. Ökonomischer Vorteil über vorhandene Bergung. |

### Was das Ergebnis tatsächlich trägt

1. **Module.** Ohne manuelle Priorität lieferte die D-Flotte 18.321 Modulschaden bei 118.800 benötigten HP. Der Tausch der beiden Belagerungsdrohnen gegen Jäger senkte diesen Wert auf null. Bei manueller Wahl steuerten die Champions bereits 59.400 und die Kanone 57.454 bei. Beide Flotten schalteten die Generatoren nach 12,23 s ab. Der vorhandene ×1,40-Modulbonus hilft, der Vorteil durch die Drohnen allein war klein. Kein künstlicher Typbonus. Für die spätere Prüfung zuerst die Zielbindung, Flugzeit und Übertragungsverluste bei Modulwechsel prüfen. Die Alternative ohne Wahl und ohne Belagerung war mit 40,47 s und nur 493 Hüllenschaden sogar besonders günstig. Das Siegel gibt der gezielten Demontage einen eigenen Zweck.
2. **Abwehr.** D ohne manuelle Modulwahl lieferte bei gleicher Rohbelastung 10.027 verlorene HP ohne aktive Abwehr und 7.482 mit der automatischen Abwehrfolge. Ein einzelner Schildimpuls kurz vor dem ersten Strahl blieb bei 10.027. Eine Kontaktprüfung ohne Schildimpuls bestätigte, dass die Schutzdrohne beim ersten Strahl nach 11,7 s alle 5.888 verbleibenden Schadenspunkte abfing. Deshalb den Einsatz am Kontakt auswerten, nie bloß einen Tastendruck. Beim Turmwandler bleibt das bestehende EMP-Fenster von 0,45 bis 1,55 s innerhalb der 2-s-Ladung. K6 eröffnet die Unterbrechung. In der AK-Serie wurde eine Unterbrechung registriert.
3. **Champions und Forschung.** Solaris statt Lunara verkürzte dieselbe D-Modulprobe auf 37,97 s bei 328.606 statt 368.039 Start-HP. Solaris verstärkt eine Salve um 25 % mit 10 s Abstand. Lunara bietet +12 % Hülle und Schutz gegen einzelne Bossereignisse. Kurois Kontakte bei 2,875/3,5/4,25/5,5 s mit genügend Vorlauf zur Transformation einplanen, Lyras Bonus rechtzeitig vorbereiten. Kommandant verkürzt Cooldowns, keine Cast-Zeiten. F01 statt Standard benötigte in diesem Versuch 45,50 s. Kein Nachweis einer allgemeinen Waffenrangfolge.

### Ergänzende Gradproben

[Messdaten](MOD_02_GRADPROBEN.json) aus neun gezielten automatisierten Proben mit **33 einzelnen Bosskämpfen**. Nur die temporären Testobjekte und ihre im Messprozess geltenden Konfigurationswerte wurden variiert. Veteran und Albtraum sind interpolierte Vorschläge. Gespielt wurden die beiden Endpunkte Normal und Meister. Die folgenden Siegel sind nachträglich anhand protokollierter Ereignisse bewertet. Kein Bonus, keine Siegelversorgung und keine Wallet-Buchung im Kampf.

**Vergleich III/5–7** · Turmwandler → Dreadmaw → Astralkentaur. Voller Start bei Boss 5, anschließend Hülle, Ladungen und Abklingzeiten übernommen. Gleiche R12-Ausrüstung mit Kanone 12, 36 SP, Seed 1901 plus Bossposition, identische Steuerung außer der letzten Zeile. A, K und D jeweils ein voller Einzelbaum. BU verwendet 24 SP Bastion und 12 SP Überleben. Alle Verteilungen wurden gegen den Katalog validiert.

| Grad / Build | Gesamtzeit | Hüllenschaden vor Heilung / Max. | Endhülle | Siegel in Reihenfolge 5 / 6 / 7 |
|---|---:|---:|---:|---|
| Normal · Arsenal | 71,14 s | 11.753 / 3,19 % | 96,99 % | Ja / Ersatz / Ja |
| Meister · Arsenal | **84,96 s** | **55.742 / 15,15 %** | 85,34 % | Ja / Ja / Ja |
| Meister · Kommandant | 134,30 s | 158.647 / 43,11 % | 93,62 % | Ja / Ja / Nein |
| Meister · Drohnenkommando | 143,26 s | 114.105 / 31,00 % | 87,65 % | Ja / Nein / Ja |
| Meister · BU | 142,70 s | 84.851 / 20,54 % | 91,42 % | Ja / Nein / Ja |
| Meister · BU, Schild für Lebensentzug reserviert | 140,97 s | 129.749 / 31,41 % | **100 %** | Ja / Ja / Ja |

**Arsenal dominiert in der Standardsteuerung dieser Teilserie.** Es war am schnellsten, nahm relativ am wenigsten Schaden und erreichte alle drei Ziele. Die höhere Endhülle anderer Builds entsteht auch durch Heilung. BU erreichte nach gezielter Steuerung ebenfalls drei Siegel und die höchste Endhülle, jedoch mit höherem Gesamtschaden. Die getrennten Rekorde bleiben sinnvoll. Ein genereller Vorteil in allen zwölf Wettbewerben ist aus dieser Probe nicht ableitbar.

- **Präzision.** Die Generatoren fielen jeweils in Form 1. Auf Normal fiel Dreadmaws erste Form bei Arsenal ohne Absorptionsversuch und ohne Hüllenverlust. Auf Meister begann die Absorption nach 10,97 s. Die rechtzeitige Feuerpause hielt die aufgenommene Energie bei null. Der Lebensentzug kostete D 4.681 HP bei 3.680 erlaubten und BU 4.157 bei 4.130 erlaubten. Ein auf diesen Moment verschobener Schildimpuls unterbrach ihn für BU ohne Verlust. Der abgewehrte erste Sturmangriff in Form 2 wurde bei Arsenal nach 0,08 s und bei BU nach rund 0,9 s mit Körperschaden beantwortet.
- **Kommandant.** Drei erfolgreiche Unterbrechungen, neun Markierungen und 29 Champion-Aktivierungen. Dreadmaw kam weder zur aktiven Absorption noch zum aktiven Entzug. Der erste Sturmangriff in Form 2 kostete 26.940 HP statt der erlaubten 7.361. Rechtzeitiges Gegenfeuer allein genügte nicht. Die Steuerung nutzte kein manuelles Ausweichen.
- **Belagerung.** Zwei Belagerungsdrohnen statt zweier Jäger steigerten bei D36 den gesamten Modulschaden der Drohnen einschließlich Staffelschlag von 3.750 auf 4.906 (+30,8 %). Bei manueller Zielwahl fielen beide Generatoren in beiden Fällen nach 14,03 s. Der Kampf dauerte mit Belagerung 52,33 statt 49,47 s. Der Effekt ist real, aber für diesen Verbund nicht entscheidend. Zunächst Zielbindung, Übertreffer und Flugzeiten prüfen. Kein pauschaler Bonus für die Rolle.
- **Vollserie III.** AK mit 72 SP und K12 erreichte auf Meister 7/7 in 173,39 s bei 77,54 % Resthülle. Auf Normal waren es 163,94 s und 92,15 %. Die Zeit stieg damit nur um 5,8 %, der erlittene Hüllenschaden von 32.799 auf 86.820. Nur K12 gegen K15 getauscht ergab auf Meister 104,21 s bei null Hüllenschaden. Dreadmaw erreichte in diesem Lauf keine Absorption. Der Sieg darf schnell sein. Für die spätere Abnahme getrennt protokollieren, wie viele Siegel durch aktive Erfüllung oder die Schnellabschlussregel entstehen. Keine Aussage über die Gesamtzahl der Siegel im Siebenerlauf aus den drei Teilzielen ableiten.

**Offener Balancepunkt.** Bei der manuellen Abnahme zuerst die zeitliche Lage des ersten relevanten Angriffs, die Wahl zwischen Unterbrechen und Aufsparen sowie die Wirkung der Schutzdrohne prüfen. Solange Arsenal auch dort alle Wertungen gleichzeitig anführt, bleibt die Build-Balance offen. Kein Eingriff in Nexus oder einzelne Profile.

## 5 · Wirtschaft und Abrechnung

**Empfehlung für die erste Spielprobe** · Ein gemeinsames rollierendes Budget von **60.000 Credits und 12 DC pro Profil in 86.400 s** umfasst alle zwölf Kombinationen, einschließlich Logistik, Wiederholungen und Ausfahrten. Die bisherigen Vorschlagswerte 24.000/4 sind damit abgelöst. Die neue Obergrenze ist im Vergleich zur Kampagne vertretbar, über kurze Zeiträume kann Boss Rush jedoch deutlich lukrativer als Endless sein. Keine weiteren Tagespflichten, keine Auszahlungssperre für Rekorde und Einmalprämien.

### Zwölf Belohnungsstufen

Die ersten beiden Zahlenspalten zeigen die wiederholbaren Erträge. Die drei rechten Spalten kommen einmalig je Route und Grad hinzu. Bei Erstabschluss zählt derselbe Lauf auch regulär. Die Spanne reicht von null bis zu allen behaltenen Siegeln, vor Logistik.

| Route | Grad | Credits je Serie | DC je Vollabschluss im Mittel | Erstcredits | Erst-DC | Erst-Juwelen |
|---|---|---:|---:|---:|---:|---:|
| I | Normal | 90–120 | 0 | 500 | 1 | 3 |
| I | Veteran | 100–134 | 1/20 | 700 | 1 | 4 |
| I | Albtraum | 113–151 | 1/15 | 950 | 2 | 5 |
| I | Meister | 126–168 | 1/12 | 1.250 | 2 | 6 |
| II | Normal | 650–850 | 1/4 | 1.500 | 2 | 5 |
| II | Veteran | 728–952 | 1/3 | 2.000 | 2 | 6 |
| II | Albtraum | 819–1.071 | 2/5 | 2.600 | 3 | 7 |
| II | Meister | 910–1.190 | 1/2 | 3.300 | 3 | 8 |
| III | Normal | 1.750–2.240 | 1/2 | 4.000 | 3 | 7 |
| III | Veteran | 1.960–2.508 | 3/5 | 5.200 | 3 | 8 |
| III | Albtraum | 2.205–2.822 | 2/3 | 6.600 | 4 | 9 |
| III | Meister | 2.450–3.136 | 3/4 | 8.200 | 5 | 10 |

Alle zwölf Einmalprämien zusammen ergeben **36.800 Credits, 31 DC und 78 Juwelen**. Kein weiterer Anspruch durch NG+, Regelversion, Schwierigkeitswechsel oder erneutes Laden.

**Credits.** Basis je besiegtem Boss / behaltenem Siegel / vollständig abgeschlossener Route bleibt I 20/10/30, II 80/40/250, III 150/70/700. Am Prüfpunkt die seit Laufstart gesicherte Basissumme mit Gradfaktor und (1 + Logistik) multiplizieren, dann abrunden. Nur die Differenz zur zuvor abgerechneten Bruttosumme auszahlen, begrenzt auf das noch freie Budget. Das vermeidet Rundungsverluste und spätere Nachzahlung gekappter Beträge. Logistik nutzt die [vorhandene Berechnung](../endless_ui.py) bis +15 %, bei L24 und Radar 12 beispielsweise +10,14 %. Kein separater Kampagnenloot, keine Missions-EXP, Forschungssprünge oder weiteren L4-Core-Buchungen. Kampfwirksame Auslöser bleiben erhalten.

**Cores.** Nur komplette Siege zählen, getrennt je Route und Grad. Eintrag p/q bedeutet beim n-ten Abschluss **floor(n × p/q) − floor((n−1) × p/q)** ganze DC. Beispiel III/Meister zahlt im Viererzyklus 0, 1, 1, 1. Der Startbildschirm zeigt die nächste Auszahlung. Weder Zufallswurf noch neue Teilwährung. Bei ausgeschöpftem Budget zählt der Abschluss weiter, überschüssige Ansprüche verfallen. Der bisher vorgeschlagene garantierte Core bei jedem III-Sieg hätte bei 104,21 s rund 34,55 DC/h vor Limit gebracht. Der neue Höchstsatz ergibt 25,91 DC/h. Die gesenkten Grundraten auf II und III lassen Spielraum für die höheren Grade.

### Prüfung des gemeinsamen Budgets

**Modell auf gemessenen Kampfzeiten**, ohne Erstprämien, Logistik, Menüzeit oder Niederlagen. Die letzte Spalte zählt konservativ nur vollständige Serien innerhalb der ersten 60 aktiven Minuten mit frischem Budget und Zählerstand null. Eine noch laufende Serie kann bereits gesicherte Teilcredits enthalten.

| Profil / Route | Sekunden | Credits/h vor Limit | DC/h vor Limit | Ganze Serien in 60 min · Credits / DC nach Limit |
|---|---:|---:|---:|---:|
| R6 A · I Normal | 79,47 | 4.077–5.436 | 0 | 45 · 4.050–5.400 / 0 |
| R12 AK · I Normal | 34,03 | 9.521–12.695 | 0 | 105 · 9.450–12.600 / 0 |
| R9 U · II Normal | 177,37 | 13.193–17.252 | 5,07 | 20 · 13.000–17.000 / 5 |
| R12 DU · III Normal | 277,07 | 22.738–29.105 | 6,50 | 12 · 21.000–26.880 / 6 |
| R12 AK K12 · III Normal | 163,94 | 38.429–49.189 | 10,98 | 21 · 36.750–47.040 / 10 |
| R12 AK K12 · III Meister | 173,39 | 50.868–65.111 | 15,57 | 20 · 49.000–60.000 / 12 |
| R12 AK K15 · III Meister | 104,21 | 84.637–108.335 | 25,91 | 34 · 60.000 / 12 |

Bei AK K12 bringt Meister trotz längerer Dauer rund **32,4 % mehr Credits pro Stunde** als Normal bei gleicher Siegelquote. Die zwölf Cores sind nach 16 vollständigen Meisterserien erreicht, mit K12 nach rechnerisch 46,2 und mit K15 nach 27,8 aktiven Minuten. Die Credit-Grenze wird bei K15 spätestens nach 20–25 vollständigen Serien erreicht, abhängig von den behaltenen Siegeln. Bei Ausfahrt nach 2/4/6 Bossen auf III/Meister ergibt K15 selbst mit allen bis dahin behaltenen Siegeln höchstens 76.469/79.242/72.282 Credits/h und null DC. Der niedrigste vollständige Ertrag übertrifft alle drei Raten.

**Wann lohnt der Aufstieg?** Bei gleicher Siegelquote und Erfolgsrate dürfen die Kämpfe gegenüber dem vorigen Grad vor Rundung knapp 12,0 %, 12,5 % bzw. 11,1 % länger dauern, bevor der Credit-Vorteil je Stunde verschwindet. Bei AK K12 genügt auf Meister gegenüber einem stets gewonnenen Normal-Lauf eine Erfolgsquote von rund 76 % für Credits und 71 % für Cores. Gerechnet wurde konservativ mit voller Versuchsdauer und null Teilprämie bei Niederlage. Das sind wirtschaftliche Schwellen vor Limit, keine gemessenen Siegquoten.

**Einordnung.** Die [Vergleichsmessung](MOD_01_WIRTSCHAFT.md) mit einem anderen R12-K15-Profil ohne SP ergab in S15 für Endless W91–100 41.675 Credits und 9,50 DC/h, für W491–500 50.211 und 8,07. Die V3-Wiederholungen lagen gewichtet bei 127.161 Credits und rechnerisch 30,02 DC/h. Boss Rush kann die kurze Sitzung gewinnen. Seine Grenze bleibt unter den 100.000–150.000 Credits von Endless, die DC-Grenze entspricht der frühen Endless-Grenze und liegt unter den bis zu 24 DC tiefer Läufe. Die Budgets werden unabhängig voneinander belastet. Kombiniert sind damit bis zu 210.000 Credits und 36 DC in 24 h vor Kampagnenerträgen möglich. Eine Auswirkung auf die langfristige Core-Wirtschaft ist noch nicht ausgeschlossen. Vor endgültiger Freigabe mit identischem Profil prüfen, insbesondere Abbruchfarmen, Bonusstapelung, Grad II mit K15 und die Summe aus beiden Modi. Kein Eingriff in V3 oder Endless.

**Buchung.** Eigenes Versionsfeld, Prüfpunkte pro Profil und Lauf. Abschlusszähler und Erstnachweis je Route und Grad unabhängig von der Rekordversion. Siegelentscheidung, Verbrauch, Abschnitt, Budget, Wallet, Freischaltung und Quittung gemeinsam speichern. Gold und Meilensteine verwenden dieselben Belege. Ein Replay darf weder die Grenze umgehen noch einen zweiten Anspruch erzeugen.

## 6 · Nachweise und Freigabe

- [Ursprüngliche Proben](MOD_02_PVE.json) mit `python -B tools/probe_mod02.py --out probe.json` in temporären Spieldaten. Die 128 zuvor erfolgreichen Bestandstests betreffen bestehende Systeme.
- [Zusatzproben](MOD_02_GRADPROBEN.json) sind Momentaufnahmen mit temporär ersetzten Messparametern aus Abschnitt 1. Das unveränderte Messwerkzeug spielt standardmäßig nur den ursprünglichen Stand. Für die Schlussgruppe die Positionen 5, 6 und 7 nacheinander mit frischem R12 starten. Je Boss Seed 1901 + Position, 30 Hz, Entscheidungen alle drei Frames. Die BU-Kontrolle hält den Schild ab Dreadmaws Form 2 für den Entzug zurück. Bei fehlendem Feld `cannon` gilt K12. Siegel aus Generatorzeit, Energie, Strahlverlust, erstem Sturmangriff und erstem Gegenkontakt innerhalb von zwei Sekunden ableiten. Die Vollserien starten bei Position 1.
- Freigabe betrifft die vier Grade, die Abrechnung und den Test des gemeinsamen Budgets. Keine produktive Integration vor Entscheidung. Die Grade zwischen den Messpunkten, die vollständige Siegelwertung, Menüführung, Auszahlungen und Wiederaufnahme bleiben praktisch zu prüfen.
