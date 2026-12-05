# Fall 222 · CA-Clipper · Memo-Positionen

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test vergleicht `MLPos()`, `MLCToPos()` und `MPosToLC()` mit CA-Clipper 5.3. Er prüft Zeilenanfänge und die Umrechnung zwischen Byteposition und formatierter Zeile und Spalte bei Wortumbruch, harten und weichen Zeilenumbrüchen, Tabs und OEM-Bytes. Byteposition und Zeile zählen ab 1, Spalten ab 0. Der Test deckt auch die Rückgabewerte am Textende, in leeren Zeilen und bei fehlenden Argumenten ab.

`MLCToPos()` liefert im Original bei Zeilenbreiten unter 5 den Wert 1. Größere Spaltenwerte können einen berechneten Wortumbruch überschreiten. Bei einer im Text gespeicherten Umbruchmarke endet die Suche. Eine negative Tabulatorbreite kann im DOS-Original durch 16-Bit-Überläufe Spaltenwerte wie 65534 erzeugen. Dieses Verhalten ist nur teilweise nachgebildet.

`python3 referenz/programm.py fall222` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
