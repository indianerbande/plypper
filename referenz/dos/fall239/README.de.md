# Fall 239 · CLIPPER.LIB · CDX-Ordnungen erstellen und pflegen

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test erstellt einen CDX-Tag ab einem vorgegebenen Startsatz mit begrenzter Satzanzahl und gespeicherter FOR-Bedingung. Der folgende Tag verwendet wieder den Standardbereich. Nach dem Umschalten des Custom-Kennzeichens mit `DbOrderInfo()` fügt `OrdKeyAdd()` zwei Einträge für denselben Satz hinzu und `OrdKeyDel()` entfernt einen Eintrag. Das Original berechnet diese Schlüssel im Test aus dem aktuellen Datensatz. Am Ende hängt der Test einen namentlich gewählten Tag aus einer externen Datei an und prüft die sichtbare Indexliste und den Satzzeiger.

`python3 referenz/programm.py fall239` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
