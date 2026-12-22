# INT-08 – Forschungszentrum

**Stand** · Überarbeiteter Konzeptvorschlag zur Freigabe. Die neuen Technologien, Geräte und Fertigungsrezepte sind Planwerte. Es wurden keine Spielmechaniken oder Grafiken implementiert.

## 1. Grundlage

| Bestand | Konsequenz für das Konzept |
| --- | --- |
| [Raumregeln](../fortress_room_system.py) und [Kaufpfad](../module_system.py) | Das Labor ist ab R9 erreichbar. Die drei kaufbaren Labor-Ränge kosten 650/3, 2.400/9 und 6.800/22 Credits/Cores. Rang II verlangt Kampagne 2, Rang III R12 und Kampagne 4. |
| [PvE](../pve_system.py), [Spieloberfläche](../main.py) | Labor I/II/III liefert 1/2/3 Scan-Impulse je regulärem Gefecht. Der Scan hält feindliche Projektile 0,8 s an. Kommandant K4 kann eine bestehende Markierung bei einem Scan einmal verlängern. |
| [Fertigung](../fortress_room_system.py) | Die bestehende Bucht stellt Reparaturzellen her. Für die neuen Rezepte ist eine Erweiterung von INT-09 vorgesehen. Die bisherigen Zellen, ihre Kosten und Vorratsgrenzen bleiben erhalten. |
| [Werft und Kampfwerte](../module_system.py), [Nexus-Auflösung](../skilltree_v2/arsenal.py) | Kanonenstufe, Antrieb, Rumpf, Spielerlevel und wirksame Boni liefern die Grundwerte. Arsenal verändert unter anderem Krits, Reichweite, Zusatzläufe, Durchschlag und Sprengspitze. Forschung schafft Geräte mit eigenen Einsatzregeln. |
| [Hangar](INT_10_HANGAR_KONZEPT.md), [Laufzeit](../interior_hangar.py) | Sechs reguläre Plätze, sechs Rollen. Bomber, Belagerung, Schutz, Stör und Technik behalten ihre Regeln. Die neuen Geräte nutzen vorhandene offensive Drohnen. |
| [Kommando](INT_11_KOMMANDOZENTRALE_KONZEPT.md), [Laufzeit](../interior_command.py) | Befehle behalten Plätze, Punkte, Sperren und Zielregeln. Ein späteres Gerät kann eine einzelne Reaktorreserve für einen Befehl einsetzen. |
| [Reaktor und Verteidigung](../MASTER_ROADMAP.md) | Eigene funktionale Systeme INT-12 und INT-13 sind noch offen. F08 und F11 setzen eine abgenommene Schnittstelle für eine Reserve voraus und bleiben bis dahin gesperrt. |
| [Interior](../fortress_interior.py) und [Schiffsmap](../fortress_map.py) | Vier Laborbilder sind registriert. Die Map öffnet ab R9 das Labor. Alte Raumränge bleiben erhalten. |

Forschung liefert dauerhafte Baupläne. Erst ein in der Fertigungsbucht gebautes und ausgerüstetes Gerät verändert den Kampf. Die Standardkanone und alle bestehenden Werft-, Nexus-, Champion- und Raumfunktionen bleiben ohne Forschung nutzbar. Es gibt keine zusätzlichen permanenten Prozentboni auf die Grundwerte.

## 2. Vier Forschungsstufen

Die Stufen ergeben sich aus Rumpf und gekauftem Labor-Rang. Die bestehende Kaufreihe des Labors bleibt unverändert.

| Stufe | Voraussetzung | Projekte | Schwerpunkt | Visuelle Richtung |
| --- | --- | --- | --- | --- |
| I | R9, Labor I | F01–F02 | Zwei alternative Hauptwaffen | Bestehende Laboransicht mit Waffenprüfstand |
| II | R10, Labor I | F03–F05 | Munition, Drohnenrelais und Feldgerät | Patronenkammer und getrennte Gerätekonsolen |
| III | R11, Labor II | F06–F08 | Abprallmunition, Drohnenminen und Reaktorreserve | Prüfkammer mit Leitungsanschlüssen |
| IV | R12, Labor III | F09–F11 | Kombinierte Geräte für wechselnde Gefechte | Verbundkonsole mit drei getrennten Geräteplätzen |

Labor I/II/III behalten ihre 1/2/3 Scan-Impulse. Die vier vorhandenen Laborbilder bleiben erhalten. Kleine Anzeigen können den Forschungsstand ergänzen. Ein Altprofil mit Labor auf kleinerem Rumpf behält Zugang und Scan-Funktion. Neue Projekte verlangen den angegebenen Rumpf.

Die ersten beiden Baupläne können ab R9 erforscht werden. Für diese beiden Geräte besitzt Labor I im Konzept einen Prüfstand zur Fertigung. Er verwendet dieselben Rezepte, Kosten und Geräteplätze wie die ab R10 zugängliche Fertigungsbucht. Ab Fertigung I stehen dort alle erforschten Rezepte bereit. Ein Forschungsabschluss allein liefert kein Gerät.

## 3. Forschungsordnung

Ein Profil besitzt einen aktiven Forschungsplatz. Ein Projekt wird beim Start bezahlt und schaltet nach Abschluss dauerhaft den Bauplan frei. Die Forschung läuft während Spiel, Menüs und Abwesenheit mit einer Sekunde Fortschritt pro realer Sekunde. Es gibt keine Tagesfreigabe, keinen bezahlten Sofortabschluss und keine Pflichtforschung für Kampagne oder andere Räume.

