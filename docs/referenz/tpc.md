# TPC.LIB

[Deutsch](tpc.de.md)

Plypper implements the 93 exported names of the installed TPC library. To run a program that linked TPC first, select its procedures at startup. This matters for `GET`, `ISDBF`, `FILESELECT`, `EINGABE`, `JANEIN` and `WAITFORKEY`. For example, `GET()` in this library returns `NIL`. The default runtime resolves that name to the Clipper GET class. Procedures defined by the application take precedence in both configurations.

```sh
PLYPPER_LIBRARY_PROFILE=tpc python3 -m plypper run app.ply
```

In PowerShell, set `$env:PLYPPER_LIBRARY_PROFILE = "tpc"` before launching Plypper. The runtime supplies the functions directly. Only rebuilding the original DOS comparison needs the licensed binary files.

| Area | Entry points | DOS comparison |
| --- | --- | --- |
| INI files and memo lines | `PROFILEGET`, `PROFILEPUT`, `MAKEINI`, `LOADINI`, `SAVEINI`, `INIFILE`, `ADDLINE`, `DELLINE`, `CHANGELINE` | [Case 144](../../referenz/dos/fall144/README.md) |
| Transfer packets | `JMB_CRT`, `IS_JMB`, `JMB_TYPE`, `JMB_INFO`, `JMB_ORGSIZ`, `JMB_DATSIZ`, `JMB_BLKNUM`, `JMB_XPECT`, `JMB_HEAD`, `JMB_DATA`, `JMB_CHK`, `JMB_CRC`, `JMB_CHECK` | [Case 144](../../referenz/dos/fall144/README.md) |
| Mail merge and utilities | `TRANSDB`, `UPRIGHT`, `DELEXT`, `EXTENSION`, `CHECKPRN`, `DOSERRNAME` | [Case 144](../../referenz/dos/fall144/README.md) |
| Browsers, DBFs and locks | `BROWSE`, `XBROWSE`, `LETTER1ST`, `SHEET`, `DATEIINFO`, `STRUCTINFO`, `JUMP2`, `SEARCH`, `SEARCHMORE`, `KEYHELP`, `XAPPEND`, `DBSTATUS`, `CLEANUP`, `ADDFIELD`, `NETAPPEND`, `NETFLOCK`, `NETRLOCK`, `NETUSE` | [Case 145](../../referenz/dos/fall145/README.md) |
| Screen, menus, password and font | `FLAGGE`, `COLORDEF`, `SHADOWBOX`, `EINGABE`, `JANEIN`, `WAITFORKEY`, `TASTE`, `FORUPDATE`, `MENUMASK`, `SHOWERROR`, `NACHFRAGE`, `POPUP`, `POPUP2`, `DRAWCHAR`, `ASC2BIGSTR`, `GETPWD`, `SETTPCFONT` | [Case 146](../../referenz/dos/fall146/README.md) |
| Files, directories and selection | `GETFILE`, `LAUFWERKE`, `ISDBF`, `KINDOFFILE`, `PATHVALID`, `PICKFIELD`, `FILESELECT`, `GETMEDIA`, `GETPATHES`, `GETFILES`, `FSELDATACF`, `WHOLEPATH`, `SCANPATH`, `LOOKING4` | [Case 147](../../referenz/dos/fall147/README.md) |

The other 16 names are module entry procedures. A direct call returns `NIL` for each of `FILES`, `NETZWERK`, `RSC`, `RSC2`, `SAA`, `TABEDIT`, `TOOLS`, `TABELLE`, `GET`, `PROFILE`, `SERFUNC`, `DFUTOOL`, `SECURITY`, `DOSERRN`, `BIGLETTR` and `DBTOOL`. [DOS results](../../referenz/dos/fall144/erwartet/RESULT.TXT)

## Reading profiles and transfer packets

`ProfileGet(cSection, cKey, cFile)` looks for the first matching section and key prefixes, ignoring case. Spaces immediately after the equals sign are part of the value. `ProfilePut()` returns `NIL` and leaves the profile intact. `MakeIni()` backs up an existing file to `.SIK`. `SaveIni(cFile, cText)` attempts a rename to `.BAK`, waits for a key and writes the new memo with a DOS end-of-file byte. `IniFile([cExt])` tests for a file named after the running program in the working directory. [Profile and backup comparison](../../referenz/dos/fall144/README.md)

`JMB_Crt(cType, nOriginalSize, cInfo, nBlock, cData)` creates a binary string with a 29-byte header, payload, checksum, CRC and end marker. `IS_JMB()` checks the delimiters and declared length. The DOS implementation of `JMB_CHECK()` returns true even for the damaged packets in case 144. For an integrity check, compare `L2BIN(JMB_CHK(b))` with `L2BIN(CHECKSUM(JMB_DATA(b)))` and `JMB_CRC(b)` with `COM_CRC(JMB_HEAD(b) + JMB_DATA(b))`. Comparing the checksum bytes also handles values with the sign bit set. [Binary packet and corruption examples](../../referenz/dos/fall144/CHECK.PRG)

`TransDB(cText, nRecord [, cFile])` expands placeholders such as `{FELD:NAME}`, `{DATUM:PUNKT}` and `{DATUM:ALPHA}`. It uses the current table and restores the record position, or opens and closes the supplied file. The call sets German dates with a four-digit year. File dialogs return host paths and use the available drives. Printer status reflects Plypper’s virtual printer. [Mail merge comparison](../../referenz/dos/fall144/README.md) · [File dialog comparison](../../referenz/dos/fall147/README.md)
