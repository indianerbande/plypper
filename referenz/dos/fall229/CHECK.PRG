#include "RDDSYS.CH"

ANNOUNCE RDDSYS
REQUEST DBFNTX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
Emit(h, "startup", RddList())
Emit(h, "default", RddSetDefault())
Emit(h, "return-sdf", ValType(RddRegister("sdf ", RDT_TRANSFER)))
Emit(h, "return-delim", ValType(RddRegister("DELIM", RDT_HIDDEN)))
Emit(h, "registered", RddList())
Emit(h, "transfer", RddList(RDT_TRANSFER))
Emit(h, "hidden", RddList(RDT_HIDDEN))
Emit(h, "return-empty", ValType(RddRegister("")))
Emit(h, "full", RddList(RDT_FULL))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h, label, value)
LOCAL n, row := label + "|"
IF ValType(value) == "A"
   FOR n := 1 TO Len(value)
      row += "{" + value[n] + "}"
   NEXT
ELSE
   row += value
ENDIF
FWrite(h, row + Chr(13) + Chr(10))
RETURN