- Voraussetzungen und Kosten werden vor dem Start angezeigt und zentral geprüft. Eine pausierte Forschung belegt weiter den Platz. Pausierte Zeit wird nicht angerechnet.
- Bei Abbruch erhält der Spieler je Währung `floor(Kosten × (1 − Fortschritt))` zurück. Ein abgebrochenes Projekt schaltet nichts frei.
- Jede nach Projektstart regulär gewonnene, für dieses Projekt erstmals abgeschlossene Mission gibt 20 % der geplanten Projektdauer als Forschungsfortschritt. Höchstens fünf verschiedene Paare aus Sektor und Missionsnummer zählen. Eine Wiederholung zählt beim ersten Sieg für dieses Projekt. NG+ erzeugt für dasselbe Paar keinen zweiten Eintrag. Niederlagen, Idle, Testarena und pausierte Projekte zählen nicht.
- Zeit- und Missionsfortschritt werden zusammen auf 100 % begrenzt. Bei 70 min Grunddauer ergeben sich 14 min je gültigem Sieg. Spieler können währenddessen normal weiterspielen oder die Forschung über Missionssiege abschließen.
- Abschluss, Zeitanker, bezahlte Kosten, Missionsnachweise und Wallet werden zusammen gespeichert. Wiederholtes Laden und mehrfach zugestellte Missionsereignisse dürfen keinen zweiten Abschluss erzeugen.
- Ein gespeicherter UTC-Zeitanker erlaubt Offline-Fortschritt höchstens bis zur Restdauer. Negative Zeitdifferenzen geben keinen Fortschritt. Bereits angerechnete Zeit wird nicht erneut angerechnet. Ohne vertrauenswürdige Serverzeit bleibt eine manipulierte lokale Uhr eine Grenze des Offline-Modells.
- Fehlende Forschungsdaten in Altprofilen bedeuten keine erforschten Projekte. Eine spätere Migration ergänzt nur leere Forschungsdaten. Bestehende Raumränge, Geräte, Ressourcen und Fortschritte bleiben erhalten.

## 4. Technologiekatalog

Alle Forschungspreise sind einmalige Listenpreise. Die bisherigen Projekt-IDs, Stufen, Zeiten und Abhängigkeiten bleiben erhalten. F08 und F11 sind bis zur Bereitstellung der erforderlichen Systeme sichtbar und gesperrt. Die getrennten Fertigungskosten stehen in Abschnitt 6.

| ID | Technologie und Bauplan | Stufe | Vorprojekte und weitere Bedingungen | Credits | Cores | Zeit |
| --- | --- | --- | --- | ---: | ---: | ---: |
| F01 | Drucktechnik · Druckkanone | I | – | 2.500 | 2 | 12 min |
| F02 | Strahltechnik · Thermallanze | I | – | 3.000 | 2 | 15 min |
| F03 | Haftzünder · Haftkassette | II | F01 | 6.500 | 4 | 20 min |
| F04 | Drohnenkopplung · Strahlrelais | II | F02, Hangar II | 8.000 | 4 | 25 min |
| F05 | Feldtechnik · Frontfeldgerät | II | Fertigung I | 7.500 | 5 | 25 min |
| F06 | Abprallführung · Abprallkassette | III | F01 | 18.000 | 8 | 35 min |
| F07 | Minenzünder · Bomberminenrack | III | F02, Hangar I | 22.000 | 9 | 40 min |
| F08 | Reserveleitung · Feldgerät mit Reserveanschluss | III | F05, funktionsfähiger Reaktor und Verteidigungsleitstand | 28.000 | 12 | 50 min |
| F09 | Verbundzünder · Verbundmagazin | IV | F03 und F06 | 45.000 | 18 | 70 min |
| F10 | Verbundsteuerung · Staffelgerät | IV | F04 und F07 | 55.000 | 22 | 80 min |
| F11 | Reaktorverbund · Verbundkern | IV | F08, Kommandozentrale verfügbar | 65.000 | 26 | 90 min |
| **Summe** | **11 Projekte** | | | **260.500** | **112** | **462 min** |

### Gemeinsame Begriffe

`D` ist der normale Haupttrefferschaden der ausgerüsteten Grundkanone vor Krit und Zielschutz. `T` ist ihr wirksames Feuerintervall einschließlich Antrieb, Schnellfeuer und sonstiger bestehender Frequenzboni. `H` ist der normale rohe Direktschaden einer Jägerdrohne vor Krit, situativen Boni und Zielschutz. Hauptwaffen- und Drohnenwerte werden getrennt aus dem vorhandenen Stat-Resolver bezogen.

Gerätefaktoren werden einmal auf die passende Quelle angewendet. Ein zusätzlicher Schaden erhält keine zweite Kritprobe und löst keine weitere Gerätewirkung aus. Ausdrücklich vorgesehene Kritübernahme wird unten benannt. Jede Schadenskomponente durchläuft den normalen Schutzpfad ihres tatsächlichen Ziels.

### F01 · Druckkanone

**Waffe.** Ersetzt die Standardkanone im Hauptwaffenplatz. Ein Haupttreffer verursacht `1,55 × D`, das Intervall beträgt `1,65 × T`. Die Projektilgeschwindigkeit beträgt 80 % des bisherigen Werts. Die maximale Entfernung bleibt gleich, die Lebensdauer steigt entsprechend. Die Kanone eignet sich für kurze Öffnungen und einzelne schwere Treffer. Bei beweglichen Zielen steigen Flugzeit und Übertrefferrisiko.

Zusatzläufe bleiben eigene Projektile mit ihren bisherigen relativen Faktoren. Ohne Spezialkassette gelten Durchschlag und Sprengspitze nach den bestehenden Regeln. Der neue Waffentyp verwendet dieselbe numerische Kanonenstufe. Es entstehen keine neuen Werftstufen.

### F02 · Thermallanze

**Waffe.** Ersetzt die Standardkanone durch einen kontinuierlichen Einzelstrahl. Bei gültigem Ziel und aktivem Feuer beträgt der Schaden vor Krit und Zielschutz `0,90 × D/T` pro Sekunde. Der Strahl prüft die tatsächliche Verbindung und Reichweite. Ohne gültigen Kontakt endet die Wirkung sofort. Ein Zielwechsel und eine Feuerpause erzeugen keinen nachgeholten Schaden.

