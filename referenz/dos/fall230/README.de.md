# Fall 230 · CLIPPER.LIB · Programmabbruch bei RDD-Registrierungsfehlern

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Fall 230 versucht, den bereits aktiven Treiber `DBFNTX` erneut zu registrieren. Die Fälle 232 und 233 übergeben einen nicht verfügbaren Treiber beziehungsweise einen Namen mit mehr als acht Zeichen. Jedes Programm schreibt vor dem Aufruf die aktuelle Treiberliste. Das Original endet mit Status 1. Die Tests vergleichen die gespeicherte Liste und den Status und prüfen, dass weder der `RECOVER`-Zweig noch die folgende Anweisung etwas ausgibt. Plypper meldet die internen Fehlernummern 9001, 9002 und 9003 auf der Standardfehlerausgabe.

`python3 referenz/programm.py fall230 fall232 fall233` vergleicht mit den Aufzeichnungen. Mit `--dos` laufen die Originalprogramme erneut.
