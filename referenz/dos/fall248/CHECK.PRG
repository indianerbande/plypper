PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), before, saved := ErrorBlock({|err| Break(err)})
SET COLOR TO W/B,G/R,N/N,N/N,R/B
SET CURSOR OFF
CLS
@ 10,30 SAY "BACKGROUND"
SetPos(3,12)
before := SaveScreen(0,0,MaxRow(),MaxCol())
KEYBOARD Chr(27)
Probe(h,"default enter",{|| Alert("Question;next line")})
Emit(h,"state after alert",{before == SaveScreen(0,0,MaxRow(),MaxCol()),Row(),Col(),SetCursor(),SetColor()})
Probe(h,"right enter",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"left wrap",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"tab enter",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"hotkey",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"escape",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"space",{|| Alert("Pick",{"Alpha","Beta","Gamma"})})
Probe(h,"nonarray options",{|| Alert("Pick","Options")})
Probe(h,"empty array",{|| Alert("Pick",{})})
Probe(h,"optional color",{|| Alert("Pick",{"Alpha","Beta"},"W/R")})
Probe(h,"mixed choices",{|| Alert("Pick",{42,"Beta","Bigger"})})
Probe(h,"four option limit",{|| Alert("Pick",{"Alpha","Beta","Gamma","Delta","Epsilon"})})
Probe(h,"invalid messages",{|| {Alert(23),Alert(NIL),Alert(),Alert("")}})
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
