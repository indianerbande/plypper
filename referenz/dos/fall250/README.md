# Case 250 · CLIPPER.LIB · Keyboard buffer and NextKey

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The program fills the Clipper keyboard buffer with an ordinary character, Esc, and a CP437 byte. It checks that repeated `NextKey()` calls return the same code and leave `LastKey()` unchanged. The following `Inkey()` consumes the key and updates `LastKey()`.

Additional checks cover `CLEAR TYPEAHEAD`, a zero-length buffer, and key polling with `SET EVENTMASK TO 0`. The local DOS archive exposes `NEXTKEY` in the `TERM` module. [CA-Clipper NextKey reference](https://harbour.github.io/doc/clc53.html#nextkey)

Run `python3 referenz/programm.py fall250` against the recording. Add `--dos` to rerun the original.
