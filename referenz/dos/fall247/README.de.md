# Fall 247 · CLIPPER.LIB · Bildschirm- und Druckerausgabe

[English](README.md) · [Unterstützung der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test liest Bildschirmzeichen und VGA-Attribute nach `DevOut()` und `DevOutPict()`. Er prüft numerische, logische und Großschreibungs-Pictures, leere und ungültige Pictures, eine explizite Farbe und die Ausgabe bei `SET CONSOLE OFF`. Auch am rechten Bildschirmrand und bei negativen Startkoordinaten rückt die logische Spalte um die volle Breite des ausgegebenen Werts weiter. `DevPos()` gibt sein erstes Argument zurück.

Bei `SET DEVICE TO PRINTER` vergleicht der Test `PRow()` und `PCol()` nach dem Positionieren und Schreiben. Er vergleicht auch die Bytes in `PRINT.PRN`, einschließlich Rand, Leerzeichen, CRLF, des Seitenvorschubs beim Sprung in eine frühere Zeile und der direkt mit `DevOut()` geschriebenen Steuerbytes. `DevOutPict()` verwendet die von Plypper unterstützten `Transform()`-Formate.

Mit `python3 referenz/programm.py fall247` gegen die Aufzeichnung testen. `--dos` startet zusätzlich das Original.
