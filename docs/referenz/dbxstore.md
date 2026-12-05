# DBXSTORE.LIB

[Deutsch](dbxstore.de.md) · [File formats](../formate.md)

DBXStore stores typed values and binary strings in a standalone JMS/BIN file. `DBXCreate()` and `DBXOpen()` take a file name and a numeric access mode. Use mode `2` for reading and writing or `0` for read-only access. Specify the extension as part of the name. A handle of `0` is valid. Negative results are error codes, and `DBXError()` retrieves the last error.

```clipper
LOCAL store := DBXCreate("VALUES.DBX", 2)
LOCAL key, value

IF store >= 0
   key := DBXAdd(store, {"label", 42, .T.})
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

`DBXAdd()` returns a four-byte character key that can be passed to `DBXGet()`, `DBXGoTo()`, `DBXReplace()` and `DBXDelete()`. With the key omitted, `DBXGet()` reads the current slot. Supported values include strings, numbers, dates, logical values, NIL and nested arrays. `DBXMode()` returns the previous compression setting. Pass `0` as its second argument to disable compression for subsequent writes.

`DBXRawAdd()` and `DBXRawGet()` exchange strings without changing their bytes. For an array, `DBXRawGet()` returns serialized string chunks that can be passed to `DBXRawAdd()`. `DBXNumB()` returns the current slot number. `DBXMaxNumB()` reports the highest assigned slot, and navigation includes deleted slots. Plypper reuses the slot numbers of deleted entries and appends replacement data. Reuse of freed payload blocks and the private OMF calling conventions are outside the covered profile.

The DOS cases exchange new and modified DBX files in both directions. They check all byte values, compressed strings, typed values, array chunks, read-only access and creation of a second directory page. [Create and read](../../referenz/dos/fall217/README.md) · [Update and directory pages](../../referenz/dos/fall218/README.md)

```sh
python3 referenz/dbxstore.py
python3 referenz/dbxstore.py --dos
```

For a fresh comparison set `DBXSTORE_ROOT` to an installation with `LIB/DBXSTORE.LIB` and `LIB/LLIBCE.LIB`. The runner uses CA-Clipper 5.3, Blinker and DOSBox-X. [DOS setup](../../referenz/dos/README.md)
