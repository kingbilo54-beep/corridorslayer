# CHM-08 – Entscheidungsvorlage für sechs Champions

## Freigabestand

Ingenieur, Lyra und Nova behalten ihre produktiven Werte. Kuroi, Lunara und Solaris sind in der Sammlung und im Asset-Renderer als Vorschau verfügbar. Ihre vorgeschlagenen Werte sind ausschließlich Testwerte in [der isolierten Probe](../tools/champion_balance_sandbox.py). Es gibt keine automatische Freischaltung, Beschwörung oder produktive Umschaltung. Die folgenden Zahlen bedürfen der Freigabe.

## Bestehendes System

Drei Championplätze. Die ausgerüsteten Schadensboni addieren sich als Bonus auf den Schiffsschaden, die Feuerratenfaktoren werden multipliziert. Die HP-Werte der ausgerüsteten Champions erhöhen die Hülle. Der einmalige Besitz jeder beschwörbaren Einheit oder jedes Champions gibt je nach Seltenheit 0,5 / 1 / 2 / 4 % Drohnenschaden. Der aktuelle Pool enthält zusätzlich zwölf historische Drohneneinheiten. Eine Änderung dieses Pools benötigt eine Entscheidung über deren zukünftige Verfügbarkeit und Altbesitz.

| Champion | Seltenheit | Schaden / Rate / HP auf L1 | Fähigkeit |
| --- | --- | --- | --- |
| Ingenieur | R | 1,15 / 1,05 / 95 | 12 % Maximalhülle, 25 s |
| Lyra | E | 1,55 / 1,15 / 105 | +25 Prozentpunkte Krit für 6 s, 18 s |
| Nova | E | 1,70 / 1,20 / 120 | 4 × Unterstützungs-Kanonenschaden, 12 s |

Die Stufen 1–20 verwenden Schaden = Basis + 0,012 × (Stufe − 1), Rate = Basis × (1 + 0,003 × (Stufe − 1)), HP = Basis + 6 × (Stufe − 1). Für Stufe L unter 20 kostet der Aufstieg 100 + 35 × (L − 1) XP. Bis Stufe 20 sind 7.885 XP nötig, bei 25 XP pro Duplikat also 316 weitere Ziehungen desselben Champions. Das ist eine erhebliche Langzeitbindung. Vorschlag für die Entscheidung ist zunächst, die Kurve beizubehalten und die Erreichbarkeit mit realen Belohnungsdaten gesondert zu prüfen.

Einzelziehung kostet 4 Cores, zehn Ziehungen 34 Cores. Basisraten C/R/E/L sind 60/27/10/3 %. Im aktuellen Pool mit 5/5/4/1 Einträgen liegt die Einzelchance außerhalb der Garantien für Ingenieur bei 5,4 %, für Lyra und Nova bei je 2,5 %. Die Garantien greifen nach 20 Ziehungen ohne E/L bzw. 60 ohne L. Sie verändern die bedingten Chancen. Ein Duplikat zahlt zusätzlich seltenheitsabhängige Beträge an Credits aus, Champions erhalten 25 XP. Die aktuellen Auszahlungen und Sammelboni bleiben bestehen.

## Vorschlag für die drei neuen Identitäten

| Champion | Testwerte L1 Schaden / Rate / HP | Grund |
| --- | --- | --- |
| Kuroi | 1,65 / 1,30 / 85 | Beweglicher Einzelziel-Burst, geringerer Hüllenzuwachs als Nova |
| Lunara | 1,45 / 1,10 / 110 | Kontrolle und Flächenwahl, geringere dauerhafte Feuerleistung |
| Solaris | 1,85 / 1,00 / 130 | Starke einzelne Flächenereignisse, geringer Feuerratenbeitrag |

Diese Kandidatenwerte sind reine Entscheidungsvorschläge. Im Sandbox-Schadenstest wird der Unterstützungs-Kanonenschaden als Basis B vor Zielabwehr benutzt. Die Statuswerte der Tabelle werden dort nicht auf das Schiff angewendet. Eine Gesamtbuild-Balanceprüfung folgt nach Freigabe.

