# Case 82 — Unmodified Class(y) HERITEST example

[Deutsch](README.md)

The runner reads `HERITEST.PRG` and `HTBOX.PRG` from the local Class(y) 2.4b archive `class24b.zip`. A SHA-256 check ensures both compilers receive the unchanged original bytes. Set up CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 as in [case 60](../fall60/README.en.md).

```sh
python3 referenz/classy_beispiel.py --dos-only
python3 referenz/classy_beispiel.py
```

DOSBox-X builds both modules. Two key sequences check exiting directly with `Esc` and choosing **Self in block**. In the second run, `Enter` selects the menu item, an arrow key ends `WAIT`, and `Esc` exits the menu when it reappears. The highlight on **Self in block** confirms that the arrow key reached `WAIT`. Plypper also checks the output `self:top = 2` before sending the key to `WAIT`.

In both sequences, all 2,000 VGA text cells match at program exit, including characters and color attributes. Compiler diagnostics and exit code 0 also match. Diagnostics, status, and screen recordings are written to the displayed run directory. Supply `--archive` to use a different path to the original archive. Frame and clear commands are also covered in [case 86](../fall86/README.en.md).
