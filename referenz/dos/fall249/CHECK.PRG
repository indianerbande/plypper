#include "COLOR.CH"
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), saved := ErrorBlock({|err| Break(err)})
SET COLOR TO W/N,R/B,N/N,N/N,R/B
CLS
Emit(h,"capability",IsColor())
Probe(h,"snow switch",{|| {NoSnow(.T.),NoSnow(NIL),NoSnow(5),NoSnow(.F.),NoSnow(.F.)}})
SetPos(1,2)
Probe(h,"display value",{|| {DispOut("ABC"),DispOut(42),DispOut(.T.),DispOut(.F.),DispOut(NIL),DispOut({}),DispOut({||NIL}),Row(),Col()}})
Emit(h,"display cells",Cells(1,2,26))
SetPos(2,2)
ColorSelect(CLR_ENHANCED)
SET CONSOLE OFF
SET DEVICE TO PRINTER
Probe(h,"screen settings",{|| {DispOut("A"),DispOut("B","B/GR,G/N"),DispOut("C"),Row(),Col(),PRow(),PCol()}})
Emit(h,"screen colors",Cells(2,2,5))
SET DEVICE TO SCREEN
SET CONSOLE ON
SetPos(3,79)
DispOut("WIDE")
Emit(h,"edge",{Row(),Col(),Cells(3,78,79),Cells(4,0,5)})
SetPos(5,15)
Probe(h,"positioned basic",{|| {DispOutAt(6,10,"X"),Row(),Col(),DispOutAt(6,11,"Y","W+/B",.F.),Row(),Col(),DispOutAt(6,12,"Z","R/N",.T.),Row(),Col()}})
Emit(h,"positioned cells",Cells(6,9,15))
Probe(h,"positioned invalid",{|| {DispOutAt(NIL,5,"X"),Row(),Col(),DispOutAt(5,NIL,"X"),Row(),Col(),DispOutAt(5,11,NIL),DispOutAt(5,12,42),Row(),Col()}})
Emit(h,"default row",Cells(0,4,6))
Emit(h,"default column",Cells(5,0,2))
Emit(h,"positioned invalid cells",Cells(5,9,25))
ErrorBlock(saved)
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
