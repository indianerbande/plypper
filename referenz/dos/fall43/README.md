# Fall 43 – Binäre Konvertierung

[English](README.en.md)

`FTOC()` schreibt eine Zahl als acht IEEE-754-Bytes in Little-Endian-Reihenfolge. `CTOF()` liest die ersten acht Bytes einer solchen Zeichenfolge als endliche Zahl. Kürzere Zeichenfolgen ergeben null. Der Test prüft beide Richtungen einschließlich vorzeichenbehafteter Null und eines unverändert zurückgewonnenen Bitmusters.

`XTOC()` wurde mit Zahlen, Zeichenfolgen, logischen Werten, Datum, `NIL` und Arrays verglichen. Datumswerte werden im ANSI-Format `YYYYMMDD` ausgegeben. Ein leeres Datum ergibt acht Leerzeichen. Die 31 Ausgabezeilen stammen aus CA-Clipper Tools 3.0 US/Kanada. [Originalhandbuch zu den Konvertierungsfunktionen](https://harbour.github.io/doc/clct3.html)

```sh
python referenz/programm.py --dos fall43
```
