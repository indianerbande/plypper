# REICOM.LIB

[Deutsch](reicom.de.md)

Set `PLYPPER_LIBRARY_PROFILE=reicom` when running a program linked against REICOM. WCL 3.2 and its fax server both name this library in their linker scripts. Including `REICOM.CH` enables the header commands at compile time. The runtime profile is selected separately.

## Exports and differences from RCOOP

Both archived REICOM installations contain the same file (SHA-256 `4d448bd9609ab94c4153183bf771c05dd243a0d7fff3d600c87b8b9c41dc6246`). The OMF object module `REICOM` defines **44 public linker symbols**. Case 160 checks the inventory against a fresh Blinker map on every DOS run. The seven groups in the table are named after their public entry procedures. The linker map truncates long function names to ten characters. [REICOM inventory](../../referenz/dos/fall160/erwartet/EXPORTS.TXT) · [RCOOP inventory](../../referenz/dos/fall158/erwartet/EXPORTS.TXT)

**The libraries share 37 function names.** The seven entry procedures `RCMENU`, `RCPRINT`, `RCSCREEN`, `RCSTRING`, `RCADD`, `RCSYSDB` and `RCDB` appear only in the REICOM inventory and return NIL. RCOOP exports 137 additional names. Use the application's link script to choose the appropriate profile.

| Entry | Public functions | DOS comparison |
| --- | --- | --- |
| RCMENU | PopUp, PopUp2, MenuColor | [Menu selection and colors](../../referenz/dos/fall160/README.md) |
| RCPRINT | CheckPrn | [Printer status](../../referenz/dos/fall161/README.md) |
| RCSCREEN | Flagge, ColorDef, ShadowBox, Eingabe, JaNein, WaitForKey, Taste, ForUpdate, MenuMask, ShowError, Nachfrage | [Dialogs, key bindings and VGA screens](../../referenz/dos/fall161/README.md) |
| RCSTRING | Upright, DelExt, Extension | [Case conversion and reference arguments](../../referenz/dos/fall163/README.md) |
| RCADD | ConvertX2C, Kante, KantenFarbe, LeadingZero, Logical | [Type conversions and screen borders](../../referenz/dos/fall163/README.md) |
| RCSYSDB | SetupVar, SetupArray, SDBUse, SysDBName, SysNTXName, SDBClose, SysDBReorg, CheckSysDB, IndexExpression, Add2SysDB, EditSysDB, WriteAsINI | [Configuration records, editor and INI export](../../referenz/dos/fall162/README.md) |
| RCDB | DBAddFields, DBTransfer | [Schema extension and record transfer](../../referenz/dos/fall162/README.md) |

Both DOS libraries produce identical VGA cells for the same menu program. A callback bound to F2 can distinguish the builds by the reported call site. REICOM reports `POPUP(128)` and `POPUP2(229)`. RCOOP reports `POPUP(103)` and `POPUP2(204)`. Each profile is checked against its own results. [Program and expected results](../../referenz/dos/fall160/README.md)

The `VARIABLE` command uses REICOM's `Add2SysDB()`. The `NEW BARMENU`, `NEW POPUP` and `NEW PROMPT` commands also require class factories such as `Bar()`, `PopupMenu()` and `Prompt()`, which are exported by RCOOP. [Header comparison](../../referenz/dos/fall158/README.md)

After appending a key, DOS and Plypper can use different physical slots on an IDX page. Lookup results and traversal order agree. After `SysDBReorg()` the tested IDX files are also byte-identical. [File comparison](../../referenz/dos/fall162/README.md)

**WCL 3.2 application check.** A separate run executed the unchanged `WCL71.PRG` module with two synthetic shipping lines. The driver supplied five WCL functions for database access, selection and display, and cancelled the selection. The original opened the REICOM `Nachfrage()` dialog and selected the first index entry, physical record 2. All eleven output lines, the active dialog screen and all three generated NTX files were byte-identical between DOS and Plypper.

## Running the comparisons

From the repository root, run all four cases against the saved DOS results.

```sh
python3 referenz/programm.py fall160 fall161 fall162 fall163
```

For a fresh run, configure the [DOS environment](../../referenz/dos/README.md), set `REICOM_ROOT` to an installation containing `LIB/REICOM.LIB`, `LIB/CT.LIB` and `INCLUDE/REICOM.CH`, and add `--dos`. The two-library menu comparison also needs the RCOOP installation. Set `RCOOP_ROOT` if it is in a separate directory. The REICOM build links REICOM, CLIPPER and CT in that order. [Link script](../../referenz/dos/fall160/programm.lnk)
