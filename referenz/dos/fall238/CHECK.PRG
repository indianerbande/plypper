#include "ORD.CH"
REQUEST DBFNTX, DBFCDX

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), saved := ErrorBlock({|err| Break(err)})
LOCAL spec := {{"CODE","N",5,0},{"NAME","C",5,0}}
Probe(h,"bagext closed",{|| OrdBagExt()})
Probe(h,"focus closed",{|| OrdSetFocus()})
Probe(h,"keycount closed",{|| OrdKeyCount()})
Probe(h,"keyno closed",{|| OrdKeyNo()})
Probe(h,"keygoto closed",{|| OrdKeyGoto(1)})
Probe(h,"keyval closed",{|| OrdKeyVal()})
Probe(h,"list clear closed",{|| OrdListClear()})
Probe(h,"list rebuild closed",{|| OrdListRebuild()})
DbCreate("BASE",spec,"DBFCDX")
USE BASE VIA "DBFCDX" EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH 2, NAME WITH "ZETA"
APPEND BLANK
REPLACE CODE WITH 1, NAME WITH "ALPHA"
APPEND BLANK
REPLACE CODE WITH 3, NAME WITH "BETA"
APPEND BLANK
REPLACE CODE WITH 2, NAME WITH "ALPHA"
Probe(h,"natural metadata",{|| {OrdBagExt(),OrdBagName(),OrdFor(),OrdIsUnique(),OrdKeyCount(),OrdKeyNo(),OrdKeyVal(),OrdSetFocus()}})
Probe(h,"natural keygoto",{|| {OrdKeyGoto(2),RecNo(),EOF()}})
INDEX ON FIELD->CODE TAG BYCODE
INDEX ON FIELD->NAME TAG BYNAME FOR FIELD->CODE>1 UNIQUE
SET ORDER TO TAG BYCODE
GO TOP
Probe(h,"active metadata",{|| {OrdBagName(),OrdFor(),OrdIsUnique(),OrdKeyCount(),OrdKeyNo(),OrdKeyVal(),OrdSetFocus(),RecNo()}})
Probe(h,"other metadata",{|| {OrdBagName("BYNAME"),OrdFor("BYNAME"),OrdIsUnique("BYNAME"),OrdKeyCount("BYNAME"),OrdKeyNo("BYNAME"),OrdNumber("BYNAME"),OrdName(2),OrdKey("BYNAME")}})
Probe(h,"missing metadata",{|| {OrdBagName("MISSING"),OrdFor("MISSING"),OrdIsUnique("MISSING"),OrdKeyCount("MISSING"),OrdKeyNo("MISSING"),OrdNumber("MISSING"),OrdName(99),OrdKey("MISSING")}})
Probe(h,"switch focus",{|| {OrdSetFocus("BYNAME"),OrdSetFocus(),RecNo(),OrdSetFocus("MISSING"),OrdSetFocus()}})
Probe(h,"clear focus",{|| {OrdSetFocus(0),OrdSetFocus(),RecNo(),OrdSetFocus("BYCODE"),OrdSetFocus()}})
GO TOP
Probe(h,"goto logical",{|| {OrdKeyGoto(3),OrdKeyNo(),RecNo(),EOF()}})
Probe(h,"goto past end",{|| {OrdKeyGoto(99),OrdKeyNo(),RecNo(),EOF()}})
GO TOP
Probe(h,"goto zero",{|| {OrdKeyGoto(0),OrdKeyNo(),RecNo(),EOF()}})
GO TOP
Probe(h,"unique movement",{|| {OrdSkipUnique(),RecNo(),OrdSkipUnique(2),RecNo(),OrdSkipUnique(-2),RecNo()}})
SET FILTER TO FIELD->CODE > 1
GO TOP
Probe(h,"filter positions",{|| {OrdKeyCount(),OrdKeyNo(),OrdKeyGoto(2),OrdKeyNo(),RecNo()}})
SET FILTER TO
Probe(h,"clear and add",{|| {OrdListClear(),OrdSetFocus(),OrdBagExt(),OrdListAdd("BASE","BYNAME"),OrdSetFocus(),DbOrderInfo(9),RecNo()}})
Probe(h,"rebuild",{|| {OrdListRebuild(),OrdSetFocus(),RecNo()}})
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
