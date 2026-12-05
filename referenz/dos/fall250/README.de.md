# Fall 250 · CLIPPER.LIB · Tastaturpuffer und NextKey

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Das Programm füllt den Clipper-Tastaturpuffer mit einem gewöhnlichen Zeichen, Esc und einem CP437-Byte. Wiederholte `NextKey()`-Aufrufe liefern denselben Code und lassen `LastKey()` unverändert. Das anschließende `Inkey()` entnimmt die Taste und aktualisiert `LastKey()`.

Weitere Prüfpunkte sind `CLEAR TYPEAHEAD`, ein Puffer der Größe null und die Tastenabfrage mit `SET EVENTMASK TO 0`. Das lokale DOS-Archiv exportiert `NEXTKEY` aus dem Modul `TERM`. [CA-Clipper-Referenz zu NextKey](https://harbour.github.io/doc/clc53.html#nextkey)

Mit `python3 referenz/programm.py fall250` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
