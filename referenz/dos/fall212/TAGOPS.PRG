REQUEST DBFMDX
PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), answer
FIELD CODE, QTY
RddSetDefault("DBFMDX")
IF File("DEMO.DBF")
   USE DEMO
   FWrite(out,"reopen|"+OrdName(1)+"|"+IIf(File("DEMO.MDX"),"T","F")+Chr(13)+Chr(10))
   FClose(out)
   ErrorLevel(7)
   RETURN
ENDIF
DbCreate("DEMO",{{"CODE","C",8,0},{"QTY","N",8,2}})
USE DEMO EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH "X",QTY WITH 15.10
APPEND BLANK
REPLACE CODE WITH "Y",QTY WITH -5.00
INDEX ON CODE TAG BYCODE
INDEX ON QTY TAG BYQTY
SET ORDER TO TAG BYCODE
answer := OrdDestroy("BYCODE")
Report(out,"drop",answer)
FWrite(out,OrdName(1)+"|"+OrdName(2)+"|"+OrdName()+Chr(13)+Chr(10))
answer := OrdDestroy("BYQTY")
Report(out,"last",answer)
CLOSE DATABASES
USE DEMO
FWrite(out,"reopen|"+OrdName(1)+"|"+IIf(File("DEMO.MDX"),"T","F")+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Report(out,label,value)
LOCAL s := ""
IF ValType(value) == "L"
   s := IIf(value,"T","F")
ENDIF
FWrite(out,label+"|"+ValType(value)+"|"+s+Chr(13)+Chr(10))
RETURN
