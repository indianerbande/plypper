#include "ORD.CH"
REQUEST DBFNDX, DBFMDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
LOCAL spec := {{"CODE","N",5,0}}
DbCreate("SINGLE",spec,"DBFNDX")
USE SINGLE VIA "DBFNDX" EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2
INDEX ON FIELD->CODE TO BYCODE
Emit(h,"NDX", OrderInfo())
USE
DbCreate("MULTI",spec,"DBFMDX")
USE MULTI VIA "DBFMDX" EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2
INDEX ON FIELD->CODE TAG BYCODE TO MULTI
SET ORDER TO TAG BYCODE
Emit(h,"MDX", OrderInfo())
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION OrderInfo()
RETURN {DbOrderInfo(DBOI_NAME), DbOrderInfo(DBOI_BAGNAME), DbOrderInfo(DBOI_EXPRESSION), ;
        DbOrderInfo(DBOI_POSITION), DbOrderInfo(DBOI_RECNO), DbOrderInfo(DBOI_ORDERCOUNT), ;
        DbOrderInfo(DBOI_FILEHANDLE), DbOrderInfo(DBOI_KEYTYPE), DbOrderInfo(DBOI_KEYSINCLUDED), ;
        DbOrderInfo(DBOI_SCOPETOP), DbOrderInfo(DBOI_UNIQUE)}

STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   Emit(out,label,value)
RECOVER USING err
   Emit(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+LTrim(Str(err:GenCode))+"/"+IIf(err:CanDefault,"D","-")+IIf(err:CanRetry,"R","-")+IIf(err:CanSubstitute,"S","-"))
END SEQUENCE
RETURN
STATIC PROCEDURE Emit(out,label,value)
FWrite(out,label+"|"+Describe(value)+Chr(13)+Chr(10))
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind := ValType(value), result := "", n
DO CASE
CASE kind == "C"
   result := value
CASE kind == "N"
   result := LTrim(Str(value,20,2))
CASE kind == "A"
   FOR n := 1 TO Len(value)
      result += "{"+Describe(value[n])+"}"
   NEXT
CASE kind == "D"
   result := DToS(value)
CASE kind == "L"
   result := IIf(value,"T","F")
ENDCASE
RETURN kind+"/"+result
