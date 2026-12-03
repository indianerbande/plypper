# Case 125 · Flipper 5.0

[Deutsch](README.de.md)

The probe runs the same Clipper source with the original library and Plypper. It compares BIOS modes, resolutions, representative pixels, XOR, all 11 line and fill patterns, viewport coordinates and restoration, picture copies, chart data, and automatic scale bounds. It also checks that `PLOT()` opens graphics and that the run ends in text mode.

```sh
python3 referenz/programm.py fall125
```

For a fresh DOS comparison, point `FLIPPER_ROOT` to the directory containing the original `FLIP5.LIB` and `CLIP50.LIB`. Point `FLIPPER_CLIPPER_ROOT` to a Clipper toolchain with `BIN/CLIPPER.EXE`, `ETC/BLINKER.EXE`, and the Clipper and C runtime libraries in `LIB`. The reference was recorded with CA-Clipper 5.3, Blinker, and DOSBox-X's `svga_s3` machine.

```sh
python3 referenz/programm.py --dos fall125
```

The test compares `RESULT.TXT` byte for byte and checks compiler diagnostics and the process status. [Probe](CHECK.PRG) · [Recorded results](erwartet/RESULT.TXT) · [Flipper reference](../../../docs/referenz/flipper.md)
