# TEC-03 – GitHub-Synchronisation vorbereiten

## Stand

Die Auswahl ist lokal im Git-Index vorbereitet. Der abgefragte Remote-Branch `codex/combat-campaign-revamp` stand auf `150faf9`. Es wurden weder ein Commit noch ein Push ausgeführt.

Der Index enthält rund 5.011 Dateien mit insgesamt etwa 7,47 GB entpacktem Inhalt. Hinzu kommen gegenüber dem bisherigen Stand rund 6,79 GB neue oder geänderte Inhalte. Die exakten Werte vor diesem Bericht betrugen 5.010 Indexdateien und 7.465.997.519 Byte. Davon entfallen 6.071.536.705 Byte auf 1.778 Git-LFS-Dateien. Die tatsächliche Übertragungsmenge hängt von bereits vorhandenen Objekten und der Git-Kompression ab.

## Auswahl und Ausschlüsse

- Laufzeitcode, Abhängigkeiten, Tests, Werkzeuge, Berichte, Roadmap sowie die benötigten Grafik-, Animations- und Datenpakete sind aufgenommen.
- `.gitignore` schließt lokale Spielstände, Einstellungen, Laufzeitprotokolle, Bytecode, temporäre Dateien, Backups, Schlüsseldateien und historische ZIPs aus. Vier ausdrücklich verlinkte Prüfprotokolle bleiben als Nachweise versioniert.
- Die zuvor versionierten Dateien `corridor_slayer_modules.json`, `corridor_slayer_skills.json`, `ui_prefs.json`, `corridor_slayer.log` und die lokale `.lnk`-Verknüpfung werden aus dem zukünftigen Repository entfernt. Ihre lokalen Dateien bleiben erhalten. Frühere Git-Commits enthalten die damaligen Dateien weiterhin.
- 141 der 151 bereits lokal entfernten Dateien hatten inhaltlich identische Gegenstücke. Die zehn übrigen betrafen historische Dokumentation, eine alte Referenzgrafik und frühere Eye-Sheets. Aktive Pfade und Asset-Register verwenden die neuen beziehungsweise archivierten Bestände. Die alten Versionen bleiben über die Git-Historie erreichbar.
- Die drei historischen ZIPs wurden anhand von Größe und CRC mit den entpackten Beständen verglichen. Die Bossarchive decken 59 von 59 beziehungsweise 678 von 678 Dateien ab. Zwei zusätzliche Dokumente aus dem Antriebsarchiv liegen unter `asset_archive/engine_source_packages/Antriebsgrafiken_LVL1-15/zip_documents/`. Die ZIPs selbst bleiben lokal erhalten.

## Abhängigkeiten und Prüfung

Für alle 225 Missionen wurden GIF-Quelle, Laufzeitpaket und statischer Rückfallpfad gegen den Index geprüft. Alle 675 Pfade sind enthalten. Die aktiven Boss-, Gegner-, Schiffs- und NEXUS-Assetordner wurden ebenfalls mit dem Index abgeglichen. Die lokale Verknüpfung im Schiffsordner ist ausgeschlossen.

Alle neuen LFS-Zeiger wurden gegen die SHA-256-Prüfsumme der lokalen Quelldatei geprüft. Die zugehörigen lokalen LFS-Objekte liegen vor. Eine Prüfung der ausgewählten Laufzeitcodepfade, Assetpakete, Werft und Skilltree erfolgte aus einem isolierten, mit lokalen LFS-Objekten vollständig wiederhergestellten Index-Checkout. 68 gezielte Tests bestanden. Ein einfacher Scan der versionierbaren Textdateien auf gängige Zugangsdatenmuster ergab keine Treffer.

## Veröffentlichung

GitHub blockiert reguläre Git-Dateien über 100 MiB und begrenzt einzelne Pushes auf 2 GiB. Große Animations- und Grafikpakete sind über `.gitattributes` für Git LFS eingerichtet. Der lokale LFS-Pre-Push-Hook ist installiert. Das verfügbare LFS-Kontingent und mögliche Kosten hängen vom Repository-Konto ab und wurden nicht verifiziert.

Nach Prüfung des vorbereiteten Index können diese Befehle verwendet werden.

```powershell
git diff --cached --stat --no-renames
git commit -m "Version complete Corridor Slayer development state"
git push origin codex/combat-campaign-revamp
```

Kein weiteres pauschales `git add` ist erforderlich. Für einen frischen Checkout wird Git LFS benötigt. Die aktuellen Grenzen dokumentieren [GitHub Repository limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits) und [Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs).
