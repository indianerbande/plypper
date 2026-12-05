# DBFNDX.LIB

[English](dbfndx.md) · [DBF-Dateiformate](../formate.de.md#dbf-indizes-und-memos)

Wähle den Treiber mit `REQUEST DBFNDX` und `USE … VIA "DBFNDX"` oder über `RddSetDefault("DBFNDX")`. Eine Tabelle kann mehrere separate `.NDX`-Dateien öffnen. `SET ORDER TO n` wählt den aktiven Index.

```clipper
REQUEST DBFNDX
USE ITEMS VIA "DBFNDX" INDEX BYCODE
IF DbSeek("AL")
   ? RecNo(), CODE
ENDIF
```

Plypper liest und schreibt NDX-Seiten mit Zeichen-, Zahlen- und Datumsschlüsseln. Zeichenfolgen werden in CP437 gespeichert. NDX speichert numerische Schlüssel als Little-Endian-Gleitkommazahlen und Datumsschlüssel als Julianische Tageszahlen. Die Indizes können Ausdrücke und `UNIQUE` verwenden. `DbSeek()` unterstützt Teil- und Soft-Suche. Für diesen Treiber lehnt CA-Clipper `INDEX … DESCENDING` mit `DBFNDX/0` ab. Plypper meldet denselben Fehler.

Die DOS-Vergleiche decken das Öffnen und Erzeugen von NDX-Dateien, Schlüsseländerungen, Einfügungen, logisches Löschen, `REINDEX`, `PACK` und den DBT-Memoaustausch ab. Plypper hält angehängte NDX-Dateien beim Schreiben zusammen mit der DBF und ihren Memos konsistent. Die Tests unterbrechen einen Commit und prüfen die Wiederherstellung lokal. [Sortierung und Suche](../../referenz/dos/fall209/README.de.md) · [Änderungen und Dateiaustausch](../../referenz/dos/fall210/README.de.md) · [Wiederanlauftest](../../tests/test_database_commit.py)

```sh
python3 referenz/dbfndx.py
python3 referenz/dbfndx.py --dos
```

Für den frischen Vergleich verweist `DBFNDX_ROOT` auf die lokale Installation mit `LIB/DBFNDX.LIB` und `LIB/LLIBCE.LIB`. Der Lauf verwendet CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