Der Schaden wird über verstrichene Simulationszeit integriert. Feste 0,25-s-Schadenstakte und ein Restwert verhindern Rundungsgewinne durch höhere Bildraten. Beim ersten Kontakt entsteht kein voller Takt ohne vergangene Zeit. Krits und Zielschutz werden je regulärem Schadenstakt einmal aufgelöst. A1/A2/A3/A6/A9/A10 wirken nur über ihre jeweils passenden bestehenden Hauptwaffenwerte. A4/A5/A7/A8 verlangen Projektile oder Salven und sind für diesen Strahl inaktiv. Die Ausrüstungsansicht zeigt diese Einschränkung vor der Auswahl. Die Skillpunkte bleiben erhalten.

### F03 · Haftkassette

**Munition für die Druckkanone.** Der Spieler kann den nächsten Hauptschuss mit einem Haftzünder versehen. Der Einschlag verursacht `0,65 × Dp`, nach 1,0 s folgt `1,25 × Dp`. `Dp = 1,55 × D` ist der normale rohe Druckkanonentreffer. Der verzögerte Anteil bleibt an dasselbe Körper- oder Modulziel gebunden und verwendet den Kritfaktor des ersten Treffers. Ein neuer Kritwurf entfällt.

Drei Ladungen je Gefecht, mindestens 10 s zwischen abgefeuerten Haftschüssen. Die scharfe Patrone gilt höchstens 3 s für den nächsten fälligen Hauptschuss. Ohne Abschuss wird keine Ladung verbraucht. Ein Fehlschuss verbraucht sie. Beim Tod, Formwechsel oder Verlust der Zielidentität verfällt die offene Wirkung. Bei Immunität zum Fälligkeitszeitpunkt entsteht kein Schaden. Keine Übertragung auf die nächste Form.

### F04 · Strahlrelais

**Drohnen-Zusatzgerät.** Benötigt eine ausgerüstete Thermallanze und eine aktive offensive Drohne. Der Spieler wählt neben dem Hauptziel ein zweites gültiges Ziel eines anderen Gegners. Nach 1,5 s ununterbrochenem Strahlkontakt zum Hauptziel kann eine vorhandene Drohne den Strahl zum zweiten Ziel leiten. Der Spieler aktiviert das Relais bewusst. Beide Teilstrecken müssen innerhalb der jeweiligen Reichweite liegen und den tatsächlichen Kontakt ermöglichen.

Während höchstens 4 s erhält das Hauptziel 60 % und das zweite Ziel 40 % des normalen Thermallanzen-Schadensstroms. Die Summe vor Zielschutz bleibt `0,90 × D/T`. Ein gemeinsamer Kritwurf gilt je Takt. Der Nebenstrahl erhält keine zusätzlichen Kommando- oder Situationsboni. Bossvisier gilt nur für das Hauptziel. Fällt das zweite Ziel oder die Leitdrohne aus, fließt der Strahl wieder vollständig zum Hauptziel. Ein Verlust des Hauptziels beendet den Auftrag.

Drei Aktivierungen je Gefecht, höchstens eine aktive Verbindung, 10 s Sperre ab Aktivierung. Ohne gültige Verbindung wird keine Ladung verbraucht. Die Leitdrohne behält ihren normalen Angriffstimer und ihre Rolle. Das Relais erzeugt keinen weiteren Drohnenschuss und überträgt keine Waffenboni auf Drohnenschaden. Es erlaubt, zwei getrennte Gegner gleichzeitig zu treffen. Gegen ein einzelnes Ziel bleibt die normale Thermallanze die Wahl.

### F05 · Frontfeldgerät

**Verteidigungsgerät.** Der Spieler aktiviert ein 2 s langes Frontfeld. Es vermindert beim tatsächlichen Treffer direkten feindlichen Projektilschaden aus einem Winkel von ±45° zur nach rechts gerichteten Schiffsfront. Pro Aktivierung stehen höchstens 8 % der Maximalhülle als Feldkapazität bereit. Zwei Einsätze je Gefecht, 18 s Sperre zwischen Aktivierungen. Die Richtung folgt der tatsächlichen Auftreffrichtung.

Bestehende Abwehr und Schadensreduktion werden zuerst berechnet. Das Feld nimmt danach höchstens den verbleibenden Schaden bis zur Restkapazität auf. Strahlen, Kontakt und Flächen bleiben ungeschützt. Ein Projektil trifft nur einmal. Das Feld erzeugt keine Schildimpuls-, Ausweich-, Heilungs- oder Reflexionsereignisse. Es ersetzt keine vorhandene Abwehrfunktion und belegt den Geräteplatz.

### F06 · Abprallkassette

**Munition für die Druckkanone.** Der nächste markierte Hauptschuss verursacht auf dem Primärziel `1,00 × Dp`. Beim tatsächlichen Treffer kann genau ein Abpraller auf ein anderes gültiges Ziel innerhalb von 130 Welteinheiten entstehen. Er fliegt sichtbar zum gewählten Ziel und verursacht bei tatsächlicher Kollision `0,60 × Dp`. Ohne gültiges zweites Ziel entfällt er. Derselbe Boss und seine Module zählen als ein Zielbesitzer.

Drei Ladungen je Gefecht, 10 s gemeinsame Sperre für Spezialmunition und 3 s Scharfschaltung wie F03. Der Abpraller erhält den Kritfaktor des Primärtreffers, keine weitere Kritprobe und keine eigenen Folgeeffekte. Zielverlust oder Immunität lässt ihn wirkungslos auslaufen. Ein Treffer kann keine weitere Kette beginnen.

### F07 · Bomberminenrack

**Drohnen-Zusatzgerät.** Ein vorhandener Bomber kann statt seines nächsten fälligen Schusses eine Mine an einem Punkt im Kampffeld platzieren. Der Punkt muss innerhalb der normalen Drohnenreichweite liegen. Die Mine fliegt mit 450 Welteinheiten/s dorthin, schaltet sich nach 0,8 s scharf und bleibt 4 s aktiv. Beim Eintritt eines gültigen Gegners in Radius 70 detoniert sie einmal.

