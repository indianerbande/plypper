# Case 152 · OOP menus, windows and dialogs

[Deutsch](README.de.md)

The test runs in the explicit OOP profile. The DOS linker searches `OOP.LIB` before `CLIPPER.LIB` so that `Popup()` resolves to the OOP export. It creates a prompt menu internally and returns `NIL`. Reversing the link order selects the Clipper `_MENU` module, whose function returns an object. [Linker settings](programm.lnk)

The 90 output lines cover object state, return values, by-reference defaults, and errors when methods are called before initialization. Keyboard input exercises the arrow keys, a disabled prompt that rejects Enter, hotkey navigation followed by Enter, and Escape. On a PromptMenu, `Vertical=.T.` arranges prompts horizontally. [Test program](CHECK.PRG) · [DOS output](erwartet/RESULT.TXT)

The screen fixture contains 17 successive VGA text screens. Each consists of 2,000 characters with one color attribute per character. It covers the desktop, a window, released and pressed buttons, ButtonMenu, Prompt, PromptMenu, MultiMenu, Message and the progress display, as well as the `Fenster()` and `MenuMask()` wrappers. In the installed OOP.LIB, `Desktop:Show()` and `:Refresh()` start writing at the current cursor position. Further output overwrites the last cell once it reaches the bottom-right corner. [DOS screens](erwartet/SCREENS.BIN)

The archived Plischka executable `ROHR.EXE` uses different cursor positioning calls in these two methods. It draws its heading in the first row and its footer in the last. Plypper uses this layout for applications. The reference runner sets `PLYPPER_OOP_DESKTOP=installed` to compare with the separately installed library.

Run `python3 referenz/programm.py fall152` to check the stored result. For a fresh DOS comparison, point `OOP_ROOT` at the installation containing `LIB/OOP.LIB` and `OBJ/CTGR.OBJ`, then run `python3 referenz/programm.py --dos fall152`. [Reference environment](../fall148/README.md)
