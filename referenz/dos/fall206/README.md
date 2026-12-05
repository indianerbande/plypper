# Case 206 · BASECLS · Nested menu boxes

[Deutsch](README.de.md) · [BASECLS reference](../../../docs/referenz/basecls.md)

A menu bar opens two nested `BoxMenu` objects linked with `Prompt:SetAction()`. The comparison checks the parent references, `Level`, and `Controller`. `BarMenu:Execute()` returns the selected entry's action block for the caller to evaluate.

The first key sequence selects an entry in the inner box. The second uses Escape to return to the outer box and the shortcut `s` to select its second entry. The third uses Escape to close the box and cancel the menu selection. The down arrow skips the separator to select the second entry. The right arrow opens the adjacent menu box. Six VGA text snapshots compare the initial screen and the screen after each return from `Execute()`.

```sh
python3 referenz/programm.py fall206
python3 referenz/programm.py --dos fall206
```
