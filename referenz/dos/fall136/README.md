# Case 136 — Moving windows with the keyboard

[Deutsch](README.de.md)

With Scroll Lock on, the arrow keys move the selected window. `WSETMOVE(.F.)` passes the keys to the program. Explicit `WMOVE()` still works. Calling `WSETMOVE()` queries the setting. Changing it returns the previous setting.

`WSTEP(3,4)` sets the movement to three rows and four columns. The original accepts both `(0,0)` and `(24,79)` in 25×80 mode. A valid call returns the selected window number, including 0 for the base window. Missing, negative or out-of-range arguments return −1. In this example Page Up moves three rows up and eight columns right. Escape restores the position at the start of the current movement session. Press Scroll Lock again to leave movement mode.

The DOSBox-X run sends make and break codes to the emulated keyboard controller so the original `CTUS.OBJ` window driver sees the keys. Plypper receives the same sequence through terminal input. The comparison checks the keys returned by `INKEY()` and the coordinates after each group. Scroll Lock works directly in the IDE and Tk window. Programs running in a terminal that intercepts Scroll Lock can use `KSETSCROLL()` to set the state.

```sh
python3 referenz/programm.py fall136
python3 referenz/programm.py --dos fall136
```
