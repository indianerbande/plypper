# Case 150 · OOP.LIB file picker and drives

[Deutsch](README.de.md)

`NCWindow()` displays a DOS 8.3 file list. The test creates two files with fixed timestamps. It opens the window, accepts a selection with Enter, marks the first file with Insert and selects the second. Three captured regions compare characters and VGA attributes, including the status line for marked files. The DOS comparison covers 262 output lines and 1,040 screen cells. [Test program](CHECK.PRG) · [DOS results](erwartet/RESULT.TXT) · [Window captures](erwartet/WINDOWS.BIN)

| Call | Behavior exercised under DOS |
| --- | --- |
| `NCWindow()`, `MarkFiles()` | Colors, coordinates, read-only window number, sorted files and marks. An application error handler and `ReadModal()` supply the pattern `*.OOP` to select and clear the matching files. |
| `FilesAsBar()`, `Bar2File()`, `PrepName()` | 8.3 columns and separators, spaces, directories, hidden and system files, sizes, dates, times and changes to arguments passed by reference. |
| `NameOf()`, `Upright()` | For CHECK.EXE, `NameOf("lOng")` returns `CHECK.lOn`. `Upright("hELLo")` returns `HELLo` and preserves the input variable. |
| `GetMedia()`, `ForUpdate()` | Drive label format, preserving the active drive and acknowledging the message with Enter. The number of available drives depends on the system. |

A fresh DOS run extracts the OOP module’s public symbols from the Blinker map. A separate test checks that Plypper links each of the 62 names to its runtime implementation. [DOS export list](erwartet/EXPORTS.TXT) · [Export test](../../../tests/test_oop_exports.py)

Run `python3 referenz/programm.py fall150` against the stored results. For a fresh DOS run, configure `OOP_ROOT` as in case 148 and run `python3 referenz/programm.py --dos fall150`. [Reference environment](../fall148/README.md)
