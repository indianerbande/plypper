# Case 158 · RCOOP exports, headers and configuration

[Deutsch](README.de.md)

The link script requests a full Blinker map. The test references all eleven RCOOP modules and supplies three application hooks. The runner compares all 174 public symbols, including the module entry procedures, with an inventory taken from the installed library. The ten-character names in the map are the names used by the DOS linker. [Inventory](erwartet/EXPORTS.TXT) · [Link script](programm.lnk)

The same PRG checks the RCOOP header commands for publishing a variable, setting defaults, defining configuration variables and building bar menus, pop-ups and prompts. It reads the stored options back from the DBX, including the range, default, validation blocks, hidden flag and translated descriptions. It also checks event creation, conversions, reference arguments and the network objects' values on a DOS installation without a NetWare server. The two installed headers have identical contents. [Test program](CHECK.PRG) · [109 expected output lines](erwartet/RESULT.TXT)

The program creates the DBX configuration table and IDX index, rejects a duplicate entry and writes a DOS text INI file. The runner compares the entire INI file, including the line endings and end-of-file byte. Run `python3 referenz/programm.py fall158` to use the saved results, or add `--dos` for a fresh link and execution. [Expected INI file](erwartet/CHECK.INI) · [Environment setup](../../../docs/referenz/rcoop.md)
