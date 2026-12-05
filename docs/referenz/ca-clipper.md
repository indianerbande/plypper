# Original CA-Clipper 5.3 libraries

[Deutsch](ca-clipper.de.md) · [DOS comparison suite](../../referenz/dos/README.md)

These cases use the libraries supplied with CA-Clipper 5.3. The [EXTEND.LIB OMF inventory](../../referenz/dos/fall219/erwartet/EXPORTS.TXT) lists the 190 public symbols from the tested original, including internal TBrowse, report and label entry points.

| Library | Newly verified functions | Comparison |
| --- | --- | --- |
| `EXTEND.LIB` | `AMPM()`, `DAYS()`, `ELAPTIME()`, `SECS()`, `TSTRING()`, `LENNUM()`, `MOD()`, `FKLABEL()`, `FKMAX()`, `GETE()`, `RAT()`, `PAD()`, `PADC()`, `PADL()`, `PADR()`, `ISLOWER()`, `ISUPPER()`, `SOUNDEX()`, `HARDCR()`, `MEMOTRAN()`, `MEMOLINE()` and `READKEY()` | [Case 219](../../referenz/dos/fall219/README.md) |
| `CLIPPER.LIB` | `ATAIL()`, `DBTABLEEXT()`, `HEADER()`, `RECSIZE()`, `LUPDATE()`, `DBRLOCKLIST()` and `DBRUNLOCK()` | [Case 220](../../referenz/dos/fall220/README.md) |
| `EXTEND.LIB` and `CLIPPER.LIB` | `ADIR()`, `DEFPATH()`, `MAKEDIR()` and DOS paths in `FCREATE()` and `FOPEN()` | [Case 221](../../referenz/dos/fall221/README.md) |
| `EXTEND.LIB` and `CLIPPER.LIB` | `MLPos()`, `MLCToPos()` and `MPosToLC()` | [Case 222](../../referenz/dos/fall222/README.md) |
| `EXTEND.LIB` | `CurDir()`, `DirChange()`, `DirRemove()`, `DiskChange()`, `DiskName()`, `DiskSpace()`, `IsDisk()`, `MakeDir()` | [Case 223](../../referenz/dos/fall223/README.md) |
| `EXTEND.LIB` | All 14 `_COLOR` exports for color pairs and default palettes | [Case 224](../../referenz/dos/fall224/README.md) |

`DBRLOCKLIST()` returns individually locked records in the order they were locked. `DBRUNLOCK(n)` releases a single record. `LUPDATE()` reads the DBF header date using 1900 as the base year, as CA-Clipper 5.3 does. `ADIR()` returns the number of matches and fills only existing slots in the supplied arrays. `MAKEDIR()` returns positive DOS error codes.

```sh
python3 referenz/programm.py fall219 fall220 fall221 fall222 fall223 fall224
python3 referenz/programm.py --dos fall219 fall220 fall221 fall222 fall223 fall224
```

Open areas include further RDD and screen routines in `CLIPPER.LIB`. [CA-Clipper 5.3 reference](https://harbour.github.io/doc/clc53.html)
