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
| `CLIPPER.LIB` | Extended `DbOrderInfo()` operations for NTX and CDX, results for NDX and MDX | [Case 234](../../referenz/dos/fall234/README.md) · [Case 235](../../referenz/dos/fall235/README.md) · [Case 236](../../referenz/dos/fall236/README.md) · [Case 237](../../referenz/dos/fall237/README.md) |
| `CLIPPER.LIB` | Order lists, key navigation, index builds, scoped relations and driver selection | [Case 238](../../referenz/dos/fall238/README.md) · [Case 239](../../referenz/dos/fall239/README.md) · [Case 240](../../referenz/dos/fall240/README.md) · [Case 241](../../referenz/dos/fall241/README.md) · [Case 242](../../referenz/dos/fall242/README.md) |
| `CLIPPER.LIB` | Field and memory variable blocks from `VBLOCK` | [Case 243](../../referenz/dos/fall243/README.md) · [Case 244](../../referenz/dos/fall244/README.md) |
| `CLIPPER.LIB` | Display buffering and palette functions from `GT` and `COLOR` | [Case 245](../../referenz/dos/fall245/README.md) |
| `CLIPPER.LIB` | Standard streams, screen and printer output, and `Alert()` | [Case 246](../../referenz/dos/fall246/README.md) · [Case 247](../../referenz/dos/fall247/README.md) · [Case 248](../../referenz/dos/fall248/README.md) |
| `CLIPPER.LIB` | Screen-only output, monitor state, and peeking at pending keys | [Case 249](../../referenz/dos/fall249/README.md) · [Case 250](../../referenz/dos/fall250/README.md) · [Case 251](../../referenz/dos/fall251/README.md) |

`DBRLOCKLIST()` returns individually locked records in the order they were locked. `DBRUNLOCK(n)` releases a single record. `LUPDATE()` reads the DBF header date using 1900 as the base year, as CA-Clipper 5.3 does. `ADIR()` returns the number of matches and fills only existing slots in the supplied arrays. `MAKEDIR()` returns positive DOS error codes.

```sh
python3 referenz/programm.py fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233 fall234 fall235 fall236 fall237 fall238 fall239 fall240 fall241 fall242 fall243 fall244 fall245 fall246 fall247 fall248 fall249 fall250 fall251
python3 referenz/programm.py --dos fall219 fall220 fall221 fall222 fall223 fall224 fall225 fall226 fall227 fall228 fall229 fall230 fall231 fall232 fall233 fall234 fall235 fall236 fall237 fall238 fall239 fall240 fall241 fall242 fall243 fall244 fall245 fall246 fall247 fall248 fall249 fall250 fall251
```

`RddList([nType])` returns the visible drivers in registration order. `RDDSYS.CH` defines `RDT_FULL`, `RDT_TRANSFER` and `RDT_HIDDEN`. The standard startup registers `DBF` and `DBFNTX`. `REQUEST` and text transfer statements can add drivers at startup. [Startup order and filters](../../referenz/dos/fall228/README.md) · [Text transfer](../../referenz/dos/fall231/README.md)

`RddRegister(cName [, nType])` registers an available driver and returns `NIL`. Plypper supplies the built-in driver implementations. Under DOS the relevant driver must be linked. Duplicate or unavailable drivers and names longer than eight characters terminate the program. [Explicit registration](../../referenz/dos/fall229/README.md) · [Fatal errors](../../referenz/dos/fall230/README.md)

`DbOrderInfo()` uses the constants in `ORD.CH`. Support for the extended operations depends on the driver. CDX distinguishes filtered and raw key counts and positions. Both honor the scope. NTX index handles support reads and seeks in Plypper. [CA-Clipper 5.3 reference](https://harbour.github.io/ng/c53g01c/ng2a6f6.html)

All 75 public PRG symbols in the nine examined RDD and order modules of the local `CLIPPER.LIB` map to Plypper functions. The native C driver tables and internal `__DB…` helpers belong to the native runtime ABI. [CA-Clipper function reference](https://harbour.github.io/ng/c53g01c/ng797cd.html)
