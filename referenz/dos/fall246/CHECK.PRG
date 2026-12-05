PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), saved := ErrorBlock({|err| Break(err)})
Probe(h,"stdout returns",{|| OutStd("<S>", 12, 1.25, .T., .F., NIL, {"A"}, {||NIL}, CToD("12/05/26"), "</S>")})
OutStd(Chr(13)+Chr(10))
Probe(h,"stderr returns",{|| OutErr("<E>", 7, .F., NIL, {"A"}, {||NIL}, "</E>",Chr(13)+Chr(10))})
Probe(h,"empty calls",{|| {OutStd(),OutErr()}})
SET CONSOLE OFF
SET ALTERNATE TO OTHER.TXT
SET ALTERNATE ON
OutStd("STD-RAW",Chr(0)+"Z"+Chr(132))
OutErr("ERR-RAW",Chr(0)+"Q"+Chr(142))
SET ALTERNATE OFF
SET ALTERNATE TO
SET CONSOLE ON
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
