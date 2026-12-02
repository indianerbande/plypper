# Format a parts list with Clipper Tools

[Deutsch](tools-text.md)

Each line in the parts list contains a decimal part number, a name, and a price. A vertical bar separates the fields. The example parses `02|Joystick|19.90` and formats the part number as a four-digit hexadecimal identifier. [Complete source](../../beispiele/tools/teile.prg)

```sh
python -m plypper compile -w -o teile.ply beispiele/tools/teile.prg
python -m plypper run teile.ply
```

```text
0002 Joystick 19.90
Zweiter Trenner: 12
Binaerdaten als Hex: 00FF
```

1. `Token(cListe, "|", 1)` reads the first field. Use positions 2 and 3 for the name and price. `TOKEN()` counts from 1.
2. `CToN(cCode, 10)` parses the decimal number. `NToC(nNummer, 16)` formats it in base 16.
3. `PadLeft(cHex, 4, "0")` pads the value on the left with zeros. `AtNum("|", cListe, 2)` returns the character position of the second separator.
4. `HexToStr(Chr(0) + Chr(255))` displays two CP437 bytes as pairs of hex digits. This makes control characters visible too.

Change the part number to `31` and rebuild. The output now starts with `001F`. Before importing files with empty fields, quotes, or embedded separators, check their format. Individual `TOKEN()` calls split on separators. DBF import handles the documented `DELIMITED` variants separately. [Tools reference](../referenz/clipper-tools.en.md) · [File import](../formate.en.md#import-and-export-dbf-records)
