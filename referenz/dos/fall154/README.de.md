# Fall 154 · OOP.CH und der originale GET-Editor

[English](README.md)

Das Programm bindet `OOP.CH` ein, initialisiert das System, erzeugt einen Desktop, eine Meldung und ein Popup mit einem Eintrag. Der DOS-Build verwendet den installierten Originalheader. Plypper stellt einen kompatiblen Header bereit. [Prüfprogramm](CHECK.PRG) · [Plypper-Header](../../../plypper/include/OOP.CH)

Ein Fehlerblock lässt `NewKeyInput()` nach dem dokumentierten Fehler bei `ALLTRIM(NIL)` fortfahren. Danach übernimmt der reguläre GET-Editor. DOSBox-X sendet die Druck- und Loslasscodes für **X**, **Y** und **Enter** an den Tastaturcontroller. Plypper erhält dieselben Kleinbuchstaben und Enter über das Terminal. Das Picture `!!!!!` ergibt in beiden Systemen `XY`. Der Vergleich umfasst die fünf Protokollzeilen und zwei vollständige Textbildschirme. Die erste Aufnahme zeigt das editierte Feld mit den Farben der Anwendung, die zweite den wiederhergestellten Hintergrund. [DOS-Protokoll](erwartet/RESULT.TXT) · [VGA-Aufnahmen](erwartet/INPUT.BIN)

Für diesen Lauf ist der Clipper-5.3-Fenstertreiber `CTUS.OBJ` aus der Tools-Referenz erforderlich (SHA-256 `e2597e7f3f10c9ea95a6b427190d81c4db6995498e8a4ac6499cb1363022d944`). Mit dem installierten Plischka-Treiber `CTGR.OBJ` führt der fortgesetzte Aufruf unter DOSBox-X zu CPU-Interrupt 6. Plischkas regulärer Filteraufruf endet bereits im Konstruktor. [Eingabekonstruktor und Lagerfilter](../fall148/README.de.md)

`python3 referenz/programm.py fall154` prüft die gespeicherten Werte. Für den frischen Vergleich `OOP_ROOT` auf die Installation mit `INCLUDE/OOP.CH` und den Bibliotheken setzen. Den Treiber bei Bedarf per `CT53_WINDOW_DRIVER` angeben und `python3 referenz/programm.py --dos fall154` ausführen.
