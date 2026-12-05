# Fall 231 · CLIPPER.LIB · Implizite Registrierung eines Transfertreibers

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

`COPY TO … SDF` bindet den SDF-Treiber ein. Er steht bereits beim Programmstart in `RddList(RDT_TRANSFER)`. Die Anweisung mit `DELIMITED` innerhalb von `IF .F.` bindet keinen Treiber ein. Der Test vergleicht die Liste vor und nach dem Export sowie den Inhalt der SDF-Datei bytegenau.

`python3 referenz/programm.py fall231` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original.
