# Case 230 · CLIPPER.LIB · Fatal RDD registration errors

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

Case 230 attempts to register the already active `DBFNTX`. Cases 232 and 233 supply an unavailable driver and a name longer than eight characters. Each process writes the current driver list before the call. The original terminates with exit status 1. The tests verify the saved list, the exit status and the absence of output from the `RECOVER` branch or the following statement. Plypper reports the corresponding internal error codes 9001, 9002 and 9003 on standard error.

Run `python3 referenz/programm.py fall230 fall232 fall233` to compare with the recordings. Add `--dos` to repeat the original runs.
