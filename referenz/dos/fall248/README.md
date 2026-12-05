# Case 248 · CLIPPER.LIB · Alert dialog and keyboard selection

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test supplies timed BIOS keystrokes to the CA-Clipper dialog. It checks the default button, forward and backward navigation, Tab, initial-letter selection, Enter, Space, and Esc. It also checks the first four options, option numbers in a mixed array, invalid messages, and the clearing of queued keys when the dialog opens.

Plypper uses a centered text dialog. The comparison checks the result and the restored screen bytes, cursor position, cursor shape, and color setting after the dialog closes.

Run `python3 referenz/programm.py fall248` against the recording. Add `--dos` to rerun the original.
