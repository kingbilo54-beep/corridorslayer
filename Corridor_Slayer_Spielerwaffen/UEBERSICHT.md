# Corridor Slayer · Spielerwaffen

Zwölf Kanonenstufen aus den Originalgrafiken. Jede Stufe liegt in zwei Montageansichten vor. Die Farben, Laufanordnung und Gehäuse der Waffen stammen aus den jeweiligen PNG-Vorlagen. Die Namen für Geschosse und Effekte beschreiben ihre Gestaltung. Die Vorlage enthält Bilder und Stufennummern.

## Montage und Abschuss

- **Rumpf wählen.** Für Stufe 1–10 funktioniert die Standardansicht. Die breiten Decks der Rümpfe 11 und 12 verwenden die Ansicht `spaet` mit niedrigerem Sockel und flacherer Laufachse. In jedem Waffenordner ordnet `waffe.json → hulls` alle zwölf Rumpfnamen einer Ansicht, einem Montagepunkt und einem Maßstab zu.
- **Koordinaten.** Alle Punkte sind Pixelpaare (x, y) ab der linken oberen Ecke des jeweiligen Frames. x wächst nach rechts, y nach unten. Die Rumpfpunkte beziehen sich auf das unbeschnittene Original-PNG. Alle Montagepunkte auf den Rümpfen und die zugehörigen Größen sind **visuell ermittelte Vorschläge**.
- **Rückstoß.** Ein Lauf entspricht einer Zeile im Feuer-Sheet. Die sechs Zellen dieser Zeile spielen einmal von links nach rechts. `clips[].emit_frame` bezeichnet den Abschussframe im gesamten Sheet. Die Ausgabe des Projektils erfolgt genau einmal beim Start des Clips. Nach seiner letzten Zelle wird das Ruhebild gezeigt. Die Nummern in der Abschussvorschau entsprechen `clips[].barrel`.
- **Ebenen ausrichten.** Die gewählte Kanone am festen Montageanker zeichnen. Beim Abschuss das Projektil mit seinem eigenen Anker auf die aktuelle Mündung setzen. Das Mündungsfeuer folgt der aktiven Öffnung anhand von `active_muzzle_px_by_frame`, solange es sichtbar ist. Nach dem Spawnen bewegt sich das Projektil selbstständig entlang von `fire_direction_unit`. Den Treffer am tatsächlichen Kollisionspunkt mit dem Anker aus `impact_sheet.png` platzieren.
- **Strahl auf Stufe 12.** `projectile.png` zeigt einen kurzen Strahlabschnitt in Schussrichtung. Für einen durchgehenden Strahl `beam_strip.png` verwenden. Der Anker sitzt links auf der Mittelachse. Die Endkappen laut `cap_left_px` und `cap_right_px` beibehalten, den Mittelteil auf die gewünschte Länge skalieren und das Ergebnis ausrichten. In Pygame für die Drehung `-angle_screen_cw_deg` verwenden. Den Mittelpunkt des gedrehten Streifens auf `Mündung + Richtung × Strahllänge / 2` setzen. Bei einer Strahllänge unter der gemeinsamen Kappenbreite den gesamten Streifen verkleinern.

### Platzierung in Pygame

Mit `H` als Bildschirmposition der linken oberen Rumpfecke und `u` als Maßstab des Rumpfs gelten folgende Beziehungen. Alle Vektoren können als `pygame.Vector2` geführt werden. Erst für das Zeichnen auf ganze Pixel runden.

```python
s = u * mount["scale"]
deck = H + pygame.Vector2(mount["anchor_in_original_hull_px"]) * u
gun_pos = deck - pygame.Vector2(view["mount_anchor_px"]) * s
mouth = gun_pos + pygame.Vector2(clip["active_muzzle_px_by_frame"][i]) * s
flash_pos = mouth - pygame.Vector2(view["assets"]["muzzle_flash_sheet.png"]["anchor_px"]) * s
shot_pos = mouth - pygame.Vector2(view["assets"]["projectile.png"]["anchor_px"]) * s
```

