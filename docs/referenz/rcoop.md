# RCOOP.LIB

[Deutsch](rcoop.de.md)

Select the installed RCOOP library's runtime behavior with `PLYPPER_LIBRARY_PROFILE=rcoop`. The two supplied headers, `RCOOP.CH` and `REICOM.CH`, accept the same commands. This example compiles and runs the DBACCESS comparison in a temporary working directory so that its tables and indexes stay together. The test program exits with status 7.

```sh
project=$PWD
work=$(mktemp -d)
python3 -m plypper compile -o "$work/check.ply" referenz/dos/fall155/CHECK.PRG
(cd "$work" && PYTHONPATH="$project" PLYPPER_LIBRARY_PROFILE=rcoop python3 -m plypper run check.ply)
```

The two local installations supplied the same RCOOP.LIB binary (SHA-256 `a31c840b14f8d1f91332216e29b968ef429f6dda440669b1695e28561730b2c3`). It has **174 public symbols in 11 modules**. The inventory records each symbol with its spelling in the library, including the ten-character Clipper names and file entry procedures. Case 158 checks it against a fresh Blinker map when run with DOS. [Export inventory](../../referenz/dos/fall158/erwartet/EXPORTS.TXT)

| Module | Exports | DOS comparison |
| --- | ---: | --- |
| DBACCESS | 24 | [Table and record objects, field descriptions, NTX creation and lookup](../../referenz/dos/fall155/README.md) |
| ALT | 4 | [Legacy DBField and DBRecord classes](../../referenz/dos/fall155/README.md) |
| SCREEN / MENU | 14 / 10 | [Desktop, windows, VGA colors, function keys, buttons and menus](../../referenz/dos/fall156/README.md) |
| SYSTABLE / TREE | 26 / 6 | [Profiles, scripts, system tables and registry trees](../../referenz/dos/fall157/README.md) |
| USER / HELP | 6 / 19 | [Stored users, access levels, login and context help](../../referenz/dos/fall157/README.md) |
| NET / ERROR | 5 / 4 | [Offline network information and event objects](../../referenz/dos/fall158/README.md) · [Error handling and logging](../../referenz/dos/fall159/README.md) |
| PROCS | 56 | [Header commands, conversions, configuration and INI export](../../referenz/dos/fall158/README.md) · [Dialogs, printer status, database transfer and configuration editing](../../referenz/dos/fall159/README.md) |

**Using the profile.** An application can supply its own functions, including the hooks `FindSysTab`, `SelectColor` and `GetPrinter` used when linking the whole library. Selecting the profile also selects RCOOP's meaning for names it shares with other libraries, such as `Window()`, `Popup()` and `ErrorSys()`. Include processing happens at compile time. Profile selection happens at runtime.

**Compatibility details.** The installed `View()` constructor raises `BASE/1133`. Two index setters collide at Clipper's ten-character symbol limit. Case 155 shows how to populate the key block and exchange the resulting DBF and NTX with DOS. The registry reader in case 157 exchanges a DBF, DBT and NTX with 256-byte index keys. The NET measurements were taken without a NetWare server. Printer status was measured on the DOS emulator's parallel ports. These comparisons cover the recorded paths and environments. [DBACCESS details](../../referenz/dos/fall155/README.md) · [Registry details](../../referenz/dos/fall157/README.md)

Run all five comparisons with `python3 referenz/programm.py fall155 fall156 fall157 fall158 fall159`. For a fresh DOS run, configure the [DOS environment](../../referenz/dos/README.md), set `RCOOP_ROOT` to an installation containing `LIB/{RCOOP,CT,SUPERCLS}.LIB` and `INCLUDE/{REICOM,RCOOP}.CH`, then add `--dos` to the command. Original libraries and headers for the DOS build are supplied locally.
