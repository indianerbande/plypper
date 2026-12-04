PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table
LOCAL before, after, restoring := File("RESTORE")
database:Define("Sample",,"LOG",.F.,,NtxIndex())
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
IF restoring
   Column():New(table,"NOTES","VLF")
ENDIF
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
IF restoring
   OdAddUser("OTHER","DEMO",0)
ENDIF
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
IF ! table:Open()
   ErrorLevel(2)
   RETURN
ENDIF

DbSelectArea("IT")
FLock()
DbAppend()
FieldPut(1,"OLD")
IF restoring
   FieldPut(2,Replicate("old memo ",90))
ENDIF
DbAppend()
FieldPut(1,"OTHER")
IF restoring
   DbAppend()
   FieldPut(1,"GONE")
ENDIF
DbCommit()
database:Begin()

IT->(DbGoTo(1))
before := Snapshot()
IT->(FieldPut(1,"MID"))
IF restoring
   IT->(FieldPut(2,"middle"))
ENDIF
after := Snapshot()
LogRow(1,before,after)
before := after
IT->(DbGoTo(1))
IT->(FieldPut(1,"NEW"))
IF restoring
   IT->(FieldPut(2,Replicate("new memo ",95)))
ENDIF
after := Snapshot()
LogRow(1,before,after)
FWrite(out,"OLD -> MID -> "+RTrim(IT->(FieldGet(1)))+Chr(13)+Chr(10))
IF restoring
   IT->(DbGoTo(3))
   LogRow(3,Snapshot(),NIL)
   IT->(DbDelete())
   IT->(DbAppend())
   IT->(FieldPut(1,"ADDED"))
   LogRow(4,NIL,Snapshot())
ELSE
   LogRow(2,{"FORM"},{"OTHER"})
ENDIF
IT->(DbCommit())
_ODLOGFLSH()
FClose(out)
ErrorLevel(7)
__Quit()
RETURN

STATIC FUNCTION Snapshot()
IF IT->(FCount()) == 3
   RETURN {IT->(FieldGet(1)),IT->(FieldGet(2))+"",IT->(FieldGet(3))}
ENDIF
RETURN {IT->(FieldGet(1)),IT->(FieldGet(2))}

STATIC PROCEDURE LogRow(number,before,after)
SYSLOG->(DbAppend())
SYSLOG->(FieldPut(1,"ITEMS"))
SYSLOG->(FieldPut(2,number))
IF ValType(before) == "A"
   _ODSETPRE(before)
ENDIF
IF ValType(after) == "A"
   _ODSETPOST(after)
ENDIF
RETURN
