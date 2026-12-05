#include "ORD.CH"
REQUEST DBFNTX, DBFCDX
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, saved := ErrorBlock({|err| Break(err)})
LOCAL fields := {{"CODE","N",3,0},{"NAME","C",8,0}}
LOCAL codes := {DBOI_CONDITION,DBOI_EXPRESSION,DBOI_POSITION,DBOI_RECNO,DBOI_NAME,DBOI_NUMBER,DBOI_BAGNAME,DBOI_BAGEXT,DBOI_ORDERCOUNT,DBOI_ISCOND,DBOI_ISDESC,DBOI_UNIQUE}
Probe(h,"no work area",{||DbOrderInfo(DBOI_NAME)})
DbCreate("ROOT",fields,"DBFNTX")
USE ROOT ALIAS PARENT EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2, NAME WITH "Zeta"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "Alpha"
APPEND BLANK
REPLACE CODE WITH 3, NAME WITH "Beta"
Probe(h,"no order metadata",{||{DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_RECNO),DbOrderInfo(DBOI_NAME),DbOrderInfo(DBOI_BAGEXT),DbOrderInfo(DBOI_ORDERCOUNT)}})
Probe(h,"invalid operation",{||DbOrderInfo("2")})
INDEX ON FIELD->CODE TO BYCODE
INDEX ON FIELD->NAME TO BYNAME
SET INDEX TO BYCODE,BYNAME
SET ORDER TO 1
GO TOP
FOR n:=1 TO Len(codes)
   Probe(h,"NTX "+Str(codes[n],2),{||DbOrderInfo(codes[n])})
NEXT
Probe(h,"NTX named other order",{||{DbOrderInfo(DBOI_EXPRESSION,NIL,"BYNAME"),DbOrderInfo(DBOI_NUMBER,NIL,"BYNAME"),RecNo(),DbOrderInfo(DBOI_NAME)}})
Probe(h,"NTX other order by number",{||{DbOrderInfo(DBOI_NAME,NIL,2),DbOrderInfo(DBOI_EXPRESSION,NIL,2),DbOrderInfo(DBOI_POSITION,NIL,2)}})
Probe(h,"NTX order count per bag",{||{DbOrderInfo(DBOI_ORDERCOUNT,"BYNAME"),DbOrderInfo(DBOI_ORDERCOUNT,"ABSENT")}})
Probe(h,"NTX position setting ignored",{||{DbOrderInfo(DBOI_POSITION,NIL,NIL,3),RecNo(),DbOrderInfo(DBOI_POSITION)}})
GO 99
Probe(h,"NTX after last",{||{DbOrderInfo(DBOI_POSITION),DbOrderInfo(DBOI_RECNO)}})
USE
DbCreate("FOX",fields,"DBFCDX")
USE FOX VIA "DBFCDX" ALIAS FOX EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2, NAME WITH "Zeta"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "Alpha"
APPEND BLANK
REPLACE CODE WITH 3, NAME WITH "Beta"
INDEX ON FIELD->CODE TAG BYCODE
INDEX ON FIELD->NAME TAG BYNAME FOR FIELD->CODE>1
SET ORDER TO TAG BYCODE
GO TOP
FOR n:=1 TO Len(codes)
   Probe(h,"CDX "+Str(codes[n],2),{||DbOrderInfo(codes[n])})
NEXT
SET ORDER TO TAG BYNAME
GO TOP
Probe(h,"CDX conditional active tag",{||{DbOrderInfo(DBOI_CONDITION),DbOrderInfo(DBOI_EXPRESSION),DbOrderInfo(DBOI_NAME),DbOrderInfo(DBOI_NUMBER),DbOrderInfo(DBOI_ISCOND),DbOrderInfo(DBOI_POSITION)}})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN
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
