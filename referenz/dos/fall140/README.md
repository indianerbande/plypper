# Case 140 — Conversions, checksums, files and the DOS clock

[Deutsch](README.de.md)

The comparison covers `INTNEG()` and `INTPOS()` with numbers and hex strings, `NUMLINE()` and `MAXLINE()` at line boundaries, and `ZEROINSERT()` and `ZEROREMOVE()` with binary CP437 data. `CRYPT()` is checked against bytes produced by the original. `COM_CRC()` accepts partial blocks, starting values and custom polynomials. The default CRC for “123456789” is 12739.

The `DELETEFILE()` and `RENAMEFILE()` checks cover missing sources, existing destinations, successful renames and deletion. `GETSHARE()` and `SETSHARE()` maintain the numeric Tools setting in the process. The comparison checks the reported mode. Cross-process sharing enforcement is unverified.

`STOD()` reads YYYYMMDD dates. `SETDATE()` and `SETTIME()` set the running Plypper instance's clock. `DATE()`, `TIME()`, `SECONDS()`, calendar functions and the displayed clock use it. The comparison allows less than two seconds of variation when sampling a running DOS clock.

This case calls the hex functions by their names in the patched `CT53.LIB`. Select `PLYPPER_CT_LIBRARY=CT53` for programs using these names. Case 35 checks the original `CT.LIB`.

```sh
python3 referenz/programm.py fall140
python3 referenz/programm.py --dos fall140
```