Das nächste Körperziel erhält `6,0 × H + 0,04 × B`, bis zu zwei weitere getrennte Körperziele innerhalb des Radius je `1,5 × H + 0,01 × Bᵢ`. `B` und `Bᵢ` sind die maximalen Hüllen der jeweiligen aktuellen Form. Bei einem direkt getroffenen Modul gelten nur die H-Anteile. Ein Boss zählt einschließlich seiner Module nur einmal. Es gelten zwei Einsätze je Gefecht, 20 s Sperre und höchstens eine aktive Mine. Die Platzierung ersetzt einen Bomber-Schuss, verbraucht den Einsatz beim Abflug und kann verfehlen. Feuerrate, Drohnenplätze und reguläre Bomberflächen bleiben unverändert. Minenschaden erhält keinen Krit und keine weiteren Auslöseereignisse.

F02 ist die Voraussetzung für die erforschte thermische Zündung. Das Rack selbst arbeitet mit jedem ausgerüsteten Hauptwaffentyp. Ohne einen verfügbaren Bomber ist seine Bedienung gesperrt.

### F08 · Feldgerät mit Reserveanschluss

**Verteidigungsgerät mit Reaktoranbindung.** Eine Fertigungsumrüstung des Frontfeldgeräts. Es behält dessen Winkel, Dauer, Kapazität und Sperre. Ein funktionsfähiger Reaktor stellt höchstens eine reservierbare Energieeinheit je Gefecht bereit. Nach Verbrauch beider normalen Feldeinsätze kann der Spieler diese Einheit für genau einen dritten Einsatz verwenden. Die 18-s-Sperre bleibt bestehen.

Das Gerät lädt sich im Kampf nicht weiter auf. Die Reserve ist an den späteren Vertrag von INT-12/13 gebunden. Ohne Reaktor und Verteidigungsleitstand bleiben Forschung und Fertigung gesperrt. Die zusätzliche Nutzung schützt höchstens weitere 8 % der Maximalhülle unter denselben Trefferbedingungen.

### F09 · Verbundmagazin

**Munition für die Druckkanone.** Verbindet Haft- und Abprallkassette in einem Magazin. Der Spieler wählt zwischen beiden Zündarten und einem neuen Verbundzünder. Dieser verursacht `0,50 × Dp` beim Treffer, `0,80 × Dp` nach 1,0 s am selben Ziel und bei gültigem zweiten Ziel einen sichtbaren Abpraller für `0,60 × Dp`. Es gelten die Ziel-, Schutz- und Formwechselregeln von F03/F06.

Das Magazin hat vier gemeinsame Ladungen je Gefecht. Es sind höchstens drei Haftschüsse, drei Abprallschüsse und zwei Verbundschüsse möglich. Alle teilen sich die vier Ladungen. Für alle Zündarten gilt eine gemeinsame Sperre von 10 s. Ein Wechsel der Zündart benötigt 2 s und hält nur die Spezialmunition zurück. Der normale Schuss bleibt möglich. Es gibt keine zusätzlichen Ladungen bei Phasenwechsel oder Waffenwechsel.

### F10 · Staffelgerät

**Drohnen-Zusatzgerät.** Verbindet Strahlrelais und Bomberminenrack auf einem Geräteplatz. Der Spieler kann beide Funktionen nutzen, solange die passende Hauptwaffe und Drohne verfügbar sind. Der neue Verbundauftrag verbraucht zwei gemeinsame Ladungen. Er ersetzt einen fälligen Bomber-Schuss durch eine Mine. Wird ihr Hauptziel unmittelbar vor der Detonation mindestens 1,5 s ununterbrochen von der Thermallanze erfasst, bleibt der Einschlagsort für 4 s als Relaisanker aktiv. Bei einer gültigen Leitdrohne und einem zuvor gewählten zweiten Ziel verteilt er den bestehenden Strahl nach der 60/40-Regel von F04. Der Minenschaden bleibt bei F07.

Drei gemeinsame Ladungen je Gefecht, höchstens zwei Minen und drei Relaisaktivierungen. Die Einzelsperren von 20 s und 10 s gelten weiter. Ein Verbundauftrag startet beide Sperren und verbraucht seine zwei Ladungen beim Minenstart. Scheitert die Bedingung, gibt es keine Erstattung und kein Ersatzrelais. Der gesamte Strahlstrom bleibt auf `0,90 × D/T` begrenzt. Es entsteht kein zusätzlicher Drohnenschuss.

### F11 · Verbundkern

**Reaktor- und Verteidigungsgerät.** Die Erweiterung des Reservefeldgeräts kann die einzelne Reaktorreserve vor dem Gefecht entweder der Verteidigung oder der Kommandozentrale zuweisen. Für die Verteidigung gelten die Regeln von F08. Für Kommando kostet der erste gültige ausgerüstete Befehl 20 Punkte weniger, mindestens 0. Der Spieler aktiviert den Einsatz selbst. Notfallprotokoll ist ausgeschlossen.

Ein gültiger Totaloffensive-Einsatz kostet beispielsweise 45 statt 65 Punkte. Die normalen Einzel- und gemeinsamen Sperren, Zielbedingungen und Ausschlüsse gelten weiter. Die Reserve wird nur beim gültigen Einsatz verbraucht. Sie kann danach nicht für das Frontfeld genutzt werden. Es gibt keine erneute Aufladung, keine zweite Ermäßigung und keine Änderung der Kommandopunkt-Regeneration. Ohne verfügbare Kommandozentrale und funktionierenden Reaktor bleibt die Technologie gesperrt.

## 5. Ausrüstung und Kampfregeln

