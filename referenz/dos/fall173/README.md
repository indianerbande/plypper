# Case 173 · DIO4CL52 · GET insert indicator

[Deutsch](README.de.md)

A VALID callback records the active GET and a marked region in row zero. The test compares characters and color attributes with the scoreboard disabled, enabled in overwrite mode and enabled in insert mode. It also checks the edited field after each READ. [CHECK.PRG](../fall173/CHECK.PRG) · [DOS](erwartet/RESULT.TXT) · [SCORE.BIN](erwartet/SCORE.BIN)

Run `python3 referenz/programm.py fall173` to compare with the stored results. Add `--dos` for a fresh reference run. [Environment and original sources](../../../docs/referenz/dio4cl52.md)
