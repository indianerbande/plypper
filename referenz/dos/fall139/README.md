# Case 139 · Tools 3 runtime switches, printer and device queries

[Deutsch](README.de.md)

The case compares the output of the PRG with Clipper 5.3 and CT53.LIB. It exercises the individual CSET switches and their positions in the 21-character `CSETALL()` snapshot. It also checks the GET delimiters, print margin, read-only flag, function key assignments through `CT.CH` and memo detection before and after opening a DBF.

The comparison includes both printer files byte for byte. `OUT.PRN` contains translated text followed by all 256 byte values with each setting of `PRINTFILE()`. Its default converts soft LF (138) and soft CR (141) to LF and CR. Passing `.T.` preserves them. `NORMAL.PRN` checks translation through `SET PRINTER ON`, including the margin on blank lines. `SETPXLAT(0, cSaved)` restores a saved 256-byte table. A replacement extending past its end clears the table.

`ERRORCODE(.T.)` reports the last Tools file operation. `ERRORCODE()` reports the last DOS failure and clears the Tools result. The case covers missing files and directories, an existing directory, exhausted searches and a successful copy after a failure. `DOSERROR(n)` maintains a separate unsigned 16-bit value.

Plypper provides one logical parallel port. Direct output to LPT1 goes to the program’s default PRN file. `SET PRINTER TO` selects the destination for ordinary printer output. `PRINTSCR()` captures the text screen, with control-character substitution when `PRINTSCRX()` is installed for LPT1. `TOF()` checks both printer coordinates. `SPOOLACTIV()` reports an inactive DOS PRINT service, and the queue queries return its empty state. There is no physical parallel port or operating-system print queue behind these calls.

CPU and display queries describe the DOS compatibility profile (AT system, model code 252, 486, VGA, numeric coprocessor). `NUMBUFFERS()` reports the reference DOS configuration of 50 buffers. Passing `.T.` to a display query tests the installed adapter. The default tests mode compatibility. IPX and SPX are absent. PPC buffer queries return the invalid-handle result. The four local NetWare identity queries cover the offline workstation. `ISDEBUG()` reflects the active Plypper debugger. `CSETCLIP()` reads numeric options from the startup `CLIPPER` environment. Packed and numeric `SOUND()` calls support hundredths of a second and timer ticks. Interactive terminals use available host audio. Headless runs preserve the duration. The comparison checks the return values. Physical sound and printer hardware are outside this run.

```sh
python3 referenz/programm.py fall139
python3 referenz/programm.py --dos fall139
```

[Tools 3 reference](../../../docs/referenz/clipper-tools.md)
