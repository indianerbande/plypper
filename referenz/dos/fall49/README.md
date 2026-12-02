# Fall 49 – Fehlerobjekte und Ersatzwerte

[English](README.en.md)

Das Originalprogramm sammelt 37 Ergebnisse aus einem Fehlerblock und
`RECOVER`. Die Prüffälle decken Argumentfehler bei Rechen-, Vergleichs-
und logischen Operatoren, Division und Restbildung durch null, Lese- und
Schreibfehler bei Arrays sowie ausgewählte Laufzeitfunktionen ab. Verglichen
werden Operationsname, Fehlertext, Subsystem, Haupt- und Untercode,
Schweregrad, Handlungsoptionen und die Fehlerargumente.

Die Abnahme prüft außerdem die Rundung eines gebrochenen Arrayindexes, den
Rückgabewert der Kurzschlussoperatoren sowie die Rückkehr zum Ausdruck mit
einem Ersatzwert aus `ERRORBLOCK()`.
[CA-Clipper-5.3-Referenz](https://harbour.github.io/doc/clc53.html)

```sh
python3 referenz/programm.py fall49
python3 referenz/programm.py --dos fall49
```
