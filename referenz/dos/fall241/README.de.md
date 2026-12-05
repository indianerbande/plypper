# Fall 241 · CLIPPER.LIB · Vorgabetreiber und bedingte NTX-Indizes

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test vergleicht `DbSetDriver()`, Fehler beim Treiberwechsel und `RddName()` mit Arbeitsbereichsangaben. Anschließend speichern `OrdCondSet()` und `OrdCreate()` eine FOR-Bedingung im NTX-Index und bauen die Ordnung erneut auf. Zwei Satzänderungen bringen einen Satz in die Auswahl und entfernen den anderen. Das Leseprogramm prüft den gespeicherten Ausdruck sowie die verbleibenden Schlüssel und Satznummern.

Mit `--dos` lesen DOS und Plypper auch die frisch erzeugten Dateien des jeweils anderen Systems.

`python3 referenz/programm.py fall241` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