Vorgesehen sind ein Hauptwaffenplatz, ein Munitionsplatz und ein Zusatzgeräteplatz. Die Standardkonfiguration verwendet die bisherige Kanone, Standardmunition und kein Zusatzgerät. Die Werftstufe bleibt die gemeinsame Basis. Ein Gerätewechsel setzt keine Werftwerte zurück. Die Auswahl erfolgt außerhalb des Gefechts. Im Gefecht werden nur vorbereitete Funktionen ausgelöst.

| Gerät | Platz | Voraussetzung im Einsatz | Verhältnis zum Bestand |
| --- | --- | --- | --- |
| Druckkanone / Thermallanze | Hauptwaffe | Genau eine ausgerüstet | Standardkanone bleibt frei auswählbar |
| Haft-, Abprall- oder Verbundmagazin | Munition | Druckkanone | Jeweils nur ein Magazin aktiv |
| Strahlrelais / Bomberminenrack / Staffelgerät | Zusatzgerät | Relais benötigt Thermallanze und offensive Drohne. Die Mine benötigt einen Bomber | Keine zusätzlichen Drohnenplätze |
| Frontfeld / Reservefeld / Verbundkern | Zusatzgerät | Reserve benötigt Reaktor und Verteidigungsleitstand. Die Kommandooption benötigt die Kommandozentrale | Ein gemeinsamer Platz mit Drohnengeräten |

Die Geräte werden erst nach dem vorhandenen Ziel- und Kollisionsentscheid wirksam. Körper und Module besitzen eigene Zielidentitäten. Mehrere Module desselben Bosses dürfen bei einer einzigen Flächen- oder Abprallwirkung nicht als mehrere Gegner zählen. Transformationen verwerfen offene verzögerte Wirkungen. Immunität und Schutz werden bei jedem tatsächlichen Schadenstermin geprüft.

Bei Haft-, Abprall- und Verbundschüssen bleiben direkte Zusatzläufe möglich. Die Spezialmunition gilt nur für den Hauptlauf. A5 und A7 sind für die gesamte Spezialsalve ausgesetzt, damit keine zweite Kette oder Explosion hinzukommt. Normale Druckkanonenschüsse behalten ihre bisherige Skillwirkung. A8 zählt die tatsächlich abgefeuerte Salve einmal. A10 verändert nur das vorhandene Feuerintervall. Minen verwenden `H` und erhalten keine Arsenal-Boni. Das Strahlrelais verteilt ausschließlich Hauptwaffenschaden und erzeugt keine weiteren Schüsse.

Schadenstakte des Strahls erzeugen keine mehrfachen Trefferereignisse für Skills. Ein berechtigtes Hauptwaffen-Trefferereignis entsteht höchstens einmal je wirksamem Intervall `T` bei gültigem Kontakt. Der Nebenstrahl erzeugt kein zweites Ereignis. Beim Abreißen der Verbindung wird kein Schaden nachgeholt.

Bei Strahlbetrieb bleiben Drohnen, Champions und ihre eigenen Timer unabhängig. Kommandoeffekte gelten nur für die nach ihrem bisherigen Vertrag berechtigten Direkttreffer. Sekundärstrahl und Minen lösen keine neuen Kommando-, Nexus-, Champion- oder Technikereignisse aus. Ein regulärer direkter Treffer behält seine bestehenden Ereignisse. Eine vorbereitete Gerätewirkung darf höchstens einmal auslösen.

Bei Feuerpause entstehen weder neue Hauptschüsse noch ein Strahl. Bereits abgefeuerte Projektile und gesetzte Minen behalten ihre normale Laufzeit. Zeitfenster laufen in Simulationszeit. Bei Tod, Gefechtsende und Neustart verschwinden offene Wirkungen. Ein Phasenwechsel erneuert keine Ladungen oder Sperren.

## 6. Fertigung

Für die neuen Rezepte in der Fertigungsbucht ist mindestens Fertigung I nötig. F01 und F02 können bereits am Prüfstand von Labor I mit demselben Rezept gefertigt werden. Alle anderen Rezepte bleiben bis Fertigung I gesperrt. Ein freigeschalteter Bauplan erlaubt die Herstellung eines dauerhaften Geräts. Die Fertigung ist unmittelbar gegen Credits und Cores möglich. Es gibt keinen zweiten Produktionstimer. Verbrauchsladungen werden für jedes reguläre Gefecht am ausgerüsteten Gerät bereitgestellt. Sie lassen sich während des Gefechts weder kaufen noch auffüllen.

| Rezept | Zusätzliche Fertigungskosten Credits/Cores | Eingesetzte Geräte | Ergebnis |
| --- | ---: | --- | --- |
| F01 | 1.200 / 2 | – | Druckkanone |
| F02 | 1.500 / 2 | – | Thermallanze |
| F03 | 900 / 1 | – | Haftkassette |
| F04 | 2.000 / 2 | – | Strahlrelais |
| F05 | 1.800 / 2 | – | Frontfeldgerät |
| F06 | 1.100 / 1 | – | Abprallkassette |
| F07 | 2.800 / 3 | – | Bomberminenrack |
| F08 | 4.500 / 4 | 1 Frontfeldgerät | Reservefeldgerät |
| F09 | 8.500 / 7 | 1 Haft- und 1 Abprallkassette | Verbundmagazin |
| F10 | 10.000 / 9 | 1 Strahlrelais und 1 Bomberminenrack | Staffelgerät |
| F11 | 15.000 / 12 | 1 Reservefeldgerät | Verbundkern |
| **Summe** | **49.300 / 45** | | **Je Rezept einmal** |

Umrüstungen verbrauchen die angegebenen Ausgangsgeräte. Sie müssen zuvor abgelegt sein. Bauplan, Zutaten, Kosten und Ergebnis werden vor Bestätigung angezeigt. Bei unzureichenden Ressourcen oder fehlenden Teilen erfolgt keine Änderung. Abbuchung, Verbrauch und Ergebnis werden gemeinsam gespeichert. Eine Umrüstung kann wiederhergestellt werden, indem der weiterhin bekannte Bauplan erneut bezahlt und gefertigt wird. Es gibt keine kostenlose Zerlegung oder Verkaufsschleife.

