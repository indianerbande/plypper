# OOP.LIB

[Deutsch](oop.de.md)

Plischka uses OOP.LIB for its desktop, menus, windows and input dialogs. Its DOS build links the CTGR window driver and the Clipper, CT, OOP, SuperClass and TPC libraries in that order. In Plypper, select the OOP profile to reproduce the installed library’s input behavior.

```sh
PLYPPER_LIBRARY_PROFILE=oop python3 -m plypper run app.ply
```

In PowerShell, set `$env:PLYPPER_LIBRARY_PROFILE = "oop"` before running the program. With the variable unset, `EINGABE()` opens Plypper’s editable dialog. The value `tpc` selects the TPC library’s dialog and calling convention. [TPC profile](tpc.md)

## The warehouse filter

In the original program, choosing **Lager → Ja** calls `Eingabe(Space(10),,10,"Filter setzen","Geben Sie die Nennweite an!")`. On a fresh object, `KeyInput():NewKeyInput(...)` evaluates `ALLTRIM()` on its `Value` field while that field still contains `NIL`. The default error handler reports `BASE/2022` before the operator can enter a filter value. Case 148 calls both the constructor and the function, and captures the error with a Clipper error block. [Test program](../../referenz/dos/fall148/CHECK.PRG) · [Expected DOS results](../../referenz/dos/fall148/erwartet/RESULT.TXT)

A Clipper error block can interrupt construction or supply a replacement value. Case 148 checks the instance fields after each path, two independent instances, cloning, and defaults written back to reference arguments. Calling `:Hide()` before a window exists reports `BASE/1004`. The usual warehouse filter path ends before `:Read()`. After `MakeSystem()`, an application-defined `ReadModal()` checks the GET position, edits the value and lets the test verify screen restoration. [Case 148](../../referenz/dos/fall148/README.md)

`X2C(xValue)` renders values for these dialogs. It preserves leading and trailing spaces in character values, uses the current date format for dates, and returns `"T"` or `"F"` for logical values. For example, `X2C(NIL)` returns `"NIL"`, `X2C({1, 2})` returns `"[...]"`, and `X2C(KeyInput())` returns an empty string. [Input and conversion routines](../../plypper/oop_input.py) · [Expected output](../../referenz/dos/fall148/erwartet/RESULT.TXT)

## Export inventory

The two installation copies of `OOP.LIB` have SHA-256 `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. Both contain one Intel OMF module called `OOP` with 62 distinct public symbols in its `PUBDEF` records. The same 62 names appear in the Blinker map from case 148. To verify the list on a fresh DOS build, open its `CHECK.MAP` and select the rows under *Overlays* with module `OOP` and `Pubs` equal to 1. The table uses the spellings stored in the library. For example, the source-level name `DelExtension` is exported as `DELEXTENSI`. An object's messages, including `:NewKeyInput()`, are separate from these exports. [DOS link settings](../../referenz/dos/fall148/programm.lnk)

| Coverage | Exported names |
| --- | --- |
| Direct DOS comparison for the input constructor, the warehouse filter call and value conversion | `KEYINPUT`, `EINGABE`, `X2C` |
| Used in DOS comparisons of Plischka’s menus, warehouse list and item editing | `MAKESYSTEM`, `DESKTOP`, `PROMPTMENU`, `JANEIN`, `DECISION`, `WINDOW` |
| OOP message window and wait function available in the runtime | `MESSAGE`, `WAITFORKEY` |
| Shared names supplied by TPC; an OOP-specific comparison is open | `UPRIGHT`, `GETMEDIA`, `MENUMASK`, `FORUPDATE`, `POPUP` |
| Open · menus, buttons, frames and colors | `BUTTONMENU`, `BUTTON`, `KANTE`, `KANTENFARB`, `COLORS`, `SWAPCOLORS`, `BLINKCOLOR`, `MENUCOLORS`, `MULTIMENU`, `FENSTER`, `PALETTE`, `RGB2STRING`, `SETCOLREG`, `PROGRESS`, `PROMPT` |
| Open · file manager, names and conversions | `NCWINDOW`, `DELLASTDIR`, `BAR2FILE`, `FILESASBAR`, `PREPNAME`, `MARKFILES`, `NAMEOF`, `DELEXTENSI`, `DELPATH`, `CVT2CHAR`, `CVT2NUM` |
| Open · database, record, array and table functions | `DATABASE`, `RECORD`, `TBARRAY`, `COLORTYPE`, `SKIPFUNCTI`, `AMAX`, `ATRIM`, `TBCONTROL`, `ADDFIELDS`, `CHANGEFIEL`, `HASFIELD`, `COMPSTRUCT` |
| Open · resources and system settings | `RESOURCE`, `RESOURCEFI`, `SYSTEM`, `ISSUPERVIS`, `SETSUPERVI`, `UNSETSUPER`, `SETSVPASSW`, `SYSTEMSET` |

The Plischka comparisons exercise particular messages and call sequences. For example, the **Lager** run compares eight screens of 2,000 VGA text cells each, including both highlighted answers to the filter question, navigation through the item list and the exit dialog. Separate runs check saving a price, discarding an edit, and adding or deleting an item on DBF copies. The table leaves untested messages and argument combinations open. [Object methods](../../plypper/oop.py) · [Input comparison](../../referenz/dos/fall148/README.md)
