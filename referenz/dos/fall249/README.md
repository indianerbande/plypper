# Case 249 · CLIPPER.LIB · Screen-only output and monitor state

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

`DispOut()` writes at the current cursor. `DispOutAt()` first positions the cursor at the requested coordinates. The test compares characters and VGA attributes, including explicit colors, `NIL`, nonprintable value types, and clipping at the right edge. Output still goes to the display with `SET DEVICE TO PRINTER` and `SET CONSOLE OFF`.

The local CA-Clipper library exports `DispOutAt()` from `DBGSHADO`. A nonnumeric coordinate defaults to zero. The cursor advances after output, including when a fifth argument is supplied as `.F.`. The test also checks `IsColor()` in the standard color mode and the previous value returned by `NoSnow()`. Plypper stores the snow suppression setting as terminal state. [CA-Clipper DispOut reference](https://harbour.github.io/ng/c53g01c/ng3d17b.html) · [CA-Clipper IsColor reference](https://harbour.github.io/ng/c53g01c/ng631a4.html)

Run `python3 referenz/programm.py fall249` against the recording. Add `--dos` to rerun the original.
