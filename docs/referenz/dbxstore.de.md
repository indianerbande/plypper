# DBXSTORE.LIB

[English](dbxstore.md) · [Dateiformate](../formate.de.md)

DBXStore speichert typisierte Werte und Binärzeichenketten in einer eigenständigen JMS/BIN-Datei. `DBXCreate()` und `DBXOpen()` erwarten einen Dateinamen und einen numerischen Zugriffsmodus. Modus `2` erlaubt Lesen und Schreiben, Modus `0` nur Lesen. Gib die gewünschte Endung im Dateinamen an. Auch `0` ist ein gültiger Dateihandle. Negative Ergebnisse sind Fehlercodes. `DBXError()` liefert den letzten Fehler.

```clipper
LOCAL store := DBXCreate("VALUES.DBX", 2)
LOCAL key, value

IF store >= 0
   key := DBXAdd(store, {"Eintrag", 42, .T.})
   DBXClose(store)
   store := DBXOpen("VALUES.DBX", 0)
   IF store >= 0
      IF ValType(key) == "C"
         value := DBXGet(store, key)
         ? value[1], value[2], value[3]
      ENDIF
      DBXClose(store)
   ENDIF
ENDIF
```

`DBXAdd()` gibt eine vier Byte lange Zeichenkennung zurück. Sie lässt sich an `DBXGet()`, `DBXGoTo()`, `DBXReplace()` und `DBXDelete()` übergeben. Ohne Kennung liest `DBXGet()` den aktuellen Eintrag. Geprüft sind Zeichenketten, Zahlen, Datum, logische Werte, NIL und verschachtelte Arrays. `DBXMode()` liefert die bisherige Kompressionseinstellung. Mit `0` als zweitem Argument schaltest du sie für folgende Schreibzugriffe aus.

`DBXRawAdd()` und `DBXRawGet()` tauschen Zeichenketten bytegenau aus. Bei einem Array liefert `DBXRawGet()` serialisierte Zeichenkettenblöcke, die `DBXRawAdd()` wieder übernehmen kann. `DBXNumb()` liefert die aktuelle Datensatznummer. `DBXMaxNumb()` meldet die höchste vergebene Nummer. Die Navigation durchläuft auch gelöschte Plätze. Plypper vergibt gelöschte Datensatznummern erneut und hängt die neuen Nutzdaten an. Die Wiederverwendung freier Nutzdatenblöcke und die privaten OMF-Aufrufkonventionen liegen außerhalb des geprüften Umfangs.

Die DOS-Fälle tauschen neue und aktualisierte DBX-Dateien in beide Richtungen aus. Sie prüfen alle Bytewerte, komprimierte Zeichenketten, typisierte Werte, Array-Blöcke, Lesezugriff und den Übergang in den zweiten Verzeichnisblock. [Anlegen und Lesen](../../referenz/dos/fall217/README.de.md) · [Änderungen und Verzeichnisblöcke](../../referenz/dos/fall218/README.de.md)

```sh
python3 referenz/dbxstore.py
python3 referenz/dbxstore.py --dos
```

Für den frischen Vergleich verweist `DBXSTORE_ROOT` auf die Installation mit `LIB/DBXSTORE.LIB` und `LIB/LLIBCE.LIB`. Der Test verwendet CA-Clipper 5.3, Blinker und DOSBox-X. [DOS-Einrichtung](../../referenz/dos/README.de.md)
