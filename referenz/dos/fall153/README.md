# Case 153 · OOP system, settings, colors and palette

[Deutsch](README.de.md)

This case uses the installed OOP.LIB, the CTGR window driver and Plischka’s DOS link configuration. It compares 163 output lines, compiler diagnostics and the program exit status. [Test program](CHECK.PRG) · [DOS output](erwartet/RESULT.TXT)

| Area | Behavior covered |
| --- | --- |
| System | `System()` returns an uninitialized instance. `MakeSystem()` creates the public `oSystem` containing colors, palette, menu colors and settings. Calling it again preserves the supervisor flag and the updated password. The comparison exercises enabling and clearing the flag and changing the password with valid and invalid credentials. |
| Settings | The installed library captures 38 SET options. The comparison records every current and saved value, write protection on `SaveField`, the date, cursor and input defaults, the minimum keyboard buffer size and restoring `SET WRAP`. |
| Colors | `Colors():Default()` populates five color slots and `MenuColors():Default()` populates nine. `Save()`, `Set()` and `Restore()` operate on the active screen colors. On DOS, `Invert()` leaves the color specification set to `NIL` and all five fields empty. The test passes missing, single and compound colors to `SwapColors()`, `BlinkColors()` and `KantenFarbe()`. |
| VGA and borders | The test records the sixteen default RGB triples in hex. It changes a register, applies the palette and reads back the VGA channels. The test compares `ColorToN()`, `ColorWin()` and `SAY` attributes for `RG+/RG`, `GB/BR` and `BR/GB`. For `Kante()`, the comparison includes each character and attribute in a single and a double border and across their interior. |

To check the effect on an application, the program opens a Clipper menu. An arrow key selects item 1 or 2 depending on the active WRAP setting. Restoring settings changes the displayed date from `31.01.96` to `01/31/96`. SET options 21 and 22 copy console output to an additional file, including the DOS line break and appending to an existing PRN file. A subsequent `RefreshSets()` reopens the selected file and replaces its previous contents.

The program also checks by-reference defaults and Clipper errors on invalid arguments, on uninitialized objects and when querying supervisor state before `MakeSystem()`. The recorded errors cover the error objects. Screen contents are compared for the two successful drawing operations.

Run `python3 referenz/programm.py fall153` against the recorded output. For a new CA-Clipper run, use `python3 referenz/programm.py --dos fall153` with the OOP reference installation in `OOP_ROOT`. [Reference environment](../fall148/README.md)
