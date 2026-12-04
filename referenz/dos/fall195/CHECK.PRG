PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCREEN.BIN"), m,p,q,k, calls := ""
ErrorBlock({|e| Break(e)})
SetColor("W/N")
CLS
FOR k:=1 TO 5
 Emit(out,"alt",Attempt({||Upper2Alt({"A","Q","1","z",27}[k])}))
NEXT
m:=MenuBarNew(5)
p:=BarPromptN(2,"One","O")
q:=BarPromptN(10,"Two","T")
Emit(out,"bar prompt slots",{p[1],p[2],p[3],p[4],p[5],p[6],p[7],p[8],p[9],p[10],p[11],p[12],p[13]})
Emit(out,"bar slots",{m[1],m[2],m[3],m[4],m[5],m[6],m[7],m[8],m[9],m[10],m[11],m[12],m[13],m[14],m[15],m[16]})
p:Status:=.T.
q:Status:=.T.
p:SetAction({||calls+="1"})
q:SetAction({||calls+="2"})
Emit(out,"bar add",{ValType(m:AddPrompt(p)),ValType(m:AddPrompt(q)),m:Current,m:MaxLen,p:Column,q:Column,p:Key,q:Key,p:QuickKey,q:QuickKey})
Emit(out,"bar appear",Attempt({||ValType(m:Appear())}))
FWrite(frames,SaveScreen(0,0,24,79))
Emit(out,"bar vanish",Attempt({||ValType(m:Vanish())}))
FWrite(frames,SaveScreen(0,0,24,79))
Emit(out,"bar calls",{calls,m:Current})
m:=MenuBoxNew(4,5,8,36)
Emit(out,"box defaults",{m:Top,m:Left,m:Bottom,m:Right,m:Frame,m:BoxColor,m:MaxLen})
p:=BoxPromptN("One","O",{||.T.},"o")
p:Status:=.T.
m:AddPrompt(p)
Emit(out,"lineadd",{ValType(m:AddLine("-")),Len(m:Prompts),m:Prompts[2]:ClassName(),m:Prompts[2]:Frame})
q:=BoxPromptN("Twice","T",{||.T.},"t")
q:Status:=.T.
m:AddPrompt(q)
Emit(out,"box start",{m:Current,m:MaxLen})
Emit(out,"box appear",Attempt({||ValType(m:Appear())}))
FWrite(frames,SaveScreen(0,0,24,79))
Emit(out,"box vanish",Attempt({||ValType(m:Vanish())}))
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