`i` ist der lokale Feuerframe von 0 bis 5. Alle Ebenen derselben Waffe mit `s` skalieren. `shot_pos` beim Auslösen mit `i = 0` übernehmen. Zur Frameauswahl gilt für den nullbasierten Sheetindex `k` die Spalte `k % columns` und Zeile `k // columns`.

## Originalvorlagen und Gestaltung

| Stufe | Ursprünglicher Dateiname | Visuelle Familie | Projektil oder Effekt | Läufe |
|---:|---|---|---|---:|
| 1 | `kanonen_lvl_1.png` | Leichte Einzellaufkanone | Stahlgeschoss | 1 |
| 2 | `kanonen_lvl_2.png` | Leichte Einzellaufkanone | Leuchtspurgeschoss | 1 |
| 3 | `kanonen_lvl_3.png` | Leichte Einzellaufkanone | Impulspatrone | 1 |
| 4 | `kanonen_lvl_4.png` | Mechanische Zwillingskanone | Zwillingsfeuer | 2 |
| 5 | `kanonen_lvl_5.png` | Mechanische Zwillingskanone | Schwere Zwillingskanone | 2 |
| 6 | `kanonen_lvl_6.png` | Mechanische Zwillingskanone | Panzerbrecher | 2 |
| 7 | `kanonen_lvl_7.png` | Verstärkte Zwillingskanone | Induktionszwilling | 2 |
| 8 | `kanonen_lvl_8.png` | Verstärkte Zwillingskanone | Ionenpuls | 2 |
| 9 | `kanonen_lvl_9.png` | Vierlingskanone | Flechette-Vierling | 4 |
| 10 | `kanonen_lvl_10.png` | Vierlingskanone | Plasma-Vierling | 4 |
| 11 | `kanonen_lvl_11.png` | Elektromagnetische Zwillingslanze | Schienenlanze | 2 |
| 12 | `kanonen_lvl_12.png` | Zwillings-Strahlemitter | Resonanzstrahl | 2 |

## Abspielwerte

| Datei | Frames | Tempo | Loop | Verwendung |
|---|---:|---|---|---|
| `cannon_idle.png` | 1 | statisch | nein | Ruhebild |
| `cannon_fire_sheet.png` | 6 je Lauf | Stufe 1–10 mit 26 FPS, 11–12 mit 22 FPS | nein | eine Zeile pro Auslösung |
| `muzzle_flash_sheet.png` | 6 | 32 FPS | nein | einmal je Abschuss, endet transparent |
| `projectile.png` | 1 | statisch | nein | Projektil einschließlich kurzem Leuchtschweif, falls vorhanden |
| `projectile_flight_sheet.png` | 8 | 24 FPS | ja | Stufen 3, 7, 8, 10, 11, 12 |
| `impact_sheet.png` | 10 | Stufe 1–8 mit 28 FPS, 9–12 mit 24 FPS | nein | zwei Zeilen à fünf Frames, anschließend ausblenden |
| `beam_strip.png` | 1 | statisch | nein | Stufe 12, lokaler horizontaler Strahlstreifen |

## Montageanker und Mündungen

Maße in Pixeln. Standard passt zu Rumpf 1–10, Spät zu 11–12. Die Mündungen sind in Laufreihenfolge für das Ruhebild angegeben. Die Schussposition während des Rückstoßes steht für jeden einzelnen Frame im JSON. Die Tabelle in `Assetdaten.csv` enthält die Zellmaße, das Raster, den Anker und das Timing jeder PNG-Ebene.

