# Case 227 · CLIPPER.LIB · Order information for NTX and CDX

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

This test compares `DbOrderInfo()` with two NTX orders and a CDX bag containing two tags. It covers key and FOR expressions, order and record positions, names, index files, order counts, and flags for conditional, descending and unique orders. The NTX test queries another order by name and number. It also checks that passing a filename to `DBOI_ORDERCOUNT` reports the count for the selected NTX order.

The constants are available in `ORD.CH`. DOS index file handles and additional driver-specific queries and settings remain open.

`python3 referenz/programm.py fall227` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
