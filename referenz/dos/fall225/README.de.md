# Fall 225 · CLIPPER.LIB · Tabellen-, Feld- und Datensatzinformationen

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Vergleich prüft `DbInfo()`, `DbFieldInfo()`, `DbRecordInfo()` und `FCount()` mit dem DBFNTX-Treiber. Er deckt DBF- und DBT-Metadaten, Feldbeschreibungen, Filtertext, den Zustand des Satzpuffers und Sperren bei gemeinsamem, exklusivem und schreibgeschütztem Zugriff ab. `DbRecordInfo(DBRI_RECNO)` liefert im aktiven NTX die Position in der Ordnung, ohne den physischen Satzzeiger zu bewegen. Bei einer einzigen NTX-Ordnung liefert eine implizite Abfrage am Dateiende die Indexposition des ersten physischen Datensatzes.

Die Konstanten stehen in `DBINFO.CH` und `DBSTRUCT.CH`. Die vorhandenen BLOB-Operationen verwenden dieselben Einstiegspunkte. DOS-Dateihandles und zusätzliche treiberspezifische Informationscodes sind noch offen.

`python3 referenz/programm.py fall225` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
