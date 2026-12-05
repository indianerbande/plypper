# Fall 249 · CLIPPER.LIB · Bildschirmausgabe und Monitorzustand

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

`DispOut()` schreibt an der aktuellen Cursorposition. `DispOutAt()` setzt den Cursor zuerst auf die angegebenen Koordinaten. Der Test vergleicht Zeichen und VGA-Attribute, einschließlich expliziter Farben, `NIL`, nicht darstellbarer Werttypen und des rechten Bildschirmrands. Auch bei `SET DEVICE TO PRINTER` und `SET CONSOLE OFF` geht die Ausgabe auf den Bildschirm.

Die lokale CA-Clipper-Bibliothek exportiert `DispOutAt()` aus `DBGSHADO`. Eine nichtnumerische Koordinate ergibt null. Der Cursor rückt auch bei einem fünften Argument `.F.` weiter. Der Test prüft außerdem `IsColor()` im Standard-Farbmodus und den von `NoSnow()` zurückgegebenen vorherigen Zustand. Plypper führt den Schalter für die CGA-Schneeunterdrückung als Terminalzustand. [CA-Clipper-Referenz zu DispOut](https://harbour.github.io/ng/c53g01c/ng3d17b.html) · [CA-Clipper-Referenz zu IsColor](https://harbour.github.io/ng/c53g01c/ng631a4.html)

Mit `python3 referenz/programm.py fall249` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
