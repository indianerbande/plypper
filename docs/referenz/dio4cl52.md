# DIO4CL52.LIB for WCL 3.1

[Deutsch](dio4cl52.de.md) · [DIO4CL53 for WCL 3.2](dio4cl53.md) · [DIOLIB52 from WCL 3.0](diolib52.md)

The `dio4cl52` profile supports the 158 Clipper entry points in the archive supplied with WCL 3.1. The inventory records 161 public symbols in 17 modules, including three internal C symbols. The tested archive has SHA-256 `0dbf35dd6780d65a2effa68a74debec37f256acd9121b5a8c715b6d8090b1fd5`. [Export inventory](../../referenz/dos/fall168/erwartet/EXPORTS.TXT)

## Build and run

61 entry points work without the original sources. These include the native DIO window, palette and date functions, all five additional exports, `MenuInit()`, `NumOn()` and `NumOff()`. The menu test can be built and run directly.

```sh
python3 -m plypper compile -o menutest.ply referenz/dos/fall169/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=dio4cl52 python3 -m plypper run menutest.ply
```

For the full interface, provide the 14 original PRC modules in `WCL31/DIOLIB/PRG`. The compiler links the required modules into the application. Plypper supplies the four C functions from DIORTNS. The resulting bytecode records its library profile and runs on another Plypper installation without the original DIO files. The application supplies the browse keyboard hooks `SVFunc()` and `SVAlias()`.

```sh
python3 -m plypper compile --dio52-sources "$DIO4CL52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o application.ply MAIN.PRG
python3 -m plypper run application.ply
```

## Windows under DOS

The tests link the original `DIO4CL52.LIB` with the project's **CA-Clipper 5.3 runtime and Blinker** and execute the result in DOSBox-X. The observations below apply to this combination. A separate Clipper 5.2 runtime remains unverified.

| Operation | Observed behavior |
| --- | --- |
| Save the screen | `OpenWin()` saves exactly the window rectangle. An 8-row by 24-column window uses 384 bytes. The 5.3 comparison saves 468 bytes including the shadow. |
| Draw a frame and title | Single and double frames use the specified border color. The title uses `WinTitleColor()`. A borderless window with no title preserves the current cursor position. |
| Restore the cursor | When the window opens, the fifth entry in `W_S<name>` receives the printer row `PRow()` and the sixth entry receives the screen column `Col()`. `CloseWin()` restores the coordinates in those slots. The test sets the printer and screen positions independently. |
| Nest and close windows | The fixtures cover selection by name, closing the active window, reference arguments adjusted at the screen edge, closing before the first open and the error on opening a 26th window. |

[Nine complete DOS screens](../../referenz/dos/fall168/README.md) · [Cursor test](../../referenz/dos/fall169/README.md)

## Five additional exports

| Call | Behavior |
| --- | --- |
| `SubLevel(n,top,left,height,width[,save])` | Creates the menu entries in `M_M<path>` and six settings in `M_P<path>`. Appends `@` to `M_ITEM`. Passing `.F.` sets the save flag, as does any non-NIL argument. |
| `MenuItem(action,label,message[,column])` | Advances the last character of the path and writes the action, label, help message and optional column. Attempting to add an item beyond capacity advances the path before raising `BASE/1133`. |
| `PopLevel()` | Removes the last character of the path. On an empty path it returns NIL and leaves the path empty. |
| `CursorStat()` | Returns `.F.` for a hidden cursor and `.T.` for all four tested visible cursor styles. |
| `CheckID(cRecord)` | Reads bytes 10 through 75 of the DOS string. The high byte is the XOR of all 66 bytes and the low byte is the XOR of alternate bytes starting at byte 10. The result is a signed 16-bit number. The C module reads a fixed field regardless of buffer size. Plypper raises an error for inputs shorter than 75 bytes. |

`MenuInit()` initializes the empty path and both status flags. Case 169 also records the DOS return values of the menu procedures with and without a column argument. [DOS transcript](../../referenz/dos/fall169/erwartet/RESULT.TXT)

## Reproduce the comparisons

Cases 168, 169 and 171 run against the recorded DOS results in a stock checkout. Cases 170, 172 and 173 require local source linking. A fresh DOS run uses the project's reference toolchain and the following paths.

| Variable | Contents |
| --- | --- |
| `DIO4CL52_LIB` | Path to the original `WCL31/DIO4CL52.LIB` |
| `DIO4CL52_SOURCES` | The `WCL31/DIOLIB/PRG` directory |
| `DIO4CL53_ROOT` | Shared reference installation with `INCLUDE/` and REICOM, CT and LLIBCE in `LIB/` |
| `WCL31_SOURCE` | The `WCL31/AGENCY/SOURCE` directory containing `WCL78.PRG` for case 172 |
| `DOSBOX_X` | DOSBox-X executable for `--dos` |

```sh
python3 referenz/programm.py fall168 fall169 fall171
python3 referenz/programm.py fall170 fall172 fall173
python3 referenz/programm.py --dos fall168 fall169 fall170 fall171 fall172 fall173
```

Case 170 checks the Blinker map and exercises the calculator, indexed DBF access, menus and GET editing. Case 171 checks date conversion, version information and palette files. Case 172 opens the unchanged WCL directory dialog and cancels with Escape. Case 173 compares the insert indicator and its screen attributes during an active GET. [Integration](../../referenz/dos/fall170/README.md) · [Dates and palettes](../../referenz/dos/fall171/README.md) · [WCL dialog](../../referenz/dos/fall172/README.md) · [Insert indicator](../../referenz/dos/fall173/README.md)