| Fähigkeit | Testwirkung | Intervall und Grenze | Rechnerischer Rohwert |
| --- | --- | --- | --- |
| Kuroi | Dash, drei Schnitte, Finisher, Rückkehr | 20 s, 0,65 B bei 2,90 / 3,50 / 4,10 s, 1,55 B bei 5,25 s | 3,50 B je Einsatz, maximal 0,175 B/s |
| Lunar Crescent | Drei einzelne Mondsicheln | 16 s, 0,70 B bei 2,00 / 2,35 / 2,70 s | 2,10 B, maximal 0,131 B/s |
| Eclipse | Implosion im Radius 90 | 22 s, 2,40 B je Ziel, höchstens 3 Ziele | bis 7,20 B verteilt, 0,327 B/s gesamt |
| Moonfall | Vier Energieereignisse im Radius 85 | 20 s, je 0,75 B, höchstens 3 Ziele und 2 Treffer je Ziel | bis 4,50 B verteilt, 0,225 B/s gesamt |
| Solar Judgment | Aufgeladene Explosion im Radius 100 | 24 s, 2,80 B, höchstens 3 Ziele | bis 8,40 B verteilt, 0,350 B/s gesamt |
| Divine Radiance | Drei Strahl-Ticks | 20 s, je 0,90 B bei 2,00 / 2,50 / 3,00 s | 2,70 B, 0,135 B/s |
| Heaven's Arsenal | Fünf Speere im Radius 80 | 24 s, je 0,65 B, maximal 3 Ziele und 3 Treffer je Ziel | bis 5,85 B verteilt, 0,244 B/s gesamt |

Die Werte sind obere Grenzen bei gültigen Zielen und ohne Abwehr. Die Probe nutzt die echte PvE-Schadensreduktion. Ihre Ereignisse setzen Kontakt voraus. Sie simuliert noch keine echte Flugbahn, Kollisionsprüfung, Bossmodulwahl oder fortlaufende Bewegung. Ein einzelner Zielgegner kann bei Moonfall höchstens 1,50 B und bei Heaven's Arsenal höchstens 1,95 B erhalten. Kurois vorgeschlagener Selbstbuff verstärkt die nächste Hauptsalve innerhalb von 4 s einmalig um 10 %. Die separate Testmethode verbraucht den Buff. Ein künftiger produktiver Anschluss muss die Salven-ID verwenden und Stapelung verhindern.

Für Eclipse ist als zusätzliche Entscheidung 20 % Verlangsamung für 1,5 s gegen normale Gegner vorgesehen. Die Probe protokolliert dafür einen Marker und verändert keine Bewegungswerte. Bosskontrolle bleibt unberührt. Für jeden der drei Zauber von Lunara und Solaris wäre vor dem Kampf genau eine Fähigkeit auszuwählen. Die neue Auswahloberfläche und die endgültige Bewegung und Trefferprüfung benötigen Freigabe. Keine zusätzlichen Kampfbuttons sind vorgesehen.

## Seltenheit und Wirtschaft

Vorschlag für eine separate Entscheidung über die Pools ist ein reiner Champion-Pool mit R 50 %, E 40 % und L 10 %. R wäre Ingenieur und Lunara zu je 25 %, E Lyra, Nova und Kuroi zu je 13,33 % und L Solaris zu 10 %. Das verschiebt Chancen gegenüber heute deutlich und entfernt die bisherigen Drohnen aus künftigen Ziehungen. Bereits erhaltene Einheiten und ihre Boni bleiben erhalten. Alternative ist ein eigener Champion-Pool zusätzlich zum unveränderten historischen Pool. Die bisherige Mischziehung darf erst nach einer ausdrücklichen Entscheidung abgelöst werden.

