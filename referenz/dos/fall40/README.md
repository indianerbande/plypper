# Fall 40 – Zeichenpositionen

[English](README.en.md)

Die Referenz wurde mit CA-Clipper 5.3 Intl. und CA-Clipper Tools 3.0 US/Kanada in DOSBox-X 2026.10.01 aufgezeichnet. Die Bibliothek `CT.LIB` entspricht der in [SHA256SUMS](../SHA256SUMS) festgehaltenen Kopie.

`POSALPHA()`, `POSLOWER()` und `POSUPPER()` prüfen jedes der 256 Bytes einzeln. In dieser Ausgabe mit Codepage 437 und ohne zusätzlich gebundenes Länderobjekt zählen nur die ASCII-Buchstaben. `POSRANGE()` vergleicht die Bytewerte einschließlich der Grenzen. Numerische Grenzen werden auf ein Byte gekürzt. Bei umgekehrten Grenzen findet die normale Suche keinen Treffer. Die invertierte Suche findet das erste Byte nach dem Startversatz.

Alle vier Funktionen liefern Positionen ab eins und bei fehlendem Treffer null. Der numerische Startversatz wird als vorzeichenloser 16-Bit-Wert ausgewertet. Die 47 Ausgabezeilen enthalten auch leere und ungültige Argumente sowie eingebettete Nullbytes.

```sh
python referenz/programm.py fall40
python referenz/programm.py --dos fall40
```
