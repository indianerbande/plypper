# Case 99 — SuperClass core

[Deutsch](README.de.md)

Two instances keep independent field values. Internal methods can modify protected and read-only fields. Disallowed access to those fields returns `"protected"` in the verified profile. The program checks methods with multiple arguments and reference parameters, invoking a base method through a saved `SuperBlock()`, and precedence for the base class inherited last. It also checks renamed and removed members. With `OClone()`, later field assignments are independent and contained arrays remain shared by reference.

The test also covers protected and private methods on the same concrete class, field access across classes, class handles, `SuperBlock()` with and without a fallback value, and the error from a direct `ChyDone()` call. [Abort on a disallowed method call](../fall114/README.md)

```sh
python referenz/programm.py fall99
SUPERCLASS_ROOT=/pfad/zur/installation python referenz/programm.py --dos fall99
```

For the DOS run the installation directory contains `BIN/CLIPPER.EXE`, `ETC/BLINKER.EXE`, the standard Clipper libraries, and `SUPERCLS.LIB` under `LIB`. Without `SUPERCLASS_ROOT`, the runner looks in `referenz/dos/.lokal/superclass`. Use `--emulator` to set the DOSBox-X path. The installation directory is mounted read-only. The portable comparison uses recorded DOS results.
