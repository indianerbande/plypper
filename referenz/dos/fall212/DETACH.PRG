REQUEST DBFMDX
PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), v
FIELD CODE
RddSetDefault("DBFMDX")
ErrorBlock({|err| QuitInfo(out,err)})
USE ITEMS EXCLUSIVE
SET ORDER TO TAG BYCODE
v := OrdDescend()
Report(out,"desc",v)
v := OrdDescend(,,.T.)
Report(out,"set",v)
v := OrdDescend()
Report(out,"now",v)
GO TOP
Report(out,"top",CODE)
v := OrdScope(0,"X050")
Report(out,"scope",v)
GO TOP
Report(out,"top",CODE)
SET INDEX TO LOOKUP
GO 132
REPLACE CODE WITH "X000"
COMMIT
CLOSE DATABASES
USE ITEMS EXCLUSIVE
SET ORDER TO TAG BYCODE
Report(out,"prod seek",DbSeek("X000"))
SET INDEX TO ITEMS,LOOKUP
REINDEX
SET ORDER TO TAG BYCODE
Report(out,"rebuilt seek",DbSeek("X000"))
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Report(out,label,v)
LOCAL s := ""
IF ValType(v)=="L"
   s := IIf(v,"T","F")
ELSEIF ValType(v)=="C"
   s := RTrim(v)
ENDIF
FWrite(out,label+"|"+ValType(v)+"|"+s+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE QuitInfo(out,err)
FWrite(out,err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+err:Description+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(1)
QUIT
RETURN
