# Fall 50 – Vorgabeverzeichnis und Suchpfade

[English](README.en.md)

Der Ablauf legt Tabellen in mehreren Verzeichnissen an und prüft die
Suchreihenfolge von `SET DEFAULT` und `SET PATH`. Das
Vorgabeverzeichnis bestimmt auch, wo neue DBF- und NTX-Dateien entstehen.
Ein expliziter Pfad umgeht diese Suche. Nach einem Verzeichniswechsel
werden relative Vorgabe- und Suchpfade vom neuen Arbeitsverzeichnis aus
interpretiert.

Die Abnahme prüft `FILE()` sowie die davon abweichenden Dateizugriffe
mit `FOPEN()` und `FILESIZE()`. Sie enthält dynamische und literale
Pfadangaben, mehrere Verzeichnisse, `SET()` mit seinen Rückgabewerten
und das Zurücksetzen der Optionen. Die 36 Ergebniszeilen, Diagnosen und
der Exit-Status stimmen mit CA-Clipper 5.3 Intl. überein.
[CA-Clipper-5.3-Referenz](https://harbour.github.io/doc/clc53.html)

```sh
python3 referenz/programm.py fall50
python3 referenz/programm.py --dos fall50
```
