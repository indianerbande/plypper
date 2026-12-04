# Fall 161 · REICOM-Bildschirmdialoge und Druckermeldungen

[English](README.md)

Das Prüfprogramm ruft alle elf Bildschirmroutinen, `CheckPrn()` und die öffentlichen Einstiege `RcScreen()` und `RcPrint()` auf. Beide Einstiege liefern NIL. Der Vergleich umfasst 97 Ausgabezeilen und 14 vollständige VGA-Bilder mit je 80×25 Zellen, insgesamt 56.000 Zeichen- und Attributbytes. [Prüfprogramm](CHECK.PRG) · [Sollausgabe](erwartet/RESULT.TXT) · [VGA-Bilder](erwartet/SCREENS.BIN)

| Bereich | Was der DOS-Lauf prüft |
| --- | --- |
| Zeichnen | `ColorDef()`, Hintergrund und Titel von `MenuMask()`, Standardrahmen und Cursorposition von `ShadowBox()` sowie Standardwerte, Löschen und Rücksetzen des Cursors bei `Flagge()`. |
| Auswahl und Eingabe | Bestätigen und Abbrechen bei `JaNein()` und `Nachfrage()`, einschließlich Auswahlwert, gepolstertem Titel und zurückgeschriebenen Vorgaben. `Eingabe()` verwendet die Eingabemaske, entfernt Rand-Leerzeichen und erhält beim Abbruch den Ausgangswert. Eine Tastenfunktion liest Name, Maske und Farben des aktiven GET. |
| Meldungen | `WaitForKey()`, `Taste()`, `ForUpdate()` und `ShowError()` verarbeiten Tasten aus dem Clipper-Puffer. Das Bild von `ForUpdate()` zeigt den auf zehn Zeichen gekürzten Namen der aufrufenden statischen Prozedur. Der Test vergleicht auch den wiederhergestellten Hintergrund. |
| Drucker | Das anwendungseigene `PrintStat()` liefert 144 für druckbereit sowie die Statusbytes 41 (Zeitüberschreitung, Übertragungs- und Papierfehler), 40 (Übertragungs- und Papierfehler) und 32 (Papierfehler). Drei Bildschirmbilder zeigen die für die jeweilige Kombination gewählte Meldung. Der Treiber erhält standardmäßig Port 1 und bei explizitem Aufruf Port 2. Während der Meldungen liest eine Tastenfunktion den Wert der privaten Speichervariablen `Status`. Nach dem Aufruf ist der Wert des Aufrufers wieder sichtbar. |

Dasselbe Prüfprogramm lief unter DOS auch mit RCOOP.LIB. Alle 14 Bilder waren bytegleich. Die an eine Tastenfunktion gemeldete Quellzeile hängt von der Bibliothek ab. Die Tabelle zeigt die Argumente, die der Codeblock der Anwendung erhält.

| Aufrufer | REICOM-Zeile | RCOOP-Zeile | Variable |
| --- | ---: | ---: | --- |
| JANEIN | 182 | 162 | MENUANSWER |
| NACHFRAGE | 412 | 392 | NAUSWAHL |
| EINGABE | 115 | 95 | GET-Name in Großbuchstaben einschließlich Leerzeichen |
| TASTE | 276 | 256 | Leere Zeichenfolge |

`python3 referenz/programm.py fall161` prüft die gespeicherten Werte. Für den frischen DOS-Lauf `REICOM_ROOT` auf die Installation mit der Originalbibliothek setzen und `--dos` ergänzen. Für einen manuellen Vergleich mit RCOOP beim Übersetzen `CHECK_RCOOP` definieren und mit der Linkerdatei aus Fall 159 linken. Dadurch verwendet das Programm die zwei Moduleinstiege mit ihren RCOOP-Namen. [REICOM-Linkerdatei](programm.lnk) · [RCOOP-Linkerdatei](../fall159/programm.lnk)