Vorerst bleiben 4/34 Cores und die bestehende XP-Kurve die Referenz. Zehn Einzelziehungen kosten 40 Cores, das Paket spart 6 Cores oder 15 %. Die vorgeschlagenen Chancen sind Basisraten, eine Garantieverteilung müsste separat angepasst und transparent angezeigt werden. Die bisherige Garantie für L bei 60 und E/L bei 20 kann mit dem neuen Pool neu geprüft werden. Keine bezahlte exklusive Fähigkeit. Bestehende Sammlungsboni müssen bei einer Poolumstellung mit ihrem historischen Wert erhalten bleiben, damit Altprofile keine Boni verlieren.

## Synergien und Grenzen

- Nexus-Drohnenboni bleiben in der Drohnenrechnung. Hauptwaffen-, Drohnen- und Champion-Schaden behalten ihre vorhandenen getrennten Pfade.
- Hangarrollen, Befehle und Reaktorenergie bleiben eigenständig. Kurois Salvenbonus wäre eine einzelne zusätzliche Hauptwaffenwirkung und müsste mit aktiven Salvenmodifikatoren geprüft werden. Keine rekursiven Auslöser.
- Mannschaftsquartiere nutzen aktuell Ingenieur für Wartung, Lyra für Navigation/Gefechtsleitung und Nova für Flottenführung. Neue Offiziersdienste sind nicht freigegeben. Ein als Offizier eingesetzter Champion bleibt für den Kampfplatz gesperrt.
- Forschung und Fertigung behalten ihre bestehende Ausrüstung und ihre eigenen Boni. Für neue Champion-Effekte ist keine kostenlose Übertragung von Waffen- oder Drohnenboni vorgesehen.
- Drei offensive Champions zusammen sind bereits über additive Schadens- und multiplikative Ratenboni wirksam. Die Testvorschläge brauchen einen gemeinsamen Vergleich von Schadensquellen, Zielverteilung und Überlebenszeit. Obergrenzen in der Tabelle sind keine gemessenen Kampfdauern.

## Entscheidung

Freizugeben sind Rollenwerte, Fähigkeiten und deren Auswahl, Seltenheits-/Garantiepolitik und die Behandlung künftiger historischer Drohnenziehungen. Die produktive Registry bleibt bis dahin unverändert. Die Proben ersetzen keine manuelle Sichtabnahme oder vollständige Balanceprüfung im regulären PvE.


## Passive Wirkung und wirtschaftliche Vergleichsrechnung

Die drei produktiven Champions besitzen derzeit keine separate, ausgelöste passive Fähigkeit. Ihre ausgerüsteten Statuswerte wirken dauerhaft, und der einmalige Sammlungsbesitz liefert den gemeinsamen Drohnenbonus. Die neue Rolle soll zunächst ebenfalls ohne zusätzliche dauerhafte Multiplikatoren auskommen. Kurois einmaliger Salvenimpuls und Lunaras begrenzte Kontrolle sind vorgeschlagene, bedingte Wirkungen. Solaris' Stärke entsteht aus Zielzahl und Strahldauer. Diese Wirkungen sind in den obigen Fähigkeitstests beschrieben.

Mit allen drei bisherigen Champions beträgt der additive Schadensfaktor ohne weitere Boni 1 + 0,15 + 0,55 + 0,70 = 2,40. Der Ratenfaktor beträgt 1,05 × 1,15 × 1,20 = 1,449. Das Produkt 3,478 ist ein theoretischer Beitrag zur Feuerleistung vor anderen Systemen und Trefferverlusten. Es ist kein gemessener DPS-Wert. Auf Stufe 20 kommen pro Champion 0,228 zum Schadensfaktor hinzu, und jeder Ratenfaktor wird mit 1,057 multipliziert.

Unter der vorgeschlagenen reinen Champion-Verteilung liegt die Chance für einen bestimmten seltenen Champion bei 25 %, für einen bestimmten epischen bei 13,33 % und für Solaris bei 10 %. Ohne Garantien ergeben sich im Mittel 4, 7,5 beziehungsweise 10 Einzelziehungen bis zum ersten gewünschten Treffer. Bei 4 Cores je Einzelziehung sind das rechnerisch 16, 30 beziehungsweise 40 Cores. Zehnerpakete und Garantien verändern diese Erwartungswerte. Die Zahlen sind keine Änderung der produktiven Ziehung.
