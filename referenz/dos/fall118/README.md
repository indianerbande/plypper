# Case 118 — Class(y) alternate construction and delegation

[Deutsch](README.de.md)

An alternate constructor creates an object with a delegate. The delegate reads its delegator through both `TO SENDER` and `Sender()`. After the message returns, `Sender()` yields `NIL`.

Run `python referenz/programm.py fall118` for the portable comparison. Add `--dos` to compare with a local installation. [Install the original tools](../fall60/README.md)
