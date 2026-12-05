#include "ORD.CH"
REQUEST DBFNTX, DBFCDX
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, saved := ErrorBlock({|err| Break(err)})
Probe(h,"driver previous", {|| DbSetDriver()})
Probe(h,"driver unknown", {|| DbSetDriver("GHOST")})
Probe(h,"driver wrong type", {|| DbSetDriver(1)})
Probe(h,"driver lower", {|| DbSetDriver("dbfcdx")})
Probe(h,"driver current", {|| {DbSetDriver(),RddSetDefault(),OrdBagExt()}})
Probe(h,"driver reset", {|| {DbSetDriver("DBFNTX"),DbSetDriver()}})
DbCreate("FOX",{{"CODE","N",5,0},{"NAME","C",5,0}})
USE FOX EXCLUSIVE
FOR n := 1 TO 5
   APPEND BLANK
   REPLACE CODE WITH n, NAME WITH Chr(70-n)
NEXT
Probe(h,"rddname active",{|| {RddName(),RddName("FOX"),RddName(1),RddName(0),RddName(99)}})
Probe(h,"cond for", {|| OrdCondSet("FIELD->CODE>2",{||FIELD->CODE>2})})
Probe(h,"create for", {|| OrdCreate("BYCODE",NIL,"FIELD->CODE",{||FIELD->CODE})})
GO TOP
Emit(h,"for trace",{OrdName(),OrdFor(),OrdKey(),OrdDescend(),RecNo(), DbOrderInfo(DBOI_ISCOND)})
SKIP
Emit(h,"for next",{RecNo(),Eof()})
SKIP
Emit(h,"for later",{RecNo(),Eof()})
OrdListClear()
Probe(h,"add", {|| OrdListAdd("BYCODE")})
Probe(h,"rebuild", {|| OrdListRebuild()})
Probe(h,"last key", {|| {OrdName(),OrdFor(),OrdSetFocus(),RecNo()}})
GO BOTTOM
Probe(h,"goto zero at bottom",{|| {OrdKeyGoto(0),RecNo(),EOF()}})
GO BOTTOM
Probe(h,"goto minus",{|| {OrdKeyGoto(-1),RecNo(),EOF()}})
GO 1
REPLACE CODE WITH 7
GO 4
REPLACE CODE WITH 0
DbCommit()
GO TOP
Emit(h,"for maintained",{OrdFor(),RecNo(),FIELD->CODE})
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
