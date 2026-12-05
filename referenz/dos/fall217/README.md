# Case 217 · DBXStore · Typed and binary values

[Deutsch](README.de.md) · [DBXStore reference](../../../docs/referenz/dbxstore.md)

The test creates a JMS/BIN file and reopens it with read-only access. It checks strings, numbers, dates, logical values, NIL and nested arrays through `DBXAdd()` and `DBXGet()`. A binary string of 8,195 bytes covers all 256 byte values, and a second binary string exercises compression. The exchange compares the raw binary strings, the serialized array data and the entire newly created DBX file.

The [OMF inventory](erwartet/EXPORTS.TXT) records all 43 public symbols in the original archive. Run `python3 referenz/dbxstore.py` for this case and [case 218](../fall218/README.md). Add `--dos` to exchange newly produced files in both directions.
