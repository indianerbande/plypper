# Case 208 · BASECLS · Shared DBF in two sessions

[Deutsch](README.de.md) · [BASECLS reference](../../../docs/referenz/basecls.md)

Two processes open the same DBF and NTX index through `Dbf()` in shared mode. The first locks record 1. The second is denied locks on that record and on the whole table, and locks and changes record 2. After commit and unlock, each process reads the other's changes through `Reread()` and `Seek()`. The second process can then lock the table.

The comparison checks the two traces, program status, and DBF contents. A fresh run uses two simultaneous DOSBox-X instances with the same mounted directory. The programs synchronize their steps through two signal files.

```sh
python3 referenz/basecls_runtime.py shared
python3 referenz/basecls_runtime.py --dos shared
```
