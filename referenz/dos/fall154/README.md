# Case 154 · OOP.CH and the stock GET editor

[Deutsch](README.de.md)

The program includes `OOP.CH`, initializes the system and creates a desktop, a message and a popup with one item. The DOS build uses the installed original header. Plypper supplies a compatible header. [Test program](CHECK.PRG) · [Plypper header](../../../plypper/include/OOP.CH)

An error handler lets `NewKeyInput()` continue after the documented `ALLTRIM(NIL)` error. The stock GET editor then takes over. DOSBox-X sends make and break codes for **X**, **Y** and **Enter** to the keyboard controller. Plypper receives the same lowercase letters and Enter through terminal input. The `!!!!!` picture gives `XY` in both systems. The comparison covers five output lines and two complete text screens. The first captures the edited field in the application's colors. The second captures the restored background. [DOS output](erwartet/RESULT.TXT) · [VGA captures](erwartet/INPUT.BIN)

This run uses the Clipper 5.3 `CTUS.OBJ` window driver from the Tools reference environment (SHA-256 `e2597e7f3f10c9ea95a6b427190d81c4db6995498e8a4ac6499cb1363022d944`). Continuing into the editor with Plischka’s installed `CTGR.OBJ` produces CPU interrupt 6 under DOSBox-X. Plischka’s normal filter call exits in the constructor. [Input constructor and stock filter](../fall148/README.md)

Run `python3 referenz/programm.py fall154` against the recorded results. For a fresh comparison, point `OOP_ROOT` at the installation containing `INCLUDE/OOP.CH` and the libraries. Set `CT53_WINDOW_DRIVER` if needed and run `python3 referenz/programm.py --dos fall154`.