Das Ergebnis übernimmt die Grundfunktionen der eingesetzten Geräte. Beim Verbundmagazin und Staffelgerät gelten gemeinsame Ladungsgrenzen. Der Verbundkern übernimmt das Frontfeld und den Reserveanschluss. Vorhandene Geräte außerhalb des Umbaus bleiben im Bestand. Die neuen Geräte belegen einen eigenen vorgeschlagenen Bestand und verändern die Lagergrenze für Reparaturzellen nicht.

## 7. Spezialisierungen und Wirtschaftlichkeit

### Beispielpfade

Alle Beträge enthalten die aufgeführten Forschungs- und einmaligen Fertigungskosten. Die Vorstufen werden bei einer Umrüstung mitgerechnet. Labor-, Raum- und Rumpfkosten stehen getrennt. Zeiten sind die Summe der Forschungsgrunddauern ohne Missionsbeschleunigung.

| Pfad | Projekte | Forschung Credits/Cores | Fertigung Credits/Cores | Zusammen Credits/Cores | Zeit |
| --- | --- | ---: | ---: | ---: | ---: |
| Schwere Hauptwaffe | F01, F03, F06, F09 | 72.000 / 32 | 11.700 / 11 | 83.700 / 43 | 137 min |
| Strahl und Staffel | F02, F04, F07, F10 | 88.000 / 37 | 16.300 / 16 | 104.300 / 53 | 160 min |
| Feld und Reaktor | F05, F08, F11 | 100.500 / 43 | 21.300 / 18 | 121.800 / 61 | 165 min |

Für die Pfade kommen die jeweiligen Labor-Ränge und Fertigung I hinzu. Labor III kostet zusammen 9.850/34, Fertigung I 400/2. Der Staffelpfad verlangt zusätzlich Hangar II für 15.000/5. Die Kommandozentrale und die künftigen Reaktor-/Verteidigungsfunktionen können weitere Kosten verursachen.

| Pfad bis R12 | Gesamt mit genannten Räumen |
| --- | ---: |
| Schwere Hauptwaffe | 93.950 / 79 |
| Strahl und Staffel | 129.550 / 94 |
| Feld und Reaktor | 132.050 / 97 vor INT-12/13 |

Die erste Druckkanone kostet einschließlich Forschung und Fertigung 3.700/4, mit Labor I insgesamt 4.350/7. Die Thermallanze kostet entsprechend 4.500/4 beziehungsweise 5.150/7. Beide zusammen kosten mit Labor I 8.850/11.

Der gesamte Katalog kostet 309.800/157 vor Räumen. Mit Labor III, Fertigung I und Hangar II ergeben sich 335.050/198 vor Rumpf- und künftigen Raumkosten. Der Betrag setzt voraus, dass jeder Bauplan und jedes Ausgangsgerät einmal gefertigt wird. Die umgebauten Geräte liegen anschließend als Verbundgerät vor.

Der [Wirtschaftsbericht](BAL_06_08_WIRTSCHAFT.md) nennt für ein damaliges Modell bis zum ersten Finale 535.255 Credits bei 182,2 aktiven Minuten, einschließlich rund 20,5 % Offline-Ertrag. 335.050 Credits entsprächen rund 62,6 % dieses Bruttoertrags. Die Rechnung enthält keine übrigen Schiffskäufe und liefert keinen Nachweis, dass alle Geräte bis dahin finanzierbar sind. Rumpf 11/12 kostet allein 350.000/900.000 Credits laut [Preistabelle](../economy_pricing.py). Vollausbau bleibt ein langfristiges Wahlziel.

Für einen verfügbaren Nettoüberschuss von `v` Credits pro aktiver Minute kostet ein Pfad mit `C` Credits mindestens `C/v` Minuten. Bei beispielhaften 500/2.000 Netto-Credits pro Minute ergeben sich für die schwere Hauptwaffe 167,4/41,9 min, für Strahl und Staffel 208,6/52,2 min und für Feld und Reaktor 243,6/60,9 min. Cores, Freischaltungen, Zeit und konkurrierende Käufe kommen gesondert hinzu. Dies sind Sensitivitätswerte mit angenommenem Nettoüberschuss. Sie stammen aus keiner neuen Kampagnensimulation.

## 8. Wirkungsrechnung und Grenzen

Die folgenden Rechnungen sind analytische Modelle. Sie berücksichtigen keine tatsächlichen Trefferquoten, Gegnerbewegungen, Immunitätszeiten oder Übertreffer. Sie dienen zur Auswahl der später zu testenden Werte.

### Hauptwaffen

| Wahl | Ideale direkte Wirkung | Entscheidung |
| --- | ---: | --- |
| Standard | `D/T` | Referenz, volle Projektil- und Salvenkompatibilität |
| Druckkanone | `1,55 / 1,65 = 0,939 × D/T` | 55 % mehr Schaden je Haupttreffer, längere Schuss- und Flugzeit |
| Thermallanze | `0,90 × D/T` | Sofortiger Kontakt bei gültiger Verbindung, keine Projektile und keine A4/A5/A7/A8 |

Die Druckkanone erzielt bei einem einzelnen verfügbaren Schuss 55 % mehr Rohschaden. Bei langem durchgehendem Kontakt liegt ihre direkte Leistung rund 6,1 % unter der Standardwaffe. Die Thermallanze erreicht ohne Zusatzläufe die Standardleistung, wenn die Standardwaffe höchstens 90 % ihrer Schüsse trifft und der Strahl ständig anliegt. Bei Zusatzläufen verschiebt sich diese Grenze zugunsten der Standardwaffe.

