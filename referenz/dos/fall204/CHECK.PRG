PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCREEN.BIN"), m,p,b,calls := ""
ErrorBlock({|err| Break(err)})
SetColor("G/R,W+/B")
CLS
m:=MenuBarNew(5)
p:=BarPromptN(2,"One","O")
p:SetAction({||calls+="O"})
m:AddPrompt(p)
p:=BarPromptN(12,"Two","T")
p:SetAction({||calls+="T"})
m:AddPrompt(p)
Emit(out,"show",{ValType(m:Appear()),m:Current,m[16],m:Prompts[1]:Status,m:Prompts[2]:Status})
FWrite(frames,SaveScreen(0,0,24,79))
b:=m:Execute()
Emit(out,"run",{ValType(b),m:Current,m[16],calls,LastKey()})
Emit(out,"action",{Eval(b),calls,m:Current,m[16],LastKey()})
Emit(out,"end",{m:Deactivate(),m:Current,m[16],LastKey()})
Emit(out,"auto",{ValType(m:AutoExecute()),m:Current,m[16],calls,LastKey()})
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
   IF ValType(caught) == "O"
     result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation
   ELSE
     result := caught
   ENDIF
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
