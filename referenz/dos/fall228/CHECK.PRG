#include "RDDSYS.CH"

REQUEST SDF, DELIM, DBFCDX, DBFNDX, DBFMDX, DBFMEMO, DBFBLOB

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), a := RddList()
Emit(h, "startup", a)
Emit(h, "full", RddList(RDT_FULL))
Emit(h, "transfer", RddList(RDT_TRANSFER))
Emit(h, "hidden", RddList(RDT_HIDDEN))
Emit(h, "fractional", RddList(1.9))
Emit(h, "wrap", RddList(65536))
Emit(h, "unknown-type", RddList(257))
Emit(h, "nil", RddList(NIL))
Emit(h, "string", RddList("2"))
Emit(h, "logical", RddList(.T.))
a[1] := "changed"
AAdd(a, "extra")
Emit(h, "fresh", RddList())
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h, label, entries)
LOCAL n, row := label + "|"
FOR n := 1 TO Len(entries)
   row += "{" + entries[n] + "}"
NEXT
FWrite(h, row + Chr(13) + Chr(10))
RETURN
