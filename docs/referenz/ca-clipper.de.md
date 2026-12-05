# Originale CA-Clipper-5.3-Bibliotheken

[English](ca-clipper.md) · [DOS-Vergleichssuite](../../referenz/dos/README.de.md)

Die folgenden Vergleichsfälle verwenden die mit CA-Clipper 5.3 ausgelieferten Bibliotheken. Das [OMF-Verzeichnis für EXTEND.LIB](../../referenz/dos/fall219/erwartet/EXPORTS.TXT) erfasst die 190 öffentlichen Symbole des geprüften Originals. Dazu gehören interne Einstiege von TBrowse, Report und Label.

| Bibliothek | Neu geprüfter Umfang | Vergleich |
| --- | --- | --- |
| `EXTEND.LIB` | `AMPM()`, `DAYS()`, `ELAPTIME()`, `SECS()`, `TSTRING()`, `LENNUM()`, `MOD()`, `FKLABEL()`, `FKMAX()`, `GETE()`, `RAT()`, `PAD()`, `PADC()`, `PADL()`, `PADR()`, `ISLOWER()`, `ISUPPER()`, `SOUNDEX()`, `HARDCR()`, `MEMOTRAN()`, `MEMOLINE()` und `READKEY()` | [Fall 219](../../referenz/dos/fall219/README.de.md) |
| `CLIPPER.LIB` | `ATAIL()`, `DBTABLEEXT()`, `HEADER()`, `RECSIZE()`, `LUPDATE()`, `DBRLOCKLIST()` und `DBRUNLOCK()` | [Fall 220](../../referenz/dos/fall220/README.de.md) |
| `EXTEND.LIB` und `CLIPPER.LIB` | `ADIR()`, `DEFPATH()`, `MAKEDIR()` und DOS-Pfade in `FCREATE()` und `FOPEN()` | [Fall 221](../../referenz/dos/fall221/README.de.md) |
| `EXTEND.LIB` und `CLIPPER.LIB` | `MLPos()`, `MLCToPos()` und `MPosToLC()` | [Fall 222](../../referenz/dos/fall222/README.de.md) |
| `EXTEND.LIB` | `CurDir()`, `DirChange()`, `DirRemove()`, `DiskChange()`, `DiskName()`, `DiskSpace()`, `IsDisk()`, `MakeDir()` | [Fall 223](../../referenz/dos/fall223/README.de.md) |
| `EXTEND.LIB` | Alle 14 `_COLOR`-Exporte für Farbpaare und Standardpaletten | [Fall 224](../../referenz/dos/fall224/README.de.md) |
| `CLIPPER.LIB` | `DbInfo()`, `DbFieldInfo()`, `DbRecordInfo()` und `FCount()` | [Fall 225](../../referenz/dos/fall225/README.de.md) |
| `CLIPPER.LIB` | `DbRelation()` und `DbRSelect()` | [Fall 226](../../referenz/dos/fall226/README.de.md) |
| `CLIPPER.LIB` | `DbOrderInfo()` für NTX und CDX | [Fall 227](../../referenz/dos/fall227/README.de.md) |

`DBRLOCKLIST()` gibt die einzeln gesperrten Datensätze in der Reihenfolge ihrer Sperrung zurück. `DBRUNLOCK(n)` gibt den einzelnen Datensatz frei. `LUPDATE()` liest das DBF-Kopfdatum wie CA-Clipper 5.3 mit der Jahresbasis 1900. `ADIR()` meldet die Zahl der gefundenen Einträge und füllt nur bereits vorhandene Plätze in den übergebenen Arrays. `MAKEDIR()` gibt positive DOS-Fehlercodes zurück.

```sh
python3 referenz/programm.py fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227
python3 referenz/programm.py --dos fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227
```

Bei den RDDs sind unter anderem `RddList()`, `RddRegister()`, DOS-Dateihandles und weitere `DbOrderInfo()`-Operationen offen. [CA-Clipper-5.3-Referenz](https://harbour.github.io/doc/clc53.html)
