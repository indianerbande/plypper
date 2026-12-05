# Case 224 · EXTEND.LIB · Color pairs and default palettes

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test compares all 14 exports of the `_COLOR` module in CA-Clipper 5.3's `EXTEND.LIB`. A fresh DOS run checks the link map against the [OMF export inventory](../fall219/erwartet/EXPORTS.TXT). Plypper accepts full names such as `ApplyDefault()` and `MenuDefColor()` and the corresponding ten-character linker names.

| Functions | Behavior checked |
| --- | --- |
| `GetClrFore()`, `GetClrBack()` | Split at the first `/` and preserve spaces. |
| `GetClrPair()`, `GetPairLen()`, `GetPairPos()`, `SetClrPair()` | Read and replace comma-separated color pairs. Pair indices and byte positions are one-based. Empty and trailing pairs are preserved. |
| `ApplyDefault()` | Fills in missing foreground or background colors for up to eight pairs. Numeric defaults from 1 through 5 index the system palette. |
| `ButtnDefColor()`, `CheckDefColor()`, `ComboDefColor()`, `ListBDefColor()`, `MenuDefColor()`, `RadGrDefColor()`, `RadItDefColor()` | Fill in each control's default colors. The defaults differ between the startup palette and a custom system palette. |

The test also checks text-screen attribute bytes, intensity and blink, extra system color pairs, and the original DOS argument errors. The functions return color specifications for the controls.

`python3 referenz/programm.py fall224` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
