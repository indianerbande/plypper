# Fall 242 · CLIPPER.LIB · NTX-Teilindizes und der DBF-Basistreiber

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Das Programm erstellt und öffnet einen NTX-Teilindex für einen bestimmten Satz. Es prüft außerdem einen bedingten NTX-Index aus `INDEX ON … FOR` und vergleicht `OrdDescend()` bei NTX und bei einem namentlich gewählten CDX-Tag. Zum Schluss ruft es `DBFOnly()` auf, wählt mit `DbSetDriver("DBF")` den Basistreiber und erstellt und öffnet damit eine Tabelle ohne Indextreiber.

`python3 referenz/programm.py fall242` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
