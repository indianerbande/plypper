# Fall 234 · CLIPPER.LIB · Indexhandles und Pfade

[English](README.md) · [CA-Clipper-Bibliotheken](../../../docs/referenz/ca-clipper.de.md)

Der Test prüft die Gültigkeitsdauer von `DBOI_FILEHANDLE` beim Abhängen eines Index und beim Schließen des Arbeitsbereichs. NTX stellt einen lesbaren Dateihandle bereit. Bei CDX teilen sich die Tags derselben Datei einen Handle. Lesezugriffe über diesen Handle liefern im geprüften DOS-Treiber Dateiende. Der Test vergleicht auch `DBOI_FULLPATH` für einen strukturellen CDX und für einen CDX in einem Unterverzeichnis. Die Handlenummern werden anhand ihrer Gleichheit verglichen, da sie von den geöffneten Dateien abhängen.

`python3 referenz/programm.py fall234` vergleicht mit der Aufzeichnung. Mit `--dos` läuft das Original erneut.
