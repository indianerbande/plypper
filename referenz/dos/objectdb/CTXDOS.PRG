PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table, context
database:Define("Sample",,,.F.,,NtxIndex())
table := Table():New(database,"items","it","Inventory",.T.,.F.,.F.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
NtxIndex():New(table,"CODE",{"CODE"},,.F.,.T.)
OdAddUser("FIXTURE","DEMO",0)
database:Logon("FIXTURE","DEMO")
database:Open()
table:Open()
ErrorBlock({|err| RecordError(out,err)})
context := Context():New(table)
FWrite(out,ValType(context)+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION RecordError(out,err)
FWrite(out,err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Description+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
QUIT
RETURN NIL
