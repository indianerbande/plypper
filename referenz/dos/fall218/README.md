# Case 218 · DBXStore · Updates and directory pages

[Deutsch](README.de.md) · [DBXStore reference](../../../docs/referenz/dbxstore.md)

The test opens the store from [case 217](../fall217/README.md), replaces an array, deletes a value, reuses its slot for binary data and copies the array through the raw API. The comparison checks the new binary payload after reopening, the cursor flags and a rejected write through a read-only handle.

A separate file has 2,049 entries. The comparison verifies the records at the directory boundary and checks that the entire file matches the DOS file. Run both cases with `python3 referenz/dbxstore.py` or add `--dos` to repeat the exchange with the original.
