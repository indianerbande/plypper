# DIO4CL53.LIB

[Deutsch](dio4cl53.de.md) · [DIO4CL52 / WCL 3.1](dio4cl52.md)

The DOS library has 156 public symbols in 17 object modules. Clipper can call 153 of them. The other three are C helpers in DIODATES. The inventory preserves the module and the exact linker spelling, including ten-character names such as `WINTEXTCOL`. Case 166 also checks the 144 Clipper-module symbols and the 12 resident C-module symbols in the original Blinker map. [Export inventory](../../referenz/dos/fall164/erwartet/EXPORTS.TXT)

## Choose a build

Plypper provides 53 distinct DIO entry points directly. These cover named windows, monitor and palette access, date and duration conversion, and selected string and version functions. Compile normally and select the DIO profile when running the result. For example, from the repository root on a POSIX shell.

```sh
python3 -m plypper compile -o windows.ply referenz/dos/fall164/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=dio4cl53 python3 -m plypper run windows.ply
```

The complete native modules are DIOWIND, DIODATES and DIODAT2. DIOCOLOR supplies all its entries directly except the interactive `DIOColor()` editor. The other native entries are `ZeroTrim()`, `AddSpace()`, `DIOComp()`, `GetVers()` and `LeadZero()`.

For all 153 entry points, supply the original Clipper sources and headers locally at build time. The compiler reads 15 PRC modules and links the modules needed by calls and `EXTERNAL` declarations into the application. The native window module and date extension complete the library. Application functions take precedence. Declare names used only through macros with `EXTERNAL` so they are available at runtime. The resulting bytecode records the DIO profile and can run on another Plypper installation without the PRCs, headers or DOS library.

```sh
python3 -m plypper compile --dio-sources "$DIO4CL53_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o application.ply MAIN.PRG
python3 -m plypper run application.ply
```

Applications supply their own `SwitchColor()` for titled frames and `SVFunc()` and `SVAlias()` for the browse keyboard hooks. The DOS fixtures for DIO in isolation link DIO before REICOM, CLIPPER and CT. This order matters for overlapping symbols such as `BACKGROUND`. The WCL fixture preserves the application's library order.

## OpenWin and CloseWin

```clipper
OpenWin(cName, nTop, nLeft, nHeight, nWidth, cType, cTitle, cBorder, cText)
SlctWin(cName)
CloseWin(cName)
```

The last four arguments to `OpenWin()` are optional. The default frame is single (`"S"`). Use `"D"` for a double frame and `"N"` for an unframed window. Coordinates are zero-based. The frame fits within row 22 and column 79. Its shadow extends one row down and two columns right, clipped to the display. DIO updates the public variables `W_NR`, `W_WINDOW`, `RDISP` and `CDISP`. When passed by reference, height and width become inclusive offsets and the caller receives the adjusted origin.

`CloseWin()` defaults to the current window and restores its saved screen region, cursor position, cursor style and colors. All three window calls return numeric zero on success. A close before the first open raises `BASE/1003` for `W_NR`. Opening a 26th window raises `BASE/1133` after incrementing the window count. [Window test and screen captures](../../referenz/dos/fall164/README.md)

## Reproduce the comparisons

Cases 164 and 165 run against the recorded DOS results with a stock checkout. Cases 166 and 167 need the local DIO source build. Case 167 also needs the unchanged WCL application module. Set the following variables to the corresponding local paths.

| Variable | Contents |
| --- | --- |
| `DIO4CL53_ROOT` | Installation with `INCLUDE/` and DOS libraries `LIB/{DIO4CL53,REICOM,CT,LLIBCE}.LIB` |
| `DIO4CL53_SOURCES` | Directory containing `DIORTNS.PRC` and the other original PRCs |
| `WCL32_SOURCE` | Directory containing `WCL78.PRG` |
| `DOSBOX_X` | DOSBox-X executable for a fresh run with the local Clipper and Blinker installation |

```sh
python3 referenz/programm.py fall164 fall165
python3 referenz/programm.py fall166 fall167
python3 referenz/programm.py --dos fall164 fall165 fall166 fall167
```

The comparisons cover nine full window screens, date boundaries and palette files, a DBF round trip through DIO memory variables, a menu choice, calculator input, an indexed DIOEdit grid with a browse callback, printer settings, GET editing, and three full WCL screens. The export checks establish link coverage. The interactive tests exercise the listed paths. Multi-user lock contention and physical printer output are outside these cases. [Date and palette test](../../referenz/dos/fall165/README.md) · [DIO integration test](../../referenz/dos/fall166/README.md) · [WCL dialog test](../../referenz/dos/fall167/README.md)
