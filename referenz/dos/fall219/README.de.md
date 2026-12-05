# Fall 219 · EXTEND.LIB · Zeit, Zeichenketten, Memos und Lesetasten

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test vergleicht Zeitumrechnung über Mitternacht, das Auffüllen von Zahlen und Zeichenketten, den Rest mit Vorzeichen, Klangschlüssel, Zeichenklassen für alle 256 Bytewerte, Memo-Umbrüche und Zeilenaufteilung sowie die Rückgabewerte von `READKEY()`. Das [OMF-Verzeichnis](erwartet/EXPORTS.TXT) erfasst alle 190 öffentlichen Symbole des Originals.

`python3 referenz/programm.py fall219` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
