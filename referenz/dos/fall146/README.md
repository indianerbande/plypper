# Case 146 · TPC dialogs, block letters and fonts

[Deutsch](README.de.md)

The same Clipper program exercises the installed TPC.LIB and Plypper’s TPC profile. The reference contains 311 result lines. A Clipper `SETKEY()` callback samples screen characters and attributes while dialogs are active. The test also checks the restored screen, cursor, function results and font data.

| Functions | Behavior checked |
| --- | --- |
| `COLORDEF`, `MENUMASK`, `FLAGGE`, `SHADOWBOX` | Color slots, centered title, clear character, temporary and permanent messages, custom frame and shadow attribute |
| `EINGABE`, `JANEIN`, `NACHFRAGE`, `GETPWD` | Uppercase input picture, default and cancelled selections, hotkeys, trimmed results and a ten-character password field. The screen sample stays blank after two typed password characters. |
| `WAITFORKEY`, `TASTE`, `FORUPDATE`, `SHOWERROR` | Key handling, return types, the caller name in the notice and a marked region near the bottom of the screen |
| `POPUP`, `POPUP2` | Selection, cancellation, both animation directions, optional restoration and the retained menu’s text and colors |
| `ASC2BIGSTR`, `DRAWCHAR` | All 256 CP437 input bytes, character spacing, omitted coordinates, empty text, clipping and final cursor position |
| `SETTPCFONT` | Missing font and loading the program’s `.FNT` file into bank 2 |

`ASC2BIGSTR(c)` returns three strings of four cells each. The installed font defines the digits, uppercase A through I, space, underscore and CP437 byte 250. Other bytes produce an outlined box. The first byte decides the glyph. `DRAWCHAR(nRow,nCol,cText[,nSpacing])` leaves the intervening cells intact. Spacing defaults to one cell.

The case links TPC.LIB with the Clipper terminal, CT and SuperClass. Loading the optional `CTGR.OBJ` driver caused the DOSBox-X reference program to stop inside the GET editor. The GET comparison therefore uses the standard terminal. It clears to spaces. [Case 144 with CTGR](../fall144/README.md) compares the dotted background and the monochrome palette in video mode 7. The title has attribute 112 and the interior has attribute 15.

Run the recorded comparison with `python3 referenz/programm.py fall146`. To compile and run the DOS original, set `TPC_ROOT` to the installed TPC toolchain and add `--dos`.

[TPC.LIB reference](../../../docs/referenz/tpc.md)
