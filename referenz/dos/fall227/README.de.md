# Fall 227 · CLIPPER.LIB · Ordnungsinformationen für NTX und CDX

[English](README.md) · [Stand der CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Vergleich prüft `DbOrderInfo()` mit zwei NTX-Ordnungen und einer CDX-Datei mit zwei Tags. Abgedeckt sind Schlüssel- und Filterausdrücke, Ordinal- und Satzpositionen, Namen, Indexdateien, Ordnungsanzahl und die Kennzeichen für bedingte, absteigende und eindeutige Ordnungen. Der NTX-Test fragt eine andere Ordnung per Name und Nummer ab. Er erfasst auch, dass eine Dateiangabe bei `DBOI_ORDERCOUNT` die Anzahl für die gewählte NTX-Ordnung liefert.

Die Konstanten stehen in `ORD.CH`. DOS-Indexdateihandles und weitere treiberspezifische Abfragen und Änderungen sind noch offen.

`python3 referenz/programm.py fall227` vergleicht mit den aufgezeichneten Ergebnissen. Mit `--dos` wird der Vergleich gegen das Original wiederholt.
