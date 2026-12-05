#include "COLOR.CH"
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), cStartup := SetColor(), n, saved := ErrorBlock({|err| Break(err)})
Probe(h,"defaults",{|| {IsDefColor(),SetBlink(),DispCount(),SetColor()}})
Probe(h,"dispbegin",{|| {DispBegin(),DispCount()}})
@ 0,0 SAY "A"
Emit(h,"buffer read",CellData(0,0))
Probe(h,"dispbegin nested",{|| {DispBegin(),DispCount()}})
@ 0,1 SAY "B" COLOR "R/B"
Probe(h,"inner end",{|| {DispEnd(),DispCount()}})
Emit(h,"inner cells",CellData(0,1))
Probe(h,"outer end",{|| {DispEnd(),DispCount()}})
Probe(h,"extra end",{|| {DispEnd(),DispCount()}})
Emit(h,"outer cells",{CellData(0,0),CellData(0,1)})
SetColor("W/B,G/R,N/W,R/G,BG/RB")
Emit(h,"custom",{IsDefColor(),SetColor()})
FOR n := CLR_STANDARD TO CLR_UNSELECTED
   Probe(h,"select "+LTrim(Str(n)),{|| {ColorSelect(n),WriteCell(1,n)}})
NEXT
Probe(h,"select fractional",{|| {ColorSelect(1.75),WriteCell(2,1)}})
Probe(h,"select nonnumeric",{|| {ColorSelect("3"),WriteCell(2,2)}})
Probe(h,"select omitted",{|| {ColorSelect(),WriteCell(2,3)}})
ColorSelect(CLR_ENHANCED)
SetColor("R/B,G/W")
Emit(h,"set color resets selection",WriteCell(3,0))
ColorSelect(CLR_ENHANCED)
SetColor()
Emit(h,"query resets selection",WriteCell(3,2))
SetColor(cStartup)
Emit(h,"restore default test",{IsDefColor(),WriteCell(3,1)})
SetColor("W/N")
Emit(h,"default standard only",{IsDefColor(),SetColor()})
Probe(h,"toggle blink",{|| {SetBlink(.F.),SetBlink(),SetBlink(.T.),SetBlink(),SetBlink(0),SetBlink()}})
@ 4,0 SAY "X" COLOR "R*/B"
Emit(h,"blink on cell",CellData(4,0))
SetBlink(.F.)
Emit(h,"blink off existing",CellData(4,0))
@ 4,1 SAY "Y" COLOR "R*/B"
Emit(h,"blink off new",CellData(4,1))
SetBlink(.T.)
SetColor("W/B,G/R,N/W,R/G,BG/RB,W+/N,GR/N")
ColorSelect(5)
Emit(h,"additional pair",{WriteCell(5,0),IsDefColor()})
ColorSelect(6)
Emit(h,"last pair",WriteCell(5,1))
SetColor(cStartup)
Emit(h,"retained extra pairs",{IsDefColor(),SetColor()})
ErrorBlock(saved)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION WriteCell(y,x)
@ y,x SAY "X"
RETURN CellData(y,x)

STATIC FUNCTION CellData(y,x)
LOCAL data := SaveScreen(y,x,y,x)
RETURN Left(data,1)+"/"+LTrim(Str(Asc(SubStr(data,2,1))))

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
