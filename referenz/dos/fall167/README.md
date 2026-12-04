# Case 167 · WCL directory settings with Escape

[Deutsch](README.de.md)

The same unmodified local WCL78.PRG is compiled for both systems. SayDef opens the settings window. GetsDef receives Escape while editing and returns with the original directories. The test compares compiler diagnostics, window name and position, stack depth and all 4,000 bytes of each screen before, during and after the dialog. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [WCL.BIN](erwartet/WCL.BIN)

Run `python3 referenz/programm.py fall167` to compare with the recorded results. Add `--dos` for a fresh comparison. [Build inputs and paths](../../../docs/referenz/dio4cl53.md)
