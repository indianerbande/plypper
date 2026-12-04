# Case 161 · REICOM screen dialogs and printer warnings

[Deutsch](README.de.md)

The program calls all eleven screen routines, `CheckPrn()` and the public entry procedures `RcScreen()` and `RcPrint()`. Both entry procedures return NIL. The comparison covers 97 output lines and 14 complete 80×25 VGA screens (56,000 bytes of characters and attributes). [Test program](CHECK.PRG) · [Expected output](erwartet/RESULT.TXT) · [VGA screens](erwartet/SCREENS.BIN)

| Area | What the original DOS run verifies |
| --- | --- |
| Drawing | `ColorDef()`, the background and title drawn by `MenuMask()`, the default frame and cursor position of `ShadowBox()`, and the default arguments, erasing and cursor restoration of `Flagge()`. |
| Questions and input | Enter and Escape in `JaNein()` and `Nachfrage()`, including selected values, padded titles and caller-visible defaults. `Eingabe()` applies the picture, trims the result and preserves the original value on Escape. A hotkey inspects the active GET's name, picture and colors. |
| Messages | `WaitForKey()`, `Taste()`, `ForUpdate()` and `ShowError()` respond to queued keys. The snapshot for `ForUpdate()` contains the name of the calling static procedure, shortened to ten characters. The test also checks the background after dismissing a message. |
| Printer | The application's `PrintStat()` supplies status 144 for a ready printer. It also supplies 41 (timeout, transmission and paper flags), 40 (transmission and paper flags) and 32 (paper flag). The three screens identify the warning chosen for each combination. The driver receives port 1 by default and port 2 when requested. A bound key reads the private `Status` memory variable while each warning is visible. The caller's value returns after `CheckPrn()` exits. |

The same driver also ran under DOS with RCOOP.LIB. Both libraries produced the same 14 VGA screens. The original source line reported to a key binding depends on the library. Names and variable arguments below are the strings delivered to the application's code block.

| Caller | REICOM line | RCOOP line | Variable |
| --- | ---: | ---: | --- |
| JANEIN | 182 | 162 | MENUANSWER |
| NACHFRAGE | 412 | 392 | NAUSWAHL |
| EINGABE | 115 | 95 | Uppercase GET name, including any spaces |
| TASTE | 276 | 256 | Empty string |

Run `python3 referenz/programm.py fall161` for the recorded comparison. For a fresh DOS run, set `REICOM_ROOT` to an installation with the original library and add `--dos`. To compile the same probe manually against RCOOP, define `CHECK_RCOOP` at compile time and use the RCOOP link script from case 159. This selects the two RCOOP module entry names. [REICOM link script](programm.lnk) · [RCOOP link script](../fall159/programm.lnk)
