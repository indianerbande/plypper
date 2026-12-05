# Case 251 · CLIPPER.LIB · Polling BIOS keyboard input

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The DOS runner sends Right and then the letter `q` through the BIOS keyboard buffer on successive timer ticks. Plypper receives the same keys through its terminal input. The program polls with `NextKey()`, reads each key with `Inkey(0)`, and records the pending and last-read codes at each step. The IDE text-panel test runs the same PRG with JSON key messages.

Run `python3 referenz/programm.py fall251` against the recording. Add `--dos` to rerun the original.
