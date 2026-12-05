# Fall 213 · DBFMEMO · FPT und DBV anlegen und lesen

[English](README.md) · [DBFMEMO-Treiber](../../../docs/referenz/dbfmemo.de.md)

CA-Clipper legt `ITEMS.DBF`, `ITEMS.FPT` und `BYCODE.NTX` an, nachdem DBFNTX als Basistreiber und `.FPT` als `MFILEEXT` gewählt wurden. Eine zweite Tabelle verwendet die Standardendung `.DBV`. Beide Memo-Dateien tragen die FlexFile-3-Signatur. Die aufgezeichneten Dateien und die 218 OMF-Exporte stammen aus dem DOS-Original.

Der Vergleich prüft den bisherigen und aktuellen Basistreiber, die Indexendung, die Sortierung, die Suchergebnisse, alle Memo-Bytes und die direkte Ausgabe mit `? NOTE`. Er prüft außerdem das Kopieren und Anhängen mit DBFMEMO als Standardtreiber und das Kopieren nach dem Wechsel auf DBFNTX. Beim Öffnen und Lesen der DOS-Dateien bleiben die Eingabedateien bytegenau erhalten. Im frischen DOS-Lauf öffnet auch CA-Clipper die von Plypper angelegten Dateien. `python3 referenz/dbfmemo.py` führt diesen Fall und [Fall 214](../fall214/README.de.md) aus. `--dos` wiederholt die Vergleiche mit dem Original.
