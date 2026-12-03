# Case 82 — Unmodified Class(y) HERITEST example

[Deutsch](README.de.md)

The runner reads `HERITEST.PRG` and `HTBOX.PRG` from the local Class(y) 2.4b archive `class24b.zip`. A SHA-256 check ensures both compilers receive the unchanged original bytes. Set up CA-Clipper 5.3 Intl., Class(y) 2.4b, and Blinker 6 as in [case 60](../fall60/README.md).

```sh
python3 referenz/classy_beispiel.py --dos-only
python3 referenz/classy_beispiel.py
```

DOSBox-X builds both modules. Five key sequences check exiting with `Esc` and choosing **Self in block**, **Scalar classes**, **Class variables**, or **Class objects**. In the menu runs, `Enter` selects the entry, an arrow key ends `WAIT`, and `Esc` exits the menu. The highlighted entry confirms that the arrow key reached `WAIT`. Before sending that key, Plypper checks the displayed result for the selected test.

In all five sequences, all 2,000 VGA text cells match at program exit, including characters and color attributes. Compiler diagnostics and exit code 0 also match. Diagnostics, status, and screen recordings are written to the displayed run directory. Supply `--archive` to use a different path to the original archive. Frame and clear commands are also covered in [case 86](../fall86/README.md).
