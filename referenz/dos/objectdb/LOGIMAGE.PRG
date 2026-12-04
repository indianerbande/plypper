PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table
LOCAL before, after
database:Define("Sample",,"LOG",.F.,,NtxIndex())
table := Table():New(database,"ITEMS","IT","Fixture",.T.)
Column():New(table,"CODE","C",5)
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
OdAddUser("FIXTURE","DEMO",0)
IF ! database:LogOn("FIXTURE","DEMO")
   ErrorLevel(1)
   RETURN
ENDIF
database:Open()
database:Begin()
SET CENTURY ON
before := {"OLD  ",-17,2147483648,1.25,CTod("12/04/2026"),.T.,NIL,""}
after := {"NEW  ",29,-2147483649,.00072,CTod(""),.F.}
NewLogRecord(1)
_ODSETPRE(before)
_ODSETPOST(after)
Emit(out,"before",_ODGETPRE())
Emit(out,"after",_ODGETPOST())

NewLogRecord(2)
_ODSETPOST({"insert"})
Emit(out,"insert",_ODGETPOST())
NewLogRecord(3)
_ODSETPRE({"delete"})
Emit(out,"delete",_ODGETPRE())
NewLogRecord(4)
_ODSETPRE({"discard"})
SYSLOG->(DbDelete())
_ODLOGFLSH()
FClose(out)
ErrorLevel(7)
__Quit()
RETURN

STATIC PROCEDURE NewLogRecord(number)
SYSLOG->(DbAppend())
SYSLOG->(FieldPut(1,"ITEMS"))
SYSLOG->(FieldPut(2,number))
RETURN

STATIC PROCEDURE Emit(out,label,values)
LOCAL value, kind, i, rendered
FOR i := 1 TO Len(values)
   value := values[i]
   kind := ValType(value)
   DO CASE
   CASE kind == "C"
      rendered := value
   CASE kind == "N"
      rendered := LTrim(Str(value))
   CASE kind == "D"
      rendered := DToS(value)
   CASE kind == "L"
      rendered := IIf(value,"T","F")
   OTHERWISE
      rendered := ""
   ENDCASE
   FWrite(out,label+"="+kind+":"+rendered+Chr(13)+Chr(10))
NEXT
RETURN
