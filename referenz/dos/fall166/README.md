# Case 166 · Linked DIO modules, GET and DBF

[Deutsch](README.de.md)

The program pulls in the whole DIO archive. With a single user it opens a DBF, appends a row, backs up field values in an array, restores them and writes a changed quantity. It enters 2 + 3 in DIOCalc, reads the result from the keyboard queue and opens the indexed row in DIOEdit. A callback records the grid including its frozen column, header and footer separators. The case also exercises GetChoice, a dynamically named browse callback, printer setting validation and a keyboard edit through READ. It compares field layout and records, screen bytes, return types and values. With a fresh DOS build the runner also checks the Blinker symbol map. [CHECK.PRG](CHECK.PRG) · [RESULT.TXT](erwartet/RESULT.TXT) · [FORMS.BIN](erwartet/FORMS.BIN) · [SAMPLE.DBF](erwartet/SAMPLE.DBF)

Run `python3 referenz/programm.py fall166` to compare with the recorded results. Add `--dos` for a fresh comparison. [Build inputs and paths](../../../docs/referenz/dio4cl53.md)
