# BASECLS.LIB

[Deutsch](basecls.de.md) · [SuperClass](superclass.md)

The archived `BASECLS.LIB` exports 709 public symbols and shares 619 with `SUPERCLS.LIB`. Six shared modules are identical byte for byte. The BASECLS `MAKER` module supplies the internal `BASECLASSD` entry. The SuperClass header uses `NEWCLASSDE` for application classes. [Export inventory](../../referenz/dos/fall188/erwartet/EXPORTS.TXT) · [90 additional exports](../../referenz/dos/fall188/erwartet/ADDED.TXT)

## ClipCom 4 usage

The archived link script lists both libraries. The archived `CC4.OBJ` references `NEWCLASSDE` and other SuperClass functions. Its OMF references contain zero additional BASECLS exports. Two fresh DOS links with Blinker resolve the same public symbols with and without BASECLS, including `NEWCLASSDE` in `MAKER`. The available Clipper, CT, TPC, LLIBCE and SuperClass libraries plus `CTGR.OBJ` supply the link dependencies. [CC4.OBJ references](../../referenz/dos/fall188/erwartet/CLIPCOM.TXT)

## Implemented entry points

Select `PLYPPER_LIBRARY_PROFILE=basecls` at run time. The objects use the SuperClass core. Application classes can inherit from them. Case 190 inherits from `Pt()` and calls the parent implementation using `SuperBlock()`.

| Entry points | Behavior and comparison |
| --- | --- |
| `Pt()`, `ListItem()` | Initialization, protected coordinates, movement, inheritance and cloning, and list item value and links. [Case 188](../../referenz/dos/fall188/README.md) |
| `SList()`, `DList()`, `Stack()`, `Queue()` | Navigation, insertion, deletion, LIFO and FIFO, initial values and empty collections. `DList:Skip()` returns the number of steps actually moved. [Case 189](../../referenz/dos/fall189/README.md) |
| `Dictionary()` | Stores key/value pairs in 31 hash buckets by default. `Eval(bBlock)` passes each pair as an array. [Case 189](../../referenz/dos/fall189/README.md) |
| `Color()`, `ColorNew()`, `AsArray()` | Reads, edits and installs palettes. `AsArray()` splits on commas and retains empty elements. [Case 191](../../referenz/dos/fall191/README.md) |
| `SystemSett()`, `SetNew()` | Captures 35 SET options with `GetSetup()` and restores them with `RestoreSetup()`. `SetNew()` captures the current settings directly. [Case 192](../../referenz/dos/fall192/README.md) |
| `Image()` | Captures and restores a screen rectangle. The probe checks movement limits, centering and three complete text screens. [Case 193](../../referenz/dos/fall193/README.md) |
| `Page()`, `P_AtSay()`, `P_Box()`, `P_GetWind()` | Text pages, borders, copied regions and print files. The three buffer routines write to a reference argument. [Case 194](../../referenz/dos/fall194/README.md) |
| `ColorSpec()`, `MenuBase()`, `BarMenu()`, `BoxMenu()`, `Prompt()`, `MenuLine()` | Menu bar, menu box, colors, separators and screen restoration. Includes the constructor functions and `Upper2Alt()`. [Case 195](../../referenz/dos/fall195/README.md) · [Case 204](../../referenz/dos/fall204/README.md) · [Case 206](../../referenz/dos/fall206/README.md) |
| `MenuTo()`, `PopMenu()`, `MenuPrompt()` | Keyboard selection, availability, cancellation with Escape, and the selected index. `GetBlock(n)` returns the action block for the caller to evaluate. [Case 196](../../referenz/dos/fall196/README.md) · [Case 205](../../referenz/dos/fall205/README.md) |
| `Mou*()`, `Mou_*()`, `ChyDale_Mo()` | Driver startup, visibility, mouse coordinates, reference arguments and event status. The Plypper text window supplies pointer events to the driver. [Cases 197](../../referenz/dos/fall197/README.md), [198](../../referenz/dos/fall198/README.md) and [201](../../referenz/dos/fall201/README.md) · [Case 207](../../referenz/dos/fall207/README.md) |
| `Dbf()`, `DbfScope()`, `Fld()`, `FldVirt()`, `FldDict()`, `Index()`, `ORelation()` | Work areas, field objects, virtual expressions, NTX indexes, scopes, locks and relations. [Cases 199](../../referenz/dos/fall199/README.md), [200](../../referenz/dos/fall200/README.md) and [203](../../referenz/dos/fall203/README.md) · [Case 208](../../referenz/dos/fall208/README.md) |
| `BaseClassD()` | The internal class maker reproduces the original error for application classes and missing class keys. Application classes use `NewClassDef()`. [Case 202](../../referenz/dos/fall202/README.md) |

The profile recognizes all 90 additional export names. The comparison cases cover the behaviors listed above. Case 206 compares nested menu boxes, Escape navigation, shortcuts, and screen restoration. Case 207 checks clicks through the emulated DOS mouse driver. Case 208 checks locking, concurrent writes, and visibility of committed DBF changes in two sessions.

The archived `Dbf():Init()` tries to walk the index list when it opens the table. The comparison cases assign `aIndex := {}` to a new object for successful opens. They also check the original errors on close, in `LockRecord()`, and with invalid relation objects.

## Repeat the comparisons

```sh
python3 referenz/programm.py fall188 fall189 fall190 fall191 fall192 fall193 fall194 fall195 fall196 fall197 fall198 fall199 fall200 fall201 fall202 fall203 fall204 fall205 fall206
python3 referenz/programm.py --dos fall188 fall189 fall190 fall191 fall192 fall193 fall194 fall195 fall196 fall197 fall198 fall199 fall200 fall201 fall202 fall203 fall204 fall205 fall206
python3 referenz/basecls.py --dos
python3 referenz/basecls_runtime.py
python3 referenz/basecls_runtime.py --dos
```

The first command uses recorded DOS results. For fresh DOS runs, set `BASECLS_ROOT` to the local installation containing `LIB/BASECLS.LIB`, `LIB/SUPERCLS.LIB` and the support libraries. The ClipCom link also uses `OBJ/CTGR.OBJ` and `CLIPCOM4_ROOT` containing archived `CC4.OBJ`. The reference runs use CA-Clipper 5.3, Blinker and DOSBox-X. [DOS setup](../../referenz/dos/README.md)
