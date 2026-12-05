# DBFMDX.LIB

[English](dbfmdx.md) · [DBF-Dateiformate](../formate.de.md#dbf-indizes-und-memos)

Wähle den Treiber mit `REQUEST DBFMDX` und `USE … VIA "DBFMDX"` oder über `RddSetDefault("DBFMDX")`. Plypper unterstützt Produktionsindizes mit dem Namen der DBF und separate `.MDX`-Dateien. Beim Öffnen der DBF wird der markierte Produktionsindex mit seinen Tags geladen. `SET ORDER TO TAG` wählt einen Tag. `SET INDEX TO` ersetzt bei diesem Treiber die Liste der geöffneten Indexdateien.

```clipper
REQUEST DBFMDX
USE ITEMS VIA "DBFMDX"
SET ORDER TO TAG BYCODE
IF DbSeek("AL")
   ? RecNo(), CODE
ENDIF
```

MDX-Tags können Zeichen-, Zahlen- und Datumsschlüssel, Ausdrücke, `UNIQUE`, `DESCENDING` und `FOR` verwenden. Plypper übernimmt die beobachteten Seek-Regeln des DOS-Treibers. Bei einem absteigenden Zahlentag kann ein ganzzahliger Suchwert als Fehltreffer gelten, während derselbe Wert mit Dezimalstellen gefunden wird. Die DOS-Tests prüfen Trefferstatus und Datensatznummer.

Die Vergleiche decken das Öffnen, Anlegen und Löschen von Tags, Änderungen in geöffneten Indexdateien, `REINDEX`, `PACK` und den Austausch von dBASE-IV-DBT-Memos ab. Wenn eine MDX-Datei beim Ändern der DBF abgehängt war, baut `REINDEX` ihre Tags nach dem erneuten Öffnen wieder auf. Die lokalen Tests prüfen parallele Zugriffe und die Wiederherstellung nach einem unterbrochenen Commit. [Sortierung und Suche](../../referenz/dos/fall211/README.de.md) · [Änderungen und Dateiaustausch](../../referenz/dos/fall212/README.de.md) · [Wiederanlauftest](../../tests/test_database_commit.py)

```sh
python3 referenz/dbfmdx.py
python3 referenz/dbfmdx.py --dos
```

Für den frischen Vergleich verweist `DBFMDX_ROOT` auf die lokale Installation mit `LIB/DBFMDX.LIB` und `LIB/LLIBCE.LIB`. Der Lauf verwendet CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
