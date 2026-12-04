# DIOLIB52.LIB from WCL 3.0

[Deutsch](diolib52.de.md) · [DIO4CL52.LIB from WCL 3.1](dio4cl52.md) · [DIOCLIP5 for Fax/Telex](dioclip5.md)

The `diolib52` profile supports all 140 Clipper entry points of the library named by `LIB diolib52` in the original WCL 3.0 link script. The runtime provides 61 directly. The compiler links the remaining routines from the required modules in a local WCL 3.0 source installation.

## Export comparison with WCL 3.1

| | WCL 3.0 · DIOLIB52 | WCL 3.1 · DIO4CL52 |
| --- | ---: | ---: |
| OMF modules | 15 | 17 |
| Public symbols | 143 | 161 |
| Clipper entry points | 140 | 158 |
| Internal DIODATES C symbols | 3 | 3 |
| Calculator helper | `ZeroRTrim()` | `ZeroTrim()` |

142 public symbols match by module and name. WCL 3.1 adds two DIODIR and 16 DIOGETS entries. In WCL 3.0 the application module `WCL78.PRG` supplies `ValidDir()` and `ErrHand2()`. Its `READ` uses the Clipper runtime's GET system. `ZeroRTrim(@text)` removes trailing zeroes and updates its argument, turning `"100.00"` into `"100."`. The tested archive's SHA-256 is `d96294a0190506294d3048e5199162089f3483618dc187c3a6cb48dd907b9837`. [WCL 3.0 inventory](../../referenz/dos/fall174/erwartet/EXPORTS.TXT) · [WCL 3.1 inventory](../../referenz/dos/fall168/erwartet/EXPORTS.TXT)

## Windows compared with DOS

`OpenWin()` saves exactly the window rectangle, consuming 384 bytes for eight rows by 24 columns. With independently set printer and screen coordinates, slot five of `W_S<name>` contains the printer row `PRow()` and slot six contains the screen column `Col()`. `CloseWin()` restores the coordinates currently in those slots. Nine complete screen captures and the state logs also match WCL 3.1 in the tested scenarios, including nesting, closing named and current windows, clipping, cursor shape and the error on the 26th window. DOS comparisons use the original WCL 3.0 archive with CA-Clipper 5.3 and Blinker under DOSBox-X. A separate Clipper 5.2 runtime has not been tested here. [Window test](../../referenz/dos/fall174/README.md) · [Cursor probe](../../referenz/dos/fall175/README.md)

## Build and verify

For a program using native routines, select the profile at run time. This example runs the window probe from case 174.

```sh
python3 -m plypper compile -o windows.ply referenz/dos/fall164/CHECK.PRG
PLYPPER_LIBRARY_PROFILE=diolib52 python3 -m plypper run windows.ply
```

For the full interface, point `--diolib52-sources` at the twelve required PRG modules in `WCL30/DIOLIBNG.ORG`. The compiler reads the Clipper headers including `INKEY.CH`, links the required modules and stores the profile in the bytecode. Applications using the browse code supply the callbacks `SVFunc()` and `SVAlias()`. The resulting file runs with Plypper alone.

```sh
python3 -m plypper compile --diolib52-sources "$DIOLIB52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o application.ply MAIN.PRG
python3 -m plypper run application.ply
```

| Reference test variable | Local path |
| --- | --- |
| `DIOLIB52_LIB` | `WCL30/DIOLIBNG.ORG/DIOLIB52.LIB` |
| `DIOLIB52_SOURCES` | `WCL30/DIOLIBNG.ORG` |
| `WCL30_SOURCE` | `WCL30/WCLPACK.ORG` containing the original `WCL78.PRG` |
| `DIO4CL53_ROOT` | Shared installation containing `INCLUDE/` and the REICOM, CT and LLIBCE support libraries in `LIB/` |
| `DOSBOX_X` | DOSBox-X executable for a fresh comparison |

```sh
python3 referenz/programm.py fall174 fall175 fall178
python3 referenz/programm.py fall176 fall177
python3 referenz/programm.py --dos fall174 fall175 fall176 fall177 fall178
```

The first command uses recorded DOS results and needs no original installation. Case 176 exercises the full link, calculator, menus and DBF operations. A fresh run also compares the exports with the Blinker map. Case 177 opens the WCL 3.0 directory dialog, exits with Escape and compares three screens. Case 178 records the insert indicator during and after editing. [Source link and calculator](../../referenz/dos/fall176/README.md) · [WCL dialog](../../referenz/dos/fall177/README.md) · [GET indicator](../../referenz/dos/fall178/README.md)