| Stufe | Ansicht | Kanonenzelle | Montageanker | Mündungen in Ruhe | Geprüfter Vorschaurumpf |
|---:|---|---|---|---|---:|
| 1 | Standard | 376 × 372 | (153, 284) | (340, 190) | 1 |
| 1 | Spät | 376 × 344 | (153, 265) | (340, 199) | 11 |
| 2 | Standard | 344 × 348 | (154, 270) | (312, 145) | 2 |
| 2 | Spät | 344 × 312 | (154, 234) | (312, 151) | 12 |
| 3 | Standard | 220 × 212 | (96, 166) | (193, 110) | 3 |
| 3 | Spät | 220 × 196 | (96, 152) | (193, 115) | 11 |
| 4 | Standard | 252 × 228 | (97, 180) | (228, 107) · (197, 120) | 4 |
| 4 | Spät | 252 × 212 | (97, 164) | (228, 111) · (197, 123) | 12 |
| 5 | Standard | 280 × 248 | (94, 211) | (256, 135) · (222, 146) | 5 |
| 5 | Spät | 280 × 232 | (94, 193) | (256, 140) · (222, 150) | 11 |
| 6 | Standard | 316 × 280 | (104, 238) | (291, 159) · (256, 175) | 6 |
| 6 | Spät | 316 × 268 | (104, 225) | (291, 166) · (256, 181) | 12 |
| 7 | Standard | 180 × 160 | (59, 133) | (159, 86) · (139, 95) | 7 |
| 7 | Spät | 180 × 152 | (59, 125) | (159, 90) · (139, 98) | 11 |
| 8 | Standard | 192 × 164 | (63, 137) | (174, 87) · (149, 96) | 8 |
| 8 | Spät | 192 × 156 | (63, 128) | (174, 91) · (149, 99) | 12 |
| 9 | Standard | 200 × 180 | (73, 149) | (177, 94) · (177, 107) · (161, 103) · (161, 118) | 9 |
| 9 | Spät | 200 × 172 | (73, 138) | (177, 98) · (177, 111) · (161, 108) · (161, 119) | 11 |
| 10 | Standard | 224 × 188 | (76, 157) | (203, 109) · (203, 126) · (186, 117) · (186, 135) | 10 |
| 10 | Spät | 224 × 184 | (76, 148) | (203, 113) · (203, 131) · (186, 123) · (186, 137) | 12 |
| 11 | Standard | 356 × 204 | (114, 163) | (334, 164) · (295, 181) | 9 |
| 11 | Spät | 356 × 208 | (114, 162) | (334, 170) · (295, 186) | 11 |
| 12 | Standard | 372 × 232 | (123, 177) | (338, 171) · (291, 195) | 10 |
| 12 | Spät | 372 × 236 | (123, 182) | (338, 179) · (291, 202) | 12 |

## Montagepunkte auf den Originalrümpfen

Die Spalte Maßstab gilt für die Kanone derselben Stufe auf dem unskalierten Rumpf. Für andere Kombinationen enthält die JSON-Datei der jeweiligen Kanone den passenden Maßstab.

| Rumpf | Originalgröße | Montagepunkt im Rumpf | Waffenmaßstab |
|---|---|---|---:|
| `ship_lvl_1.png` | 1654 × 869 | (909, 417) | 0.76471 |
| `ship_lvl_2.png` | 428 × 234 | (234, 111) | 0.23006 |
| `ship_lvl_3.png` | 507 × 253 | (248, 101) | 0.45500 |
| `ship_lvl_4.png` | 571 × 289 | (384, 159) | 0.44017 |
| `ship_lvl_5.png` | 638 × 310 | (466, 158) | 0.40154 |
| `ship_lvl_6.png` | 666 × 324 | (474, 158) | 0.36486 |
| `ship_lvl_7.png` | 650 × 475 | (479, 251) | 0.74843 |
| `ship_lvl_8.png` | 651 × 475 | (481, 251) | 0.68391 |
| `ship_lvl_9.png` | 649 × 479 | (478, 252) | 0.65363 |
| `ship_lvl_10.png` | 775 × 723 | (583, 406) | 0.61951 |
| `ship_lvl_11.png` | 840 × 490 | (671, 329) | 0.41369 |
| `ship_lvl_12.png` | 900 × 483 | (771, 354) | 0.44034 |

Die Montagebilder zeigen die jeweilige Kanone in Ruhe und jeden Lauf beim Abschuss. Der Schiffskörper ist ausschließlich in den Montagevorschauen enthalten. Geprüft wurden die exportierten Bilddaten, die Verankerung und die Komposition auf den Originalrümpfen. Eine Prüfung im laufenden Spiel setzt den Spielcode und dessen Skalierung voraus.
