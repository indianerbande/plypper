# Case 183 · DIOCLIP5 · Original Fax/Telex menu

[Deutsch](README.de.md)

Loads the unchanged local WCL 3.0 FTSMLOAD.PRG, opens Messages, dispatches the first item, and quits through MenuQuit. The probe supplies a callback at the FTS11 dispatch point to capture the screen and close the menu. It compares four full VGA text screens. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [MENU.BIN](erwartet/MENU.BIN) · [FTSMLOAD.LOG](erwartet/FTSMLOAD.LOG)

`python3 referenz/programm.py fall183` compares against the recorded DOS results. Add `--dos` for a fresh original run. [Setup](../../../docs/referenz/dioclip5.md)
