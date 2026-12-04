# Case 159 · RCOOP dialogs, error handling and database transfer

[Deutsch](README.de.md)

This program uses the RCOOP profile. Two pop-ups clear Clipper's typeahead buffer. The DOS runner injects Down, Enter and Escape through the emulated keyboard. The host runner supplies the corresponding terminal input. Clipper's own keyboard buffer drives the remaining dialogs. A key callback saves the screen while the dialog is visible. [Test program](CHECK.PRG) · [Expected output](erwartet/RESULT.TXT)

| Comparison | What is checked |
| --- | --- |
| Dialogs | Pop-ups, yes/no and multiple-choice prompts, character input with a picture, cursor position, reference parameters, the active GET and the caller reported to a key binding. VGA bytes include character, color and shadow. [Eight full screens](erwartet/DIALOGS.BIN) · [Screen regions](erwartet/SCREENS.BIN) |
| Printer | The BIOS status is 144 for the default port and ports 0 and 1, and 2 for ports 2 and 3 in the DOS reference environment. The RCOOP printer check returns NIL. |
| Errors | Division by zero returns 0. Sharing and append-lock errors set the flag read by NetErr(). The runner checks the generated log including error arguments, procedure names, line numbers, spacing and end-of-file. It validates the timestamp format and allows the time and date to vary. [DOS error log](erwartet/ERRFILE.LOG) |
| Databases | DBAddFields() creates the extended schema, DBTransfer() copies two records, and NetUse(), NetRLock(), NetFLock(), NetAppend() and NetClose() operate on the result. The runner compares the final DBF structure and records. [DOS table](erwartet/COPIED.DBF) |
| Configuration | The editor toggles a logical value, reports old and new values and saves an edited character value. Three complete screens show the two database progress displays and the active configuration GET. [Database and editor screens](erwartet/DBWORK.BIN) |

Run `python3 referenz/programm.py fall159` for the recorded comparison. Add `--dos` to compile, link and execute with the original library. [Environment setup](../../../docs/referenz/rcoop.md)