Bei `T = 1 s` und 30 s dauerhafter Zielbarkeit ergeben sich ideal 30 D für die Standardwaffe, rund 28,18 D für die Druckkanone und 27 D für die Thermallanze. Die tatsächliche Zahl diskreter Schüsse hängt von Starttimer und Gefechtsende ab. Die Ausrüstung ist besonders bei kurzen Zielfenstern oder beweglichen Gegnern zu vergleichen.

Ein Haftschuss liefert bei vollständiger Wirkung `1,90 × Dp` statt `1,00 × Dp`. Drei erfolgreiche Haftschüsse fügen gegenüber drei normalen Druckschüssen höchstens `2,70 × Dp = 4,185 × D` hinzu. Bei drei Schüssen im 30-s-Beispiel ergibt das ideal rund 32,37 D. Entfallene A5/A7-Ereignisse und verspätete Treffer können den Vorteil verringern.

Ein Abpraller liefert zusätzlich höchstens `0,60 × Dp` gegen ein getrenntes Ziel. Er erhöht den Schaden gegen ein einzelnes Ziel nicht. Der Verbundzünder liefert bei gültigem Hauptziel `1,30 × Dp` und mit erfolgreichem Abpraller `1,90 × Dp`. Das Magazin erlaubt mehr Flexibilität. Es hebt die gemeinsamen Ladungs- und Sperrgrenzen nicht auf.

### Strahlrelais und Bomberminen

Das Strahlrelais verteilt während höchstens 4 s einen unveränderten Schadensstrom auf zwei Ziele. Bei `T = 1 s` und zwölf Sekunden aktiver Aufteilung gelangen höchstens `12 × 0,36 D = 4,32 D` zum zweiten Ziel. Über 30 s bleiben vor Zielschutz insgesamt 27 D. Davon entfallen bei voller Nutzung 22,68 D auf das Hauptziel. Die Wahl ist bei zwei wichtigen Zielen wertvoll. Gegen einen einzelnen Gegner entsteht kein Vorteil.

Eine Mine verursacht auf dem Hauptziel `6 H + 0,04 B`. Bis zu zwei weitere getrennte Körperziele erhalten je `1,5 H + 0,01 Bᵢ`. `B` ist die maximale Hülle der aktuellen Form des getroffenen Ziels. Der jeweilige Hüllenanteil wird vor dessen normaler Schadensreduktion berechnet. Gegen reine Module entfällt der Hüllenanteil. Die Mine zählt jede Zielidentität nur einmal und verteilt keinen Überschussschaden über einen Formwechsel.

Beispiel mit `H = 100` und `B = 10.000` für drei Körperziele. Der Haupttreffer liefert 1.000 Rohschaden, die beiden Nebentreffer je 250, insgesamt 1.500. Ein regulärer Bomber-Schuss liefert bei denselben drei Zielen vor Krit und Schutz `0,60 H + 2 × 0,55 H = 170`. Die Mine ersetzt genau einen fälligen Schuss, benötigt eine Platzierung und kann verfehlen. Zwei Minen können an einem Körper höchstens 8 % seiner maximalen Formhülle vor Schutz als Hüllenanteil verursachen. Die tatsächliche Wirkung hängt stark von der Platzierung und den Schutzschichten ab.

Der Hüllenanteil ist ein bewusst begrenzter neuer Waffeneffekt. Bei 60 % gegnerischer Gesamtreduktion ergeben zwei erfolgreiche Haupttreffer höchstens `2 × 4 % × 0,40 = 3,2 %` der maximalen Formhülle als diesen Anteil. Er hängt von festen Begegnungswerten ab und skaliert nicht mit der Spielerstärke. Er erhält keinen Krit, keinen zusätzlichen Kommando- oder Nexus-Bonus und keinen Folgeeffekt. Gerade bei Bossen muss seine Wirkung in späteren PvE-Tests geprüft werden.

Das Staffelgerät nutzt drei gemeinsame Ladungen. Ein Verbundauftrag kostet zwei und erfordert einen Bomber, eine Thermallanze sowie ein zweites gültiges Ziel für die Strahlaufteilung. Seine Mine behält die Grenzen von F07. Die Aufteilung erzeugt keinen weiteren Schadensstrom. Ohne erfolgreiche Platzierung oder gültige Verbindung entfällt sie.

### Feld und Reaktor

Das Frontfeld kann je Einsatz höchstens `0,08 × Maximalhülle` nach bestehender Schadensreduktion aufnehmen. Zwei Einsätze ergeben theoretisch 16 %, ein Reserveeinsatz höchstens 24 % pro Gefecht. Bei 100.000 Maximalhülle sind das 8.000 pro vollem Feld. Ohne gerichtete Projektiltreffer kann der Nutzen null sein.

Beispiel mit 10.000 Rohschaden, 75 % bestehender Reduktion und freiem Feldbudget 8.000. Es verbleiben `10.000 × 0,25 = 2.500` Schaden. Das Feld kann diese 2.500 aufnehmen. Die übrigen 5.500 Kapazität gelten nur bis zum Ende der Aktivierung. Das Feld löst kein weiteres Abwehrereignis aus. Eine zweite Heilungs- oder Immunitätsschleife entsteht nicht.

Die Kommandooption spart einmal 20 Punkte. Bei 3 Punkten/s entspricht das rund 6,67 s Regeneration. Dieselbe Reserve kann dann keine dritte Feldaktivierung liefern. Bei einem 65-Punkte-Befehl steigt die früheste Einsatzmöglichkeit mit 50 Startpunkten von 5 s auf sofort, sofern alle übrigen Bedingungen erfüllt sind. Für kurze Gefechte kann das wertvoll sein. Der Befehl behält seine vollständige Sperre und seine bestehenden Ausschlüsse.

### Dominanz und Wechselwirkungen

