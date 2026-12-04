# Case 156 · RCOOP screen and menu classes

[Deutsch](README.de.md)

The program links the installed RCOOP library ahead of Clipper, Clipper Tools and SuperClass. Plypper runs the same program in the `rcoop` library profile. The comparison covers all 24 linker names in the SCREEN and MENU modules, including their 11 file-level procedures. [Test program](CHECK.PRG) · [Link settings](programm.lnk)

| Area | DOS comparison |
| --- | --- |
| Colors | `ColorItem` and `ColorSet` use foreground, background and attributes. Text and object setters are tested separately. `ColorPalette` and `RGB` read the 16 registers, apply defaults, change one register and read back its three VGA components. |
| Desktop and windows | The test shows a desktop with a header and footer, wipes it with `:KickDown()` and brings it back with `:KickBack()`. A titled window writes text, scrolls, moves and bounces at the screen edge. Hiding restores the saved background. The DOS `Window:SetPos(1,8)` leaves the output column at 1. |
| Function keys | `FKey` and `FKeys` store seven-character descriptions, bind and remove code blocks, and save and restore the last screen row. The `_FKEYS()` module entry runs a demo, consumes the queued key and exposes its key list through an existing `oTest` memory variable. |
| Buttons and menus | `Button` and `ButtonList` display accelerators, pressed and focused states, and accept a keyboard selection. `Prompt`, `PopUpMenu` and `Bar` handle checkmarks, disabled colors, messages, case conversion, headers, footers, submenu activation, code blocks and Escape. |

The expected data contains 84 output lines and 12 complete 80×25 VGA screens, including character and attribute bytes. The error probes capture Clipper's error codes for uninitialized colors, empty menus, a palette subscript outside the array and a window without a title. [DOS output](erwartet/RESULT.TXT) · [VGA frames](erwartet/SCREENS.BIN)

Run `python3 referenz/programm.py fall156` to compare with the stored results. For a fresh DOS comparison, point `RCOOP_ROOT` at the installation containing the original libraries and headers, then run `python3 referenz/programm.py --dos fall156`.
