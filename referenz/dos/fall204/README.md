# Case 204 · BASECLS · BarMenu Alt shortcuts

[Deutsch](README.de.md)

Checks how `Execute()` returns an action block and how `AutoExecute()` evaluates the block and exits after Escape. The DOS runner injects the Alt shortcuts after startup because `Execute()` clears typeahead. Two complete VGA text screens are compared. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [SCREEN.BIN](erwartet/SCREEN.BIN)

`python3 referenz/programm.py fall204` uses recorded results. Add `--dos` to run the original again. [Setup](../../../docs/referenz/basecls.md)
