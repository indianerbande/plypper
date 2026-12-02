# Fall 44 – Datumsnamen und Datumstext

[English](README.md)

`CTODOW()` und `CTOMONTH()` suchen englische Namen unabhängig von der Groß- und Kleinschreibung. Bei einem mehrdeutigen Präfix liefert die Bibliothek die höchste passende Nummer. So ergibt `CToMonth("J")` Juli und `CToDoW("T")` Donnerstag.

`DMY()` und `MDY()` formatieren einen explizit übergebenen Datumswert mit ausgeschriebenem Monatsnamen. `SET CENTURY` bestimmt die Jahresbreite. `DMY()` kann einen Punkt nach dem Tag setzen. Ein leerer Datumswert ergibt eine leere Zeichenfolge. Aufrufe ohne gültiges Datumsargument lieferten im Original teils Bytes aus der Laufzeitumgebung. Die Abnahme beschränkt sich bei diesen beiden Funktionen auf Datumsargumente.

Dieser Fall bindet die Real-Mode-Bibliothek für Clipper 5.3 aus CA-Clipper Tools 3.0b. Die ursprüngliche 3.0-Bibliothek lieferte bei diesen Funktionen mit Clipper 5.3 fehlerhafte Ergebnisse. [Installation der 3.0b-Referenzbibliothek](../README.de.md#tools-30b-für-clipper-53)

```sh
python referenz/programm.py fall44
python referenz/programm.py --dos fall44
```