| Kombination | Begrenzung |
| --- | --- |
| Druckkanone und Nexus | Gleiche Grundwerte. Zusätzliche Läufe bleiben bei ihren Faktoren. Spezialmunition schließt A5/A7 für diese Salve aus. |
| Thermallanze und Nexus | Kein Mehrfachlauf, kein Durchschlag, keine Sprengspitze und kein Salventakt. A2 und temporäre Frequenz wirken nur einmal über `T`. |
| Relais und Kommando | Der Nebenstrahl erhält keinen zweiten T-Bonus. Die normalen direkten Drohnentreffer behalten bestehende Regeln. |
| Mine und Bomber | Ein ersetzter Schuss, maximal eine aktive Mine. Keine zusätzliche Bomberfläche oder neue Salve bei Detonation. |
| Frontfeld und Schutzdrohne | Bestehende Reduktion und Barriere werden zuerst berücksichtigt. Das Frontfeld wirkt nur auf verbleibenden passenden Projektilschaden. |
| Verbundkern und Kommando | Eine Reserve, ein Einsatz. Kein Aufladen der Kommandopunkte und keine Verkürzung von Sperren. |
| Fertigung und Logistik | Die vorgeschlagenen Rezepte verwenden Listenpreise. Ein bestehender Rabatt auf Werftmodule gilt ohne eigene Freigabe nicht für Forschung oder Fertigung. |

Keine Kombination ist in allen Situationen überlegen. Die größte offene Frage ist die Wertigkeit des früh verfügbaren R12-Kommandos gegen den Verlust der dritten Feldaktivierung. Auch die tatsächliche Trefferquote der langsameren Druckkanone und die Verfügbarkeit stabiler Strahlkontakte benötigen später PvE-Messungen.

## 9. Bedienung und Darstellung

Die Laboransicht zeigt den bestehenden Scan-Rang getrennt von den vier Forschungsstufen. Der Katalog nennt Vorprojekte, Forschungskosten, Restzeit und Missionsfortschritt. Abgeschlossene Projekte verlinken auf das jeweilige Rezept. Die Fertigung zeigt Zutaten, Kosten und Ergebnis. Die Ausrüstung zeigt den belegten Platz, kompatible Waffen und die Wirkung bei gleicher Werftstufe.

Vor dem Gefecht werden Hauptwaffe, Munition und Zusatzgerät gewählt. Nicht nutzbare Geräte zeigen den konkreten Grund. Ein Vorschauvergleich stellt unter anderem Schaden pro Treffer, Intervall, Reichweite und inaktive Nexus-Effekte gegenüber. Im Gefecht erscheinen nur die nötigen Schalter, Ladungen, Sperren und eine Kennzeichnung offener Wirkungen. Die normale Scan-Bedienung bleibt erhalten.

Für die spätere Darstellung sind unterscheidbare Mündungen, Strahlkontakt, Zündkassetten, Minen, Feldwinkel und Reservestatus vorgesehen. Vorhandene Schiffs- und Effektgrafiken können als Grundlage dienen. Neue Grafiken und Änderungen am Renderer sind in diesem Auftrag nicht vorgesehen.

## 10. Prüfplan für eine spätere Umsetzung

1. R1–R12, Labor-Ränge 0–III und Altprofile prüfen. Scan-Zahl, bisherige Reparaturzellen und bestehende Ausrüstung müssen erhalten bleiben.
2. Alle Forschungsvoraussetzungen, Zeit- und Missionsfortschritt, Abbruch, Pause, Offline-Zeit, Uhrkorrektur und wiederholtes Laden prüfen. Gleiche Mission und NG+ dürfen nicht doppelt zählen. Drei unabhängige Slots abdecken.
3. Alle Rezepte, fehlende Zutaten, belegte Geräte, Umrüstungen und fehlgeschlagene Speicherungen prüfen. Keine doppelte Abbuchung oder kostenlos erzeugten Geräte. Fertigungs- und Forschungskosten getrennt nachweisen.
4. Standard, Druckkanone und Thermallanze bei identischem Build in 30/60/144 FPS vergleichen. Reichweite, tatsächliche Treffer, A4–A10, Feuerpause und Zielwechsel prüfen.
5. Haft-, Abprall- und Verbundmunition gegen einzelne Ziele, Gruppen, Bossmodule und Formwechsel prüfen. Keine doppelten Krits, A5/A7-Auslösungen oder übertragenen Schadensreste.
6. Relais und Mine gegen identische Seeds ohne Gerät testen. Auslösungen, Trefferquote, tatsächlichen Schaden und verlorene reguläre Schüsse getrennt erfassen. F10 mit fehlender Thermallanze oder fehlendem Bomber prüfen.
7. Frontfeld gegen passende und unpassende Projektile, Strahlen und Flächen testen. F08/F11 erst nach INT-12/13 mit echten Mindestzeiten und gemeinsamem Reserveverbrauch prüfen. Phasenwechsel dürfen keine Ladungen erneuern.
8. Gleiche PvE-Seeds für Standard, schwere Hauptwaffe, Strahl/Staffel und Feld/Reaktor vergleichen. Zeit, Resthülle, Schaden je Quelle, verhinderten Schaden und tatsächliche Geräteeinsätze messen. Bei dominanten Kombinationen die Ursache vor einer Freigabe prüfen.

## 11. Offene Entscheidungen

- Die vorgeschlagenen Preise, Wirkungsfaktoren und Zeiten benötigen eine gemeinsame Wirtschaftssimulation mit realen Raumkäufen.
- INT-09 muss den dauerhaften Gerätebestand, Rezeptumrüstungen und die atomare Speicherung bereitstellen. Bestehende Reparaturzellen bleiben davon getrennt.
- INT-12/13 müssen eine einzelne belastbare Reaktorreserve und die Verteidigungsschnittstelle definieren. F08/F11 bleiben bis dahin gesperrt.
- Der Strahl benötigt einen geprüften Kollisions- und Zeitpfad. Seine Nexus-Kompatibilität und die tatsächliche Spielbarkeit bei beweglichen Zielen sind offen.
- Sichtbarkeit und Bedienung der Geräte sind später im Kampfrenderer zu prüfen. Dieses Konzept enthält keine neue Grafikproduktion oder ausgeführten PvE-Versuche.
