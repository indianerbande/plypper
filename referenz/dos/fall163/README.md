# Case 163 · REICOM strings, conversions and screen borders

[Deutsch](README.de.md)

The program calls the RCMenu, RCString and RCAdd entry procedures, then exercises the public string and conversion functions. It checks the return value alongside changes visible to the caller, including the dynamically scoped `SUFFIX` variable set by `Extension()`. File names cover several dots, a leading dot, a trailing dot, an empty string and NIL. `LeadingZero()` covers a negative number, truncation and a nonpositive width. The test also converts dates with a German date format and distinguishes an empty character result from NIL. [Test program](CHECK.PRG) · [Expected output](erwartet/RESULT.TXT)

For each of the 256 DOS bytes the program passes two copies to `Upright()`. The resulting 512 bytes capture uppercase conversion in the first position and lowercase conversion in the second. Both installed libraries change ASCII letters and preserve every byte above 127. [DOS case table](erwartet/CASEMAP.BIN)

`KantenFarbe()` is tested with white, colored and empty backgrounds. Four screen samples check the shape, highlights and shadows produced by `Kante()` for single or double borders and both shading directions. Seven invalid calls check the original Clipper error operation and number. Further calls install a custom error block that supplies replacement values. The test checks continued evaluation and the resulting reference arguments. Run `python3 referenz/programm.py fall163` against saved results, or add `--dos` for a fresh comparison. [DOS screen regions](erwartet/EDGES.BIN) · [Environment setup](../../../docs/referenz/reicom.md)
