# Plypper documentation

[Deutsch](README.de.md)

New to Plypper? Start by compiling and running the [first project](../README.md#run-your-first-project). The how-tos use the example programs from this repository and show their actual output, including German labels where the source uses them. The references describe the behavior of the current Plypper toolchain.

| Area | Reference | How-to |
| --- | --- | --- |
| CA-Clipper 5.3 | [Commands](referenz/clipper-befehle.md) · [Functions](referenz/clipper-funktionen.md) | [Create, index, and export a DBF table](howtos/clipper-dbf.md) |
| Clipper Tools 3 | [Tools functions and header commands](referenz/clipper-tools.md) | [Format part numbers and text fields](howtos/tools-text.md) |
| TPC.LIB | [Runtime profile and functions](referenz/tpc.md) | [Read an INI file and check a transfer packet](../referenz/dos/fall144/README.md) |
| OOP.LIB | [OOP profile and 62 exports](referenz/oop.md) | [Check input in the Plischka inventory filter](../referenz/dos/fall148/README.md) |
| RCOOP.LIB | [RCOOP profile and 174 exports](referenz/rcoop.md) | [Exchange a DBF and NTX index with DOS](../referenz/dos/fall155/README.md) |
| REICOM.LIB | [REICOM profile and 44 exports](referenz/reicom.md) | [Compare PopUp with both DOS libraries](../referenz/dos/fall160/README.md) |
| DIO4CL53.LIB | [DIO profile and 153 entry points](referenz/dio4cl53.md) | [Compare named windows with DOS](../referenz/dos/fall164/README.md) |
| DIO4CL52.LIB | [DIO profile and 158 entry points](referenz/dio4cl52.md) | [Compare named windows with DOS](../referenz/dos/fall168/README.md) |
| DIOLIB52.LIB (WCL 3.0) | [DIO profile and 140 entry points](referenz/diolib52.md) | [Compare named windows with DOS](../referenz/dos/fall174/README.md) |
| DIOCLIP5.LIB (Fax/Telex) | [DIO profile and 140 entry points](referenz/dioclip5.md) | [Compare the Fax/Telex menu with DOS](../referenz/dos/fall183/README.md) |
| Flipper 5.0 | [VGA graphics, palette, and input](referenz/flipper.md) | [Draw a VGA pattern and exit with Esc](howtos/flipper-vga.md) |
| Class(y) 2.4b | [Classes, members, and messages](referenz/classy.md) | [Build a counter and a subclass](howtos/classy-zaehler.md) |
| SuperClass | [Header commands and runtime functions](referenz/superclass.md) | [Build an account with a read-only balance and a bonus subclass](howtos/superclass-konto.md) |
| BASECLS.LIB | [Classes and compatibility coverage](referenz/basecls.md) | [Compare points and containers with DOS](../referenz/dos/fall188/README.md) |
| DBFNDX.LIB | [Driver and compatibility coverage](referenz/dbfndx.md) | [DOS comparison](../referenz/dos/fall209/README.md) |
| DBFMDX.LIB | [Driver and compatibility coverage](referenz/dbfmdx.md) | [DOS comparison](../referenz/dos/fall211/README.md) |
| DBFMEMO.LIB | [Driver and compatibility coverage](referenz/dbfmemo.md) | [DOS comparison](../referenz/dos/fall213/README.md) |
| DBFBLOB.LIB | [BLOB functions and file exchange](referenz/dbfblob.md) | [DOS comparison](../referenz/dos/fall215/README.md) |
| DBXSTORE.LIB | [DBX files and compatibility coverage](referenz/dbxstore.md) | [DOS comparison](../referenz/dos/fall217/README.md) |
| CLIPPER.LIB / EXTEND.LIB | [Library functions and DOS coverage](referenz/ca-clipper.md) | [DOS comparison](../referenz/dos/fall219/README.md) |

## Existing projects

- [Compatibility profiles and known differences](clipper-syntax.md)
- [PRG, CLP, and project files, DBF interchange, and compiler diagnostics](formate.md)
- [Text display, IDE, and graphics protocol](textbildschirm.md)
- [Contributing examples and reference cases](../CONTRIBUTING.md)

Square brackets in syntax descriptions mark optional parts. The vertical bar `|` separates alternatives. Names such as `cText`, `nRow`, `lEnabled`, `dDate`, `aValues`, `bBlock`, `oObject`, and `xValue` stand for arguments. `@Variable` passes a variable by reference. Command and function names in PRG files are case-insensitive.

A linked DOS case covers the specific variant shown there. The explanations and examples are written for Plypper. The [DOS reference environment](../referenz/dos/README.md) explains how the comparisons are produced.

## Project logo

The official Plypper logo consists of a stepped blue P with a mint-green block and the Plypper wordmark. The original artwork is in this repository. [Plypper logo (PNG)](assets/plypper-logo.png)
