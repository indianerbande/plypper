# Case 133 · Graphics for printers and plotters

[Deutsch](README.de.md)

The program opens PostScript and HP-GL files, draws one line, and checks its device coordinates. It creates a synthetic printer catalog, loads the printer by ID and checks resolution, print options, reading and modifying a shade pattern, and swath dimensions. The comparison covers the 15 lines in `RESULT.TXT`. Dates, headers and the full spool files can differ.

```sh
python3 referenz/programm.py fall133
```

[DOS toolchain](../fall125/README.md) · [Graphics output](../../../docs/referenz/flipper-output.md)
