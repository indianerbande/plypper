PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a := Page():Init(8,4), text, block
ErrorBlock({|e| Break(e)})
a:DestClose()
Emit(out,"file open",ValType(a:DestFile("PAGE.TXT",.F.)))
a:UseFF := .F.
a:AtSay(0,1,"HEAD")
a:AtSay(1,6,"xyz!")
Emit(out,"position",{a:NRow,a:NCol,a:NWidth,a:NHeight,a:UseFF})
a:QOut("one")
a:QQOut("two")
Emit(out,"text rows",{a[2],a:NRow,a:NCol})
Emit(out,"copy",{a:Copy(0,1,1,3),a:Copy(2,0,2,2)})
Emit(out,"print",ValType(a:Print()))
a:Curr2Blank()
a:Clear()
Emit(out,"clear",{a[2],a:NRow,a:NCol})
a:Clear2Blank()
Emit(out,"restore blank",{a[2],a:NRow,a:NCol})
a:Clear()
Emit(out,"box",ValType(a:BoxDraw(0,0,3,7,"123456789")))
Emit(out,"box content",{a[2],a:NRow,a:NCol})
a:BoxFill(1,1,2,6,".")
Emit(out,"box fill",{a[2],a:NRow,a:NCol})
a:BoxClear(1,1,1,4)
Emit(out,"box clear",{a[2],a:NRow,a:NCol})
a:AtSay(4,0,"outside")
Emit(out,"clip",{a[2],a:NRow,a:NCol})
a:UseFF := .T.
a:Print()
Emit(out,"close",ValType(a:DestClose()))
text := Space(12)
Emit(out,"p_atsay",ValType(P_AtSay(@text,3,4,0,2,"abcd")))
Emit(out,"low at",text)
Emit(out,"p_box",ValType(P_Box(@text,3,4,0,0,2,3,"123456789")))
Emit(out,"low box",text)
block := Space(4)
Emit(out,"p_getwind",ValType(P_GetWind(text,3,4,@block,0,1,1,2)))
Emit(out,"low window",block)
FClose(out)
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
