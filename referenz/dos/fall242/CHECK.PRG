#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), i, saved := ErrorBlock({|err| Break(err)})
DbCreate("BASE",{{"CODE","N",5,0},{"NAME","C",5,0}},"DBFNTX")
USE BASE EXCLUSIVE
FOR i := 1 TO 5
   APPEND BLANK
   REPLACE CODE WITH i, NAME WITH Chr(70-i)
NEXT
GO 2
OrdCondSet(,,,,,,,,3)
OrdCreate("PART",NIL,"FIELD->CODE",{||FIELD->CODE})
Emit(h,"partial",Trace())
USE
USE BASE EXCLUSIVE
OrdListAdd("PART")
Emit(h,"partial reopened",Trace())
INDEX ON FIELD->CODE TO BYCODE FOR FIELD->CODE>2
Emit(h,"command for",{OrdFor(),Trace()})
Probe(h,"ntx direct desc",{|| {OrdDescend(),OrdDescend("BYCODE",NIL,.T.),OrdDescend(),Trace()}})
USE
DbCreate("FOX",{{"CODE","N",5,0}},"DBFCDX")
USE FOX VIA "DBFCDX" EXCLUSIVE
FOR i := 1 TO 5
   APPEND BLANK
   REPLACE CODE WITH i
NEXT
INDEX ON FIELD->CODE TAG FIRST
INDEX ON FIELD->CODE TAG SECOND
SET ORDER TO TAG FIRST
Probe(h,"cdx direct desc",{|| {OrdDescend(),OrdDescend("SECOND",NIL,.T.),OrdDescend(),OrdDescend("SECOND")}})
Probe(h,"cdx focus and top",{|| {OrdSetFocus("SECOND"),Trace()}})
Probe(h,"destroy", {|| {OrdDestroy("SECOND"),OrdDestroy("MISSING"),DbOrderInfo(DBOI_ORDERCOUNT)}})
USE
Probe(h,"request DBF",{|| DBFONLY()})
Probe(h,"select DBF",{|| {DbSetDriver("DBF"),DbSetDriver(),OrdBagExt()}})
DbCreate("OLD",{{"CODE","N",5,0}})
USE OLD EXCLUSIVE
Emit(h,"base driver",{RddName(),DbTableExt(),OrdBagExt(),OrdKeyCount()})
USE
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Trace()
LOCAL a := {}
GO TOP
DO WHILE !Eof()
   AAdd(a, FIELD->CODE)
   SKIP
ENDDO
RETURN a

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
