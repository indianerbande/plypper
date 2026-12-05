#include "RDDSYS.CH"

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), a := RddList(RDT_TRANSFER)
Emit(h, "startup", a)
DbCreate("T", {{"NAME", "C", 4, 0}})
USE T
APPEND BLANK
REPLACE NAME WITH "TEST"
IF .F.
   COPY TO QUOTED DELIMITED
ENDIF
COPY TO FIXED SDF
Emit(h, "after-copy", RddList(RDT_TRANSFER))
USE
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
