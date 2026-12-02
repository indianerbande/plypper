# Fall 95 – Kopieren einer DBF-Struktur

[English](README.en.md)

Die Ausgangstabelle enthält einen Datensatz mit Memo. Der Lauf prüft `DBSTRUCT()`, das Kopieren einer leeren Struktur sowie das Ersetzen einer befüllten Ziel-DBF. `FIELDS` steht vor oder hinter `TO`. Die Reihenfolge der ausgewählten Felder bleibt erhalten und ein unbekannter Name in einer sonst gültigen Auswahl wird übersprungen. Zielnamen werden als Literal und als Ausdruck übergeben. Neben den 23 Ausgabezeilen werden die Felder und Datensätze aller fünf DBF-Dateien verglichen.

```sh
python3 referenz/programm.py --dos fall95
```
