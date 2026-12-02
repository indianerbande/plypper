# Plypper documentation

[Deutsch](README.md)

New to Plypper? Start by compiling and running the [first project](../README.en.md#run-your-first-project). The how-tos use the example programs from this repository and show their actual output, including German labels where the source uses them. The references describe the behavior of the current Plypper toolchain.

| Area | Reference | How-to |
| --- | --- | --- |
| CA-Clipper 5.3 | [Commands](referenz/clipper-befehle.en.md) · [Functions](referenz/clipper-funktionen.en.md) | [Create, index, and export a DBF table](howtos/clipper-dbf.en.md) |
| Clipper Tools 3 | [Tools functions and header commands](referenz/clipper-tools.en.md) | [Format part numbers and text fields](howtos/tools-text.en.md) |
| Flipper 5.0 | [VGA graphics, palette, and input](referenz/flipper.en.md) | [Draw a VGA pattern and exit with Esc](howtos/flipper-vga.en.md) |
| Class(y) 2.4b | [Classes, members, and messages](referenz/classy.en.md) | [Build a counter and a subclass](howtos/classy-zaehler.en.md) |
| SuperClass | [Header commands and runtime functions](referenz/superclass.en.md) | [Build an account with a read-only balance and a bonus subclass](howtos/superclass-konto.en.md) |

## Existing projects

- [Compatibility profiles and known differences](clipper-syntax.en.md)
- [PRG, CLP, and project files, DBF interchange, and compiler diagnostics](formate.en.md)
- [Text display, IDE, and graphics protocol](textbildschirm.en.md)
- [Contributing examples and reference cases](../CONTRIBUTING.en.md)

Square brackets in syntax descriptions mark optional parts. The vertical bar `|` separates alternatives. Names such as `cText`, `nRow`, `lEnabled`, `dDate`, `aValues`, `bBlock`, `oObject`, and `xValue` stand for arguments. `@Variable` passes a variable by reference. Command and function names in PRG files are case-insensitive.

A linked DOS case covers the specific variant shown there. The explanations and examples are written for Plypper. The [DOS reference environment](../referenz/dos/README.en.md) explains how the comparisons are produced.

## Project logo

The official Plypper logo consists of a stepped blue P with a mint-green block and the Plypper wordmark. The original artwork is in this repository. [Plypper logo (PNG)](assets/plypper-logo.png)
