PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCREEN.BIN"), a, before, x
ErrorBlock({|err| Break(err)})
SetColor("W/B")
CLS
@ 3,7 SAY "abc"
@ 4,7 SAY "def" COLOR "R/W"
a := Image()
Emit(out,"image bare",{a:ClassName(),Len(a),a:T,a:L,a:B,a:R,a:Data})
a:Init(3,7,4,9)
Emit(out,"image initialized",{a:Width(),a:Height(),a[1],a[2],a[3],a[4],Len(a[5])})
CLS
a:Display()
FWrite(frames,SaveScreen(0,0,24,79))
a:Down():Right()
Emit(out,"moves",{a[1],a[2],a[3],a[4],ValType(a:Display())})
FWrite(frames,SaveScreen(0,0,24,79))
a:SetPos(0,0)
a:Up():Left()
Emit(out,"edge",{a[1],a[2],a[3],a[4]})
a:Bottom():End():Down():Right()
Emit(out,"opposite",{a[1],a[2],a[3],a[4]})
a:SetPos(24,79)
Emit(out,"outside",{a[1],a[2],a[3],a[4]})
a:Centre()
Emit(out,"centre",{a[1],a[2],a[3],a[4]})
a:Home():Top():Center()
Emit(out,"center",{a[1],a[2],a[3],a[4]})
a:Display()
FWrite(frames,SaveScreen(0,0,24,79))
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC FUNCTION Attempt(block)
LOCAL caught, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING caught
   result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation
END SEQUENCE
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value), i
IF t == "A"
   FOR i := 1 TO Len(value)
      Emit(out,label,value[i])
   NEXT
   RETURN
ENDIF
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := LTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
