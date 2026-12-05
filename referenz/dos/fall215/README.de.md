# Fall 215 · DBFBLOB · Binärdaten in indizierten Memo-Feldern

[English](README.md) · [BLOB-Referenz](../../../docs/referenz/dbfblob.de.md)

Die Programme tauschen DBF, FPT und NTX mit DOS aus. Sie importieren 69.641 Bytes mit allen 256 Bytewerten, eine zweite Binärdatei unter Datensatzsperre und eine leere Datei. Nach schreibgeschütztem Öffnen wählt `DbSeek()` die Datensätze aus. Der Vergleich prüft alle Ausgabedateien bytegenau, einschließlich der leeren Ausgabe und des Anhängens am letzten Byte einer vorhandenen Zieldatei.

`erwartet/EXPORTS.TXT` erfasst 212 öffentliche OMF-Symbole aus der originalen `DBFBLOB.LIB`. Die Feldfunktionen aus `BLOB.CH` führen zu `DbFilePut()` und `DbFileGet()`. Für den Zugriff auf DBF-Memofelder bindet der Fall DBFMEMO ein. [Test mit eigenständigem DBFBLOB-Treiber](../fall216/README.de.md)

`python3 referenz/dbfblob.py` führt beide Fälle aus. Mit `--dos` werden frisch erzeugte Dateien in beide Richtungen ausgetauscht.
