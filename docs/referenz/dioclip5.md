# DIOCLIP5.LIB for WCL 3.0 Fax/Telex

[Deutsch](dioclip5.de.md) · [DIOLIB52.LIB](diolib52.md)

The WCL 3.0 Fax/Telex link script lists `DIOCLIP5.LIB`. The two archives `DIOCLIP5.LIB` and `DIOLIB52.LIB` export the same 143 public symbols in the same 15 modules. Three are internal C symbols. Both archives expose the calculator helper as `ZeroRTrim()`. The SHA-256 of `DIOCLIP5.LIB` is `7549d5ee1fc89e2b5c663fb5fee0a8885b9d95596bd15fa3c4ac4bfa918f42b2`. [DIOCLIP5 inventory](../../referenz/dos/fall179/erwartet/EXPORTS.TXT) · [DIOLIB52 inventory](../../referenz/dos/fall174/erwartet/EXPORTS.TXT)

Plypper provides 61 entry points directly. For the full interface, the compiler links the required modules from the twelve local PRG sources in `WCL30/DIOLIBNG.ORG`. The runtime supplies the C routines. The bytecode records the `dioclip5` profile. Applications that call the browse routines supply `SVFunc()` and `SVAlias()` callbacks.

```sh
python3 -m plypper compile --dioclip5-sources "$DIOLIB52_SOURCES" \
    -I "$DIO4CL53_ROOT/INCLUDE" -o application.ply MAIN.PRG
python3 -m plypper run application.ply
```

The original Fax/Telex link script adds `DIOGETS.OBJ` separately. The probes use the standard GET system of the Clipper 5.3 runtime. `Confirm()` uses the logical GET picture `@! Y`. The tests cover `y`, `n`, Escape and the updated reference argument. The menu probe uses the unchanged `FTSMLOAD.PRG` and captures the screen on dispatch of `FTS11`. Physical fax and telex transport and the separately linked DIOGETS build are outside the measured coverage. [Menu test](../../referenz/dos/fall183/README.md) · [Confirmation and records](../../referenz/dos/fall184/README.md)

## DOS comparisons

| Case | Coverage |
| --- | --- |
| [179](../../referenz/dos/fall179/README.md) | Export inventory, nested windows and nine complete VGA text screens |
| [180](../../referenz/dos/fall180/README.md) | Menu arrays, checksum, Num Lock and cursor restoration |
| [181](../../referenz/dos/fall181/README.md) | All archive modules in the Blinker map, calculator, `ZeroRTrim()`, DBF and `ReadExit()` |
| [182](../../referenz/dos/fall182/README.md) | Insert indicator during and after editing |
| [183](../../referenz/dos/fall183/README.md) | Original Fax/Telex menu tree, first item dispatch and menu exit |
| [184](../../referenz/dos/fall184/README.md) | Yes/no confirmation, bypass for already authorized edits, date and filename format, DBF changes |
| [185](../../referenz/dos/fall185/README.md) | `DIOEdit()`, `DIOHelp()`, `GetChoice()`, DBF browsing and standard GET |
| [186](../../referenz/dos/fall186/README.md) | `S_Header()` with the title disabled, page counters and raw print-to-file bytes |
| [187](../../referenz/dos/fall187/README.md) | Default printer, interactive selection and cancellation, print controls, page header, reset and restoration |

Fresh runs use CA-Clipper 5.3, Blinker and DOSBox-X. For the complete print job, the runner translates the archived print module’s older `PRow()` and `PCol()` opcodes for this runtime. This accounts for the stall in `SetPrint()`. Plypper resolves macro-supplied filenames in `SET INDEX TO` and `SET PRINTER TO`, retains the print position when changing the output file, and emits a form feed and carriage return when moving to an earlier row. [Print test and reference setup](../../referenz/dos/fall187/README.md)

| Variable | Local path |
| --- | --- |
| `DIOCLIP5_LIB` | `WCL31/DIOLIB/SPLITLIB/DIOCLIP5/DIOCLIP5.LIB` |
| `DIOLIB52_SOURCES` | `WCL30/DIOLIBNG.ORG` |
| `FTS30_SOURCE` | `WCL30/FAXTELEX.ORG` containing `FTSMLOAD.PRG` |
| `DIO4CL53_ROOT` | Shared installation containing `INCLUDE/` and support libraries in `LIB/` |
| `DOSBOX_X` | DOSBox-X executable for a fresh comparison |

```sh
python3 referenz/programm.py fall179 fall180 fall182
python3 referenz/programm.py fall181 fall183 fall184 fall185 fall186 fall187
python3 referenz/programm.py --dos fall179 fall180 fall181 fall182 fall183 fall184 fall185 fall186 fall187
```

The first command uses recorded results and requires no original installation.
