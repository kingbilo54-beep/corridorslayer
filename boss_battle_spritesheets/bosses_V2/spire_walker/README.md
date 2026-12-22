# Spire Walker

Linsenstrahl am Kopf führen. Für Split drei Strahlen bei ±15 Grad und 0 Grad. Greifer treffen im Bogen. Blink versetzt nach der Auflösung. Entladung vom Kern aus.

## Einbindung in Pygame

Die PNGs verwenden RGBA mit geradem Alpha. Mit convert_alpha() laden. Der Ursprung der Zelle ist links oben. Aus dem Raster mit Spaltenzahl C ergibt sich für Index f das Rechteck ((f % C) * w, (f // C) * h, w, h). Die linke obere Ecke beim Zeichnen ist Weltanker minus pivot. Für den Körper gilt (240,208) in jeder 480 × 416 großen Zelle. Nicht erneut spiegeln. Die Engine setzt die Bewegung nach links und die Kollisionen um. Größenfaktor auf Pivot, Bild und alle Anschlüsse gleichermaßen anwenden.

manifest.json ist die Laufzeittabelle. codex.csv ist die kompakte Tabelle mit Semikolon als Trennzeichen. Zeiten in ms. Alle Indizes beginnen bei 0, außer trigger_1 für die menschliche Zählung. Intervalle schließen beide Grenzen ein. Der Auslöser liegt bei start × frame_ms. Mehrere Ereignisse des gleichen Frames können gleichzeitig feuern. Beim Überspringen von Bildern alle neu überquerten Auslöser einmal auswerten. Farben, Namen, Mechaniken und Zeiten sind Vorschläge für diesen Assetsatz. Bestehende Spielwerte und Hitboxen gesondert abstimmen.

## Zustände

- Idle und Bewegung laufen in Schleife. Bei Fortbewegung die Weltposition nachführen. Die Bewegung in der Zelle liefert die Körperaktion.
- Die drei Angriffe jeder Phase enthalten Ausholen, Aktion und Rückkehr. prepare ist ein optionaler separater Ladeimpuls. recover kann nach einem Abbruch oder einer Trefferpause eingesetzt werden. Beide nicht automatisch an jeden Angriff hängen.
- Die Sonderhaltung jeder Form ist als Loop für eine verlängerte Lade-, Schutz- oder Wartephase gedacht. Einen dauerhaften Schild oder ein Feld bei Bedarf als separate FX-Schicht weiterführen.
- Bei p1_to_p2 wechselt die sichtbare Form unter dem Lichtimpuls ab Index 14. Danach P2 Idle. p2_to_p1 ist eine optionale Rückverwandlung. Für einen einmaligen Phasenwechsel weglassen.
- hurt unterbricht bei Bedarf. death endet mit einer vollständig transparenten Zelle zum Entfernen der Figur. Bei einmaligen Aktionen können erster und letzter Frame dieselbe Ruhepose haben. GIFs wiederholen sich zur Sichtprüfung unabhängig vom Laufzeit-Loop.

## Ereignisse und Effekte

sockets enthält pro Körperbild cast, head, hand und core als lokale Pixelpaare. cast ist der vorgesehene Ursprung. Die anderen Anschlüsse sind Hilfspunkte. Für at=target den Zielpunkt verwenden. Bei ground die x-Koordinate von cast auf die Bodenlinie projizieren. Bei when=on_impact den Effekt erst beim tatsächlichen Treffer erzeugen. Das Feld impact benennt den zusätzlichen Trefferblitz für bestätigte Treffer. Die Tabelle listet Grafikereignisse. Ein Ladeblitz, Teleport, Schild oder Spawn verursacht allein keinen Schaden.

- beam am Ursprung nachführen. Die sichtbare Länge beträgt 460 px nach links. X-Skalierung an die Reichweite anpassen und den Pivot mitskalieren. angles in Grad relativ zur linken Achse. Bei mehreren Winkeln getrennte Instanzen erzeugen.
- shot am Start einmal erzeugen und mit eigener Geschwindigkeit bewegen. Die Zelle bleibt lokal zentriert. Die Kollisionsabfrage folgt der Flugbahn bis zum Kontakt. Die Projektillebensdauer ist unabhängig vom Auslöseframe.
- field bis zum Ablauf der Fähigkeit wiederholen. slash und hit einmal ausspielen. Für den Nahkampf die im Manifest angegebenen aktiven Frames verwenden, pro Fenster und Ziel höchstens einen Treffer registrieren. Die Größe leuchtender Pixel ist keine Hitbox.
- preview enthält die einzelnen Clips vor dunklem Grund. combat.gif kombiniert die sechs Angriffe mit Effekten in der Reihenfolge P1 und P2, jeweils Angriff 1, Angriff 2, Spezial. Flugbahn und Distanz sind Vorschauwerte.

Es sind eigenständige 2D-Gelenkanimationen. Die beigefügten Referenzen zeigen die beiden Ausgangsposen. Dieser Ordner enthält keine Änderungen am Spielcode.
