# Fall 214 · DBFMEMO · Memos und Indexschlüssel ändern

[English](README.md) · [DBFMEMO-Treiber](../../../docs/referenz/dbfmemo.de.md)

Der Test öffnet die DOS-Dateien aus [Fall 213](../fall213/README.de.md) im Shared-Modus. Er sperrt einzelne Datensätze, ändert den Indexschlüssel `LONG` in `LATER`, ersetzt ein Memo durch 1.121 Bytes, leert ein weiteres und füllt ein bislang leeres Memo. Der Ersatztext enthält NUL, ein DOS-Dateiende-Byte und ein CP437-Zeichen. Das Protokoll prüft `DbSeek()`, `Found()`, `Eof()` und `RecNo()` vor und nach dem erneuten Öffnen der Tabelle und des Indexes.

Der Vergleich prüft die vollständigen gespeicherten Memo-Bytes und den DBF-Datensatzaufbau. Im frischen Lauf ändert DOS eine von Plypper erzeugte Tabelle und liest eine von Plypper geänderte DOS-Tabelle. `python3 referenz/dbfmemo.py` führt beide Fälle aus. `--dos` wiederholt die Vergleiche mit dem Original.
