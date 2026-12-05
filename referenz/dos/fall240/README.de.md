# Fall 240 · CLIPPER.LIB · CDX-Relationen mit Scope

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

`OrdSetRelation()` sucht den Elternschlüssel in der Kindordnung und setzt beide CDX-Scopes. Der Test besucht Elternsätze mit zwei, einem und keinem zugehörigen Kind sowie das Dateiende. Er prüft die von `OrdScope()` gemeldeten Codeblöcke. Nach dem Löschen der Relation bleiben diese Blöcke nach dem Verhalten des Originals am Kind-Tag gesetzt. Der Test prüft auch `SET RELATION … SCOPED`.

`python3 referenz/programm.py fall240` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
