# Case 172 · DIO4CL52 · WCL 3.1 directory dialog

[Deutsch](README.de.md)

Compile the unchanged local WCL78.PRG, open its directory settings, and cancel with Escape. Compare stack depth, settings and three VGA screens. The fixture links DIO before the Clipper runtime, as in WCL 3.1, so READ uses DIOGETS. [CHECK.PRG](../fall167/CHECK.PRG) · [DOS](erwartet/RESULT.TXT) · [WCL.BIN](erwartet/WCL.BIN)

Run `python3 referenz/programm.py fall172` to compare with the stored results. Add `--dos` for a fresh reference run. [Environment and original sources](../../../docs/referenz/dio4cl52.md)
