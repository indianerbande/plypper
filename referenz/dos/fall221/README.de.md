# Fall 221 · EXTEND.LIB · Verzeichnis-Arrays und DOS-Pfade

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test legt ein Unterverzeichnis an, öffnet eine Datei mit einem DOS-Pfad mit Rückstrich und prüft die Dateimetadaten in vorbereiteten `ADIR()`-Arrays. Er vergleicht außerdem die Fehlercodes von `MAKEDIR()` und die Auswirkungen von `SET DEFAULT` auf `DEFPATH()` und `ADIR()`.

`python3 referenz/programm.py fall221` vergleicht mit der Aufzeichnung. `--dos` wiederholt den Vergleich gegen das Original.
