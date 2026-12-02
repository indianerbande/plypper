# Case 02 — DBF and NTX

[Deutsch](README.de.md)

Measured on November 21, 2026 with CA-Clipper 5.3 Intl. and its bundled Blinker in DOSBox-X. `MAKE.PRG` creates `ITEMS.DBF` with `CODE C(40)` and `PAYLOAD N(5,0)`, inserts 44 unsorted rows, and creates `ITEMS.NTX` with `INDEX ON CODE TO ITEMS`. `READ.PRG` opens the existing file pair for reading and writes a report with DOS line endings to `RESULT.TXT`.

| Check | Result |
| --- | --- |
| `SEEK "ALFA"` | `FOUND() == .T.`. Record 2 has payload 101. |
| Then `DbSkip(1)` | Record 4 has the same key and payload 103. `FOUND() == .F.`. |
| `SEEK "AL"` | The prefix matches the first `ALFA` entry. |
| `SEEK "OMEGA"` | `FOUND() == .F.`, `EOF() == .T.`, `RECNO() == 45`. |
| `DbSeek("BETA", .T.)` | `FOUND() == .F.`, `EOF() == .F.`. The cursor is on `DELTA` in record 6. |
| Index order | `ALFA`, `ALFA`, `ALFAZ`, `DELTA`, `ITEM01` through `ITEM36`, `MIKE`, `MIKE`, `ZEBRA`, `ÄRGER`. |

## File interchange

Run `python3 referenz/fall02.py` from the repository root. The test builds the PRGs for both systems and performs four independent runs.

| Created by | Read by | Output |
| --- | --- | --- |
| Clipper on DOS | Clipper on DOS | 939 bytes as in the recorded reference |
| Plypper | Plypper | All 939 bytes match |
| Plypper | Clipper on DOS | All 939 bytes match |
| Clipper on DOS | Plypper | All 939 bytes match |

Each cross-run receives a pristine copy of the file pair and uses the existing index. The test also compares file checksums before and after each read, and compiler diagnostic `C1003` for `CODE`. The [original files and logs](erwartet) are the reference data. The test writes its own files to `referenz/dos/.lokal/laeufe/`.

## Format profile

Both 5,120-byte NTX files were identical in this run. The index has signature `0x0006`, 1,024-byte pages, three leaf pages, and a root page with two keys. When reading, Plypper traverses the child pages and checks the stored keys and record numbers against the DBF. For equal keys, the measured profile uses ascending physical record numbers. [NTX header format](https://github.com/harbour/core/blob/master/include/hbrddntx.h)

Both DBFs are 2,123 bytes long. Their records and EOF marker match byte for byte. The reserved bytes in the field descriptors differ because Plypper initializes them to zero.

The profile covers code page 437, `C` and integer `N` fields, and a complete ascending non-unique NTX index on a single character field. The program writes records in an exclusive work area before creating the index.
