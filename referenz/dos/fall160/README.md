# Case 160 · REICOM and RCOOP menu comparison

[Deutsch](README.de.md)

The runner compiles the same Clipper program and links it first with REICOM.LIB and then with RCOOP.LIB. It checks REICOM's 44 public symbols against the Blinker map. On the host, it runs the same bytecode with each library profile. [Test program](CHECK.PRG) · [Link script](programm.lnk) · [REICOM exports](erwartet/EXPORTS.TXT)

| Routine | What the test measures |
| --- | --- |
| `MenuColor()` | The return value and the string changed by reference, including the blank that replaces a plus sign in the inverted color. The inputs include a single color pair, omitted color slots, a foreground without a slash, and an empty string. |
| `PopUp()` | Down skips the separator between “One” and “Three”. Enter returns item 3. The test records the adjusted row and column, the padded title, cursor position, color state and screen left behind when restoration is disabled. A second call uses default arguments and restores the original background. |
| `PopUp2()` | The menu starts on its second item. Escape returns 0. The test checks the upward animation's final screen, the shortened color parameter, coordinates and cursor position. With defaults, Enter selects the sole item and the background is restored. |

F2 invokes a key binding while each menu is open. The callback records the highlighted selection, cursor state and calling routine. The **source line passed to the callback differs** between the libraries. REICOM reports `POPUP(128)` and `POPUP2(229)`. RCOOP reports `POPUP(103)` and `POPUP2(204)`. The other 49 output lines agree. All four 80×25 screen snapshots, including character and VGA attribute bytes, are identical. [REICOM output](erwartet/RESULT.TXT) · [RCOOP output](erwartet/RCOOP.TXT) · [Screen snapshots](erwartet/MENUS.BIN)

Run `python3 referenz/programm.py fall160` to check both profiles against their recorded results. For a fresh DOS comparison, set `REICOM_ROOT` and `RCOOP_ROOT` to the respective original installations and add `--dos`. The runner supplies physical scan codes because both menus clear Clipper's typeahead buffer.
