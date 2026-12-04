# Case 148 · OOP.LIB input and the Plischka stock filter

[Deutsch](README.de.md)

The test links the installed OOP library using Plischka’s library order. The resulting DOS map assigns `KEYINPUT`, `EINGABE` and `X2C` to the OOP module. It runs the same five-argument `EINGABE()` call as the stock filter and exercises the constructor directly. The original constructor reads `Self:Value` while it still contains `NIL`. Its call to `ALLTRIM()` raises `BASE/2022` before it opens a window.

The 69 recorded lines cover the following behavior.

- A fresh `KEYINPUT` object has twelve uninitialized fields. A constructor interrupted by `Break(e)` has already assigned its coordinates, heading, message and picture. A second instance retains its own state.
- The error object contains `ALLTRIM`, the subcode 2022 and a one-element argument array containing `NIL`. If the error block returns a replacement string, the call continues and `ALLTRIM(NIL)` returns `NIL`. The test measures this both directly and by inspecting the constructor’s `Original` field.
- A preassigned `Value` makes the constructor return the same object immediately. `OClone()` creates an independently writable instance. The comparison covers caller variables passed by reference for the defaults and string conversion by `X2C()` for eight value types.
- `Hide()` before window creation raises `BASE/1004`. Calling `Read()` without `oSystem` raises `BASE/1003`. With `MakeSystem()` and a returning error block, the test records the GET’s row, column, picture, colors, name and initial buffer. It changes the buffer through the GET’s block, reads the trimmed result and verifies that `Hide()` restores the saved screen.

The PRG supplies its own `ReadModal(aFields)` to inspect the live GET and set its value. This isolates what the shipped OOP methods do before and after the modal editor. In a separate DOSBox-X probe, entering the stock Clipper editor with `CTGR.OBJ` produced CPU interrupt 6. The recorded test verifies the GET interface, window lifecycle and return value. Case 154 exercises the stock GET editor with the Clipper 5.3 `CTUS.OBJ` driver and input through the DOS keyboard controller. [Keyboard comparison](../fall154/README.md)

Run the stored comparison with `python3 referenz/programm.py fall148`. For a fresh DOS comparison, provide the usual Clipper reference environment and set `OOP_ROOT` to the installation containing `LIB/OOP.LIB`, `LIB/CT.LIB`, `LIB/SUPERCLS.LIB`, `LIB/TPC.LIB` and `OBJ/CTGR.OBJ`. Then run `python3 referenz/programm.py --dos fall148`. The reference OOP binary has SHA-256 `61e8ce40fbb08c75007b87ac9616889860e2b8c3d2599a25cffa79ffc978466c`. [Test program](CHECK.PRG) · [Recorded DOS output](erwartet/RESULT.TXT)
