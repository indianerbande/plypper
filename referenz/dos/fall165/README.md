# Case 165 · Date conversion and monitor palettes

[Deutsch](README.de.md)

Six timestamps cover the 1900 epoch, leap days and the end of 2099. The program also checks two-digit years, invalid dates, fixed-width durations and overflow. It creates default and user CVGA palette files, then checks which values are visible through the individual slots and color groups. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT)

Run `python3 referenz/programm.py fall165` to compare with the recorded results. Add `--dos` for a fresh comparison. [Build inputs and paths](../../../docs/referenz/dio4cl53.md)
