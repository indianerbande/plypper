# Case 194 · BASECLS · Text pages and copied regions

[Deutsch](README.de.md)

The probe writes and formats a text page with `Page()`, tracks the cursor, copies a region, and edits borders and fills. It writes two pages to a file. The second page ends with a form feed. It also calls `P_AtSay()`, `P_Box()` and `P_GetWind()` directly with writable string arguments. [Probe](CHECK.PRG) · [Result](erwartet/RESULT.TXT) · [Print file](erwartet/PAGE.TXT)

`python3 referenz/programm.py fall194` uses recorded results. Add `--dos` to run the original library again. [Setup](../../../docs/referenz/basecls.md)
