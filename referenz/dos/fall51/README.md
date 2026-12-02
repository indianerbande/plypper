# Case 51 — Runtime options

[Deutsch](README.de.md)

The program combines queries and changes through `SET()` with the corresponding Clipper commands. It checks return values, the date format and epoch boundary, decimal places, and input and database options. In the same program, `SET EXACT` and `SET DELETED` affect string comparison and DBF navigation.

The reference run links DBFNTX. Clipper reports the initial `SET EXCLUSIVE` value as true in this program. In a separate original program without DBF calls, that initial value was false. Plypper uses the DBFNTX default in both cases.

Output, diagnostics, and exit status match CA-Clipper 5.3 Intl. for all 46 results.

```sh
python3 referenz/programm.py fall51
python3 referenz/programm.py --dos fall51
```
