# Case 245 · CLIPPER.LIB · Display contexts and palette functions

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test checks nested `DispBegin()` and `DispEnd()` calls, `DispCount()`, and the contents returned by `SaveScreen()` during a display context. The screen buffer remains readable while presentation waits for the outermost `DispEnd()`.

`ColorSelect()` selects defined palette entries, including extra pairs supplied to `SetColor()`. The five standard indices are available in `COLOR.CH`. `IsDefColor()` compares the complete palette with the startup palette. `SetBlink()` changes the interpretation of the high attribute bit between blinking and bright backgrounds. The recorded screen bytes are preserved in both modes. Plypper keeps the current selection for an out-of-range numeric palette index.

Run `python3 referenz/programm.py fall245` against the recording. Add `--dos` to rerun the original.
