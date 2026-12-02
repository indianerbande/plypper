# DBFCDX-Originalreferenz

[English](README.en.md)

CA-Clipper 5.3 Intl. erzeugt eine Tabelle mit Zeichen-, Zahlen- und
Memofeldern und bindet `DBFCDX.LIB` und `_DBFCDX.LIB`. Der aktive
Treiber meldet sich als `_DBFCDX`. Eine strukturelle CDX-Datei hält
die Tags BYNAME und BYQTY. Beim erneuten Öffnen lädt der Treiber beide
Tags automatisch. Der Ablauf prüft die Reihenfolge, `SEEK`, eine
Schlüsseländerung in beiden Tags und das geänderte Memo.

```sh
python3 referenz/dbfcdx.py
```

Der Lauf vergleicht 13 Ergebniszeilen, das DBF-Feldlayout und die
Datensätze sowie CDX und FPT bytegenau. Die Originaldateien dienen als Eingabemuster für das Format. Der
implementierte DBFCDX-Treiber wird in den [Fällen 66](../fall66),
[67](../fall67), [68](../fall68) und [69](../fall69) mit
beidseitigem Dateiaustausch geprüft.
