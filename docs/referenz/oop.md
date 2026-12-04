# OOP.LIB

[Deutsch](oop.de.md)

Plischka uses OOP.LIB for the desktop, menus, windows and input dialogs. Its build links the CTGR window driver, followed by Clipper, CT, OOP, SuperClass and TPC. Plypper’s OOP profile exposes all 62 public functions and classes in the installed library. The bundled `OOP.CH` expands the desktop, popup, message and system initialization commands.

```sh
PLYPPER_LIBRARY_PROFILE=oop python3 -m plypper run app.ply
```

In PowerShell, set `$env:PLYPPER_LIBRARY_PROFILE = "oop"` before running the program. With the variable unset, `EINGABE()` opens Plypper’s editable dialog. The value `tpc` selects the TPC library’s dialog and calling convention. [TPC profile](tpc.md)

Plypper draws desktop headings and footers in the first and last row, as in Plischka’s archived `ROHR.EXE`. To reproduce the separately installed `OOP.LIB`, set `PLYPPER_OOP_DESKTOP=installed` as well. In that version, `Desktop:Show()` and `:Refresh()` write from the current cursor position. The DOS reference runner selects this layout automatically. [Desktop comparison](../../referenz/dos/fall152/README.md)

## The warehouse filter

In the original program, choosing **Lager → Ja** calls `Eingabe(Space(10),,10,"Filter setzen","Geben Sie die Nennweite an!")`. On a fresh object, `KeyInput():NewKeyInput(...)` evaluates `ALLTRIM()` on its `Value` field while that field still contains `NIL`. The default error handler reports `BASE/2022` before the operator can enter a filter value. Case 148 calls both the constructor and the function, and captures the error with a Clipper error block. [Test program](../../referenz/dos/fall148/CHECK.PRG) · [Expected DOS results](../../referenz/dos/fall148/erwartet/RESULT.TXT)

A Clipper error block can interrupt construction or supply a replacement value. Case 148 checks the instance fields after each path, two independent instances, cloning, and defaults written back to reference arguments. Calling `:Hide()` before a window exists reports `BASE/1004`. The usual warehouse filter path ends before `:Read()`. After `MakeSystem()`, an application-defined `ReadModal()` checks the GET position, edits the value and lets the test verify screen restoration. [Case 148](../../referenz/dos/fall148/README.md)

`X2C(xValue)` renders values for these dialogs. It preserves leading and trailing spaces in character values, uses the current date format for dates, and returns `"T"` or `"F"` for logical values. For example, `X2C(NIL)` returns `"NIL"`, `X2C({1, 2})` returns `"[...]"`, and `X2C(KeyInput())` returns an empty string. [Input and conversion routines](../../plypper/oop_input.py) · [Expected output](../../referenz/dos/fall148/erwartet/RESULT.TXT)

Case 154 uses the stock GET editor. Typing x, y and Enter with the `!!!!!` picture gives `XY`. Two VGA captures compare the field in the application's colors and the restored screen. [GET editor and driver](../../referenz/dos/fall154/README.md)

Seven application workflows were compared with the archived `ROHR.EXE`. The inventory list, the filter error, saving and cancelling a price change, and creating, deleting and keeping an article produced 50 byte-identical VGA frames. The database copies held the expected records and prices after each run.

## Export inventory

The two installation copies of `OOP.LIB` have SHA-256 `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. Both contain one Intel OMF module called `OOP` with 62 distinct public symbols in its `PUBDEF` records. The same 62 names appear in the Blinker map from case 148. To verify the list on a fresh DOS build, open its `CHECK.MAP` and select the rows under *Overlays* with module `OOP` and `Pubs` equal to 1. The table uses the spellings stored in the library. For example, the source-level name `DelExtension` is exported as `DELEXTENSI`. An object's messages, including `:NewKeyInput()`, are separate from these exports. [DOS link settings](../../referenz/dos/fall148/programm.lnk)

| DOS comparison | Exported names |
| --- | --- |
| [Input and value display](../../referenz/dos/fall148/README.md) | `KEYINPUT`, `EINGABE`, `X2C` |
| [Paths and conversions](../../referenz/dos/fall149/README.md) | `DELPATH`, `DELEXTENSI`, `DELLASTDIR`, `CVT2CHAR`, `CVT2NUM` |
| [File selection and drives](../../referenz/dos/fall150/README.md) | `NCWINDOW`, `BAR2FILE`, `FILESASBAR`, `PREPNAME`, `MARKFILES`, `NAMEOF`, `UPRIGHT`, `GETMEDIA`, `FORUPDATE` |
| [Tables, records and resources](../../referenz/dos/fall151/README.md) | `DATABASE`, `RECORD`, `TBARRAY`, `COLORTYPE`, `SKIPFUNCTI`, `AMAX`, `ATRIM`, `TBCONTROL`, `ADDFIELDS`, `CHANGEFIEL`, `HASFIELD`, `COMPSTRUCT`, `RESOURCE`, `RESOURCEFI` |
| [Menus, windows and dialogs](../../referenz/dos/fall152/README.md) | `BUTTONMENU`, `BUTTON`, `MULTIMENU`, `PROGRESS`, `PROMPT`, `PROMPTMENU`, `DESKTOP`, `WINDOW`, `MESSAGE`, `DECISION`, `JANEIN`, `FENSTER`, `POPUP`, `WAITFORKEY`, `MENUMASK` |
| [System, colors and palette](../../referenz/dos/fall153/README.md) | `MAKESYSTEM`, `SYSTEM`, `SYSTEMSET`, `ISSUPERVIS`, `SETSUPERVI`, `UNSETSUPER`, `SETSVPASSW`, `COLORS`, `SWAPCOLORS`, `BLINKCOLOR`, `MENUCOLORS`, `KANTE`, `KANTENFARB`, `PALETTE`, `RGB2STRING`, `SETCOLREG` |

Each fresh run of case 150 checks the export list against the Blinker map. Where libraries share names, including `UPRIGHT()`, `GETMEDIA()`, `MENUMASK()`, `FORUPDATE()` and `POPUP()`, the OOP profile selects the OOP implementation. The DOS test for `POPUP()` places OOP before CLIPPER in the link order. Placing CLIPPER first selects another provider for that symbol. [Export list](../../referenz/dos/fall150/erwartet/EXPORTS.TXT) · [Linker settings](../../referenz/dos/fall152/programm.lnk)
