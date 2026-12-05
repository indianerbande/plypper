#include "COLOR.CH"
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), saved := ErrorBlock({|err| Break(err)})
SET COLOR TO W/N,R/B,N/N,N/N,R/B
CLS
DevPos(1,2)
Probe(h,"plain",{|| {DevOut("abc"),DevOut(42),DevOut(.T.),DevOut(NIL),DevOut({"a"}),DevOut({||NIL}), Row(), Col()}})
Emit(h,"plain cells",Cells(1,2,30))
DevPos(2,1)
Probe(h,"picture",{|| {DevOutPict(23.4,"999.99","G/R"),DevOutPict("word","@!","W+/B"),Row(),Col()}})
Emit(h,"picture cells",Cells(2,1,11))
DevPos(4,4)
Probe(h,"nil picture",{|| {DevOutPict("word",NIL),DevOutPict("s",7),Row(),Col()}})
Emit(h,"nil cells",Cells(4,4,10))
DevPos(5,3)
ColorSelect(CLR_ENHANCED)
SET CONSOLE OFF
Probe(h,"console disabled",{|| {DevOut("E"), DevOut("F","B/GR,G/N"),DevOut("G"),Row(),Col()}})
Emit(h,"console cells",Cells(5,3,7))
SET CONSOLE ON
DevPos(6,79)
DevOut("XYZ")
Emit(h,"screen edge",{Row(),Col(),Cells(6,78,79),Cells(7,0,2)})
Probe(h,"screen position returns",{|| {DevPos(8,0),DevPos(8.7,0.2),Row(),Col()}})
Probe(h,"empty picture",{|| {DevOutPict(23.4,""),DevOutPict(.T.,""),DevOutPict("Word",""),DevOutPict(NIL,""),DevOutPict({},""),Row(),Col()}})
Emit(h,"empty picture cells",Cells(8,8,18))
DevPos(9,0)
Probe(h,"logical pictures",{|| {DevOutPict(.F.,"Y"),DevOutPict(.T.,"X"),DevOutPict(.F.,"L"),DevOutPict({},"X"),DevOutPict(NIL,"X"),Row(),Col()}})
Emit(h,"logical picture cells",Cells(9,0,5))
DevPos(10,10)
Probe(h,"invalid position",{|| {DevPos(NIL,5),Row(),Col(),DevPos(2,NIL),Row(),Col(),DevPos("x",3),Row(),Col()}})
DevPos(10,-2)
DevOut("XYZ")
Emit(h,"negative left",{Row(),Col(),Cells(10,0,5)})
DevPos(-1,5)
DevOut("XYZ")
Emit(h,"negative top",{Row(),Col(),Cells(0,0,5)})
DevPos(6,82)
SET PRINTER TO PRINT.PRN
SET DEVICE TO PRINTER
SET MARGIN TO 2
Probe(h,"printer position returns",{|| DevPos(2,3)})
Emit(h,"printer positioned",{PRow(),PCol()})
DevOut("X")
DevOutPict(8,"999")
Emit(h,"printer wrote",{PRow(),PCol(),Row(),Col()})
DevPos(3,1)
DevOut("Y", "R/W")
DevOut(23, "G/N")
Emit(h,"printer next",{PRow(),PCol()})
DevPos(1,0)
DevOut("Z")
Emit(h,"printer backed up",{PRow(),PCol()})
DevOut("A"+Chr(13)+Chr(10)+"B"+Chr(0)+Chr(9)+"C"+Chr(12)+"D")
Emit(h,"printer raw controls",{PRow(),PCol()})
SET DEVICE TO SCREEN
SET PRINTER TO
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Cells(y,x,finish)
LOCAL n, data := SaveScreen(y,x,y,finish), result := {}, chars := "", attrs := {}
FOR n := 1 TO Len(data) STEP 2
   chars += SubStr(data,n,1)
   AAdd(attrs,Asc(SubStr(data,n+1,1)))
NEXT
AAdd(result,chars)
AAdd(result,attrs)
RETURN result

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
