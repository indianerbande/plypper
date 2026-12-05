# Fall 243 · CLIPPER.LIB · Blöcke für Felder und Speichervariablen

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test erstellt Lese- und Schreibblöcke mit `FieldBlock()`, `FieldWBlock()` und `MemVarBlock()`. Er prüft Feldzugriffe im aktuellen und im fest gebundenen Arbeitsbereich, Änderungen in beiden Tabellen und die Auswertung nach Schließen und Wiederöffnen einer Tabelle. Außerdem prüft er, welche Variable der Speicherblock bei gleichnamigen privaten Variablen findet und wie er auf freigegebene Variablen reagiert. Ein `NIL`-Argument liest den Wert. Feldzuweisungen liefern den übergebenen Wert auch dann, wenn die DBF den Text beim Speichern kürzt.

`python3 referenz/programm.py fall243` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
