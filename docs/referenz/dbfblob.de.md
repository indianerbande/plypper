# DBFBLOB.LIB

[English](dbfblob.md) · [DBF- und Memo-Dateiformate](../formate.de.md#dbf-indizes-und-memos)

`BLOBIMPORT()` speichert eine Datei in einem Memo-Feld. `BLOBEXPORT()` liest sie wieder aus. Die Feldnummer liefert `FieldPos()`. Die Dateinamen erhalten keine Standardendung. Sperre im Shared-Modus den Datensatz vor dem Import. Exportieren geht auch aus einer schreibgeschützt geöffneten Arbeitsfläche.

```clipper
#include "BLOB.CH"
REQUEST DBFMEMO
REQUEST DBFNTX

MemoSetSuper("DBFNTX")
SET MFILEEXT TO ".FPT"
USE ITEMS SHARED VIA "DBFMEMO" INDEX BYCODE
IF DbSeek("PHOTO") .AND. RLock()
   IF BLOBImport(FieldPos("PAYLOAD"), "PHOTO.BIN")
      BLOBExport(FieldPos("PAYLOAD"), "COPY.BIN", BLOB_EXPORT_OVERWRITE)
   ENDIF
   DbUnlock()
ENDIF
```

Mit `BLOB_EXPORT_OVERWRITE` enthält die ausgegebene Datei exakt die gespeicherten Bytes. Im geprüften DOS-Original beginnt `BLOB_EXPORT_APPEND` beim letzten Byte einer nicht leeren Zieldatei. Verwende für den Binäraustausch den Überschreibmodus. [CA-Clipper-Referenz](https://harbour.github.io/doc/clc53.html#blobimport) · [Memo-Dateiaustausch gegen DOS](../../referenz/dos/fall215/README.de.md)

`REQUEST DBFBLOB` und `USE … VIA "DBFBLOB"` öffnen einen eigenständigen FlexFile-3-Speicher. `DbCreate("RAW", {}, "DBFBLOB")` erzeugt `RAW.DBV`. Die Funktionen `BLOBDirect*()` arbeiten mit einem Blockzeiger. Über `BLOBRoot*()` lässt sich ein Wert an der Dateiwurzel speichern, lesen und sperren. Der DOS-Vergleich prüft Dateiimport, Dateiexport, einen gezielten Leseausschnitt und ein dauerhaft gespeichertes Root-Array mit Zeichenketten, Zahlen, Datum, logischen Werten, NIL und verschachtelten Arrays. Verwende beim Ersetzen eines direkten BLOBs den zurückgegebenen Zeiger weiter. Plypper hängt neue Blöcke an. Die Wiederverwendung freier FlexFile-Blöcke und die Reparatur der Freispeicherlisten sind offen. [Eigenständige DBV gegen DOS](../../referenz/dos/fall216/README.de.md)

```sh
python3 referenz/dbfblob.py
python3 referenz/dbfblob.py --dos
```

Der aufgezeichnete Vergleich läuft ohne DOS. Für einen frischen Austausch in beide Richtungen verweist `DBFBLOB_ROOT` auf die Installation mit `LIB/DBFBLOB.LIB`, `LIB/DBFMEMO.LIB` und `LIB/LLIBCE.LIB`. Der Test übersetzt die Originalfälle mit CA-Clipper 5.3 und Blinker und führt sie in DOSBox-X aus. [DOS-Einrichtung](../../referenz/dos/README.de.md)
