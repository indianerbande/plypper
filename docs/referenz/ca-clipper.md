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
| `CLIPPER.LIB` | `DbInfo()`, `DbFieldInfo()`, `DbRecordInfo()` and `FCount()` | [Case 225](../../referenz/dos/fall225/README.md) |
| `CLIPPER.LIB` | `DbRelation()` and `DbRSelect()` | [Case 226](../../referenz/dos/fall226/README.md) |
| `CLIPPER.LIB` | `DbOrderInfo()` for NTX and CDX | [Case 227](../../referenz/dos/fall227/README.md) |
| `CLIPPER.LIB` | `RddList()` and `RddRegister()` | [Cases 228–233](../../referenz/dos/fall228/README.md) |

`DBRLOCKLIST()` returns individually locked records in the order they were locked. `DBRUNLOCK(n)` releases a single record. `LUPDATE()` reads the DBF header date using 1900 as the base year, as CA-Clipper 5.3 does. `ADIR()` returns the number of matches and fills only existing slots in the supplied arrays. `MAKEDIR()` returns positive DOS error codes.

```sh
python3 referenz/programm.py fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233
python3 referenz/programm.py --dos fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233
```

`RddList([nType])` returns the visible drivers in registration order. `RDDSYS.CH` defines `RDT_FULL`, `RDT_TRANSFER` and `RDT_HIDDEN`. The standard startup registers `DBF` and `DBFNTX`. `REQUEST` and text transfer statements can add drivers at startup. [Startup order and filters](../../referenz/dos/fall228/README.md) · [Text transfer](../../referenz/dos/fall231/README.md)

`RddRegister(cName [, nType])` registers an available driver and returns `NIL`. Plypper supplies the built-in driver implementations. Under DOS the relevant driver must be linked. Duplicate or unavailable drivers and names longer than eight characters terminate the program. [Explicit registration](../../referenz/dos/fall229/README.md) · [Fatal errors](../../referenz/dos/fall230/README.md)

Open RDD items include DOS file handles and additional `DbOrderInfo()` operations. [CA-Clipper 5.3 reference](https://harbour.github.io/doc/clc53.html)
