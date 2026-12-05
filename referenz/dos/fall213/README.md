# Case 213 · DBFMEMO · Create and read FPT and DBV

[Deutsch](README.de.md) · [DBFMEMO driver](../../../docs/referenz/dbfmemo.md)

CA-Clipper creates `ITEMS.DBF`, `ITEMS.FPT` and `BYCODE.NTX` after selecting DBFNTX as the base driver and setting `MFILEEXT` to `.FPT`. A separate table uses the default `.DBV` extension. Both memo files carry the FlexFile 3 signature. The recorded files and the 218 OMF exports come from the DOS original.

The comparison checks the previous and current base driver, index extension, sort order, seek results, the exact memo bytes and direct output with `? NOTE`. It also checks copying and appending memos with DBFMEMO as the default driver and copying after switching the default to DBFNTX. Opening and reading the DOS files in Plypper leaves the input files byte for byte intact. The fresh DOS run also opens files created by Plypper. Run this case and [case 214](../fall214/README.md) with `python3 referenz/dbfmemo.py` or add `--dos` for fresh comparisons.
