# DBFMEMO.LIB

[English](dbfmemo.md) · [DBF-Dateiformate](../formate.de.md#dbf-indizes-und-memos)

Binde den Treiber mit `REQUEST DBFMEMO` ein und initialisiere den Basistreiber mit `MemoSetSuper("DBFNTX")`. Wähle den Memo-Treiber über `RddSetDefault("DBFMEMO")` oder `USE … VIA "DBFMEMO"`. Im geprüften CA-Clipper 5.3 liefert `MemoSetSuper()` den bisherigen Basistreiber. Ohne Argument fragt die Funktion den aktuellen Wert ab. Für die geöffnete Tabelle meldet `RddName()` den Basistreiber `DBFNTX`, und `IndexExt()` liefert `.NTX`. Initialisiere die Treiberkette einmal beim Programmstart. [CA-Clipper-Referenz](https://harbour.github.io/doc/clc53.html#memosetsuper)

```clipper
REQUEST DBFMEMO
REQUEST DBFNTX
FIELD CODE, NOTE

RddSetDefault("DBFMEMO")
MemoSetSuper("DBFNTX")
SET MFILEEXT TO ".FPT"

DbCreate("ITEMS", {{"CODE", "C", 8, 0}, {"NOTE", "M", 10, 0}})
USE ITEMS EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH "ALPHA", NOTE WITH "Memo-Text"
INDEX ON CODE TO BYCODE
IF DbSeek("ALPHA")
   ? NOTE
ENDIF
```

Über `DBFNTX` lautet die Standardendung `.DBV`. Setze `MFILEEXT` vor dem Anlegen oder erneuten Öffnen der Tabelle, wenn die Memo-Datei die Endung `.FPT` hat. Beide Endungen verwenden in dieser Treiberkombination das FlexFile-3-Textformat. Die DBF hat das Kennbyte `0x83` und speichert dezimale Memo-Blocknummern in den Datensätzen. DOS und Plypper können für denselben Text unterschiedliche Blocknummern vergeben.

Die DOS-Fälle prüfen das Anlegen und Lesen in beiden Laufzeiten, das Ändern von Memos und eines Indexschlüssels unter Datensatzsperren sowie das erneute Öffnen in der anderen Laufzeit. Sie vergleichen die vollständigen Memo-Daten einschließlich NUL, DOS-Dateiende und eines CP437-Zeichens sowie die Ergebnisse der exakten Suche, Präfixsuche und des Softseek. Der geprüfte Funktionsumfang umfasst Text-Memofelder. Die [BLOB-Referenz](dbfblob.de.md) dokumentiert die zusätzlichen DOS-Vergleiche mit Binärdaten. Die Wiederverwendung freier FlexFile-Blöcke ist offen. [Anlegen und Lesen](../../referenz/dos/fall213/README.de.md) · [Gemeinsamer Zugriff und Änderungen](../../referenz/dos/fall214/README.de.md)

```sh
python3 referenz/dbfmemo.py
python3 referenz/dbfmemo.py --dos
```

Für den frischen Vergleich verweist `DBFMEMO_ROOT` auf die lokale Installation mit `LIB/DBFMEMO.LIB` und `LIB/LLIBCE.LIB`. Der Lauf verwendet CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
