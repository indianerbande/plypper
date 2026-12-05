# Case 246 · CLIPPER.LIB · Standard output and diagnostics

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test captures `OutStd()` on DOS handle 1 and `OutErr()` on handle 2. A small DOS launcher redirects handle 2 to `STDERR.LOG` while the shell redirects handle 1 to `RUN.LOG`. The comparison checks both streams byte for byte, including spaces between arguments, CRLF supplied by the program, an embedded NUL, and CP437 characters. It also checks the `NIL` return values and the alternate file when `SET CONSOLE OFF` and `SET ALTERNATE ON` are active.

Plypper writes CP437 to redirected streams. In the IDE text panel, `OutStd()` writes to the text grid and `OutErr()` stays on the diagnostic stream.

Run `python3 referenz/programm.py fall246` against the recording. Add `--dos` to rerun the original.
