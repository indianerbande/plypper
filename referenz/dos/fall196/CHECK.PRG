PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("SCREEN.BIN"), m,p,q, calls := ""
ErrorBlock({|e| Break(e)})
SetColor("G/R,W+/B")
CLS
m:=MenuToNew("Main")
p:=MenuToProm(2,3,"First","Message","F",{||.T.})
q:=MenuToProm(3,3,"Second","Second help","S",{||.F.})
p:ActionBlock:={||calls+="A"}
q:ActionBlock:={||calls+="B"}
Emit(out,"menu prompt", {p:Key,p:Status,ValType(p:ActionBlock),ValType(p:AvailBlock),q:Key,q:Status})
Emit(out,"menu add",{ValType(m:AddPrompt(p)),ValType(m:AddPrompt(q)),m:Current,m:Wrap,Len(m:Prompts),p:Status,p:HiColor,p:UnHiColor,p:LoColor,p:UnLoColor,p:KeyColor})
Emit(out,"menu block",{Attempt({||ValType(m:GetBlock(1))}),Attempt({||ValType(m:GetBlock(2))}),Attempt({||m:GetBlock(3)})})
m:PreBlock:={||calls+="["}
m:PostBlock:={||calls+="]"}
KEYBOARD Chr(13)
Emit(out,"menu exec",Attempt({||m:Execute()}))
Emit(out,"menu calls",{calls,m:Current,p:Status,q:Status,LastKey()})
FWrite(frames,SaveScreen(0,0,24,79))
KEYBOARD "f"+Chr(13)+Chr(27)
Emit(out,"menu hotkey",{m:Execute(),m:Current,LastKey()})
KEYBOARD Chr(27)
Emit(out,"menu escape",{m:Execute(),m:Current,LastKey()})
Eval(m:GetBlock(1))
Emit(out,"menu action",calls)
m:=PopMenuNew(4,5,8,35,"Popup")
Emit(out,"pop default",{m:MenuName,m:Top,m:Left,m:Bottom,m:Right,m:Frame,m:RowPos})
p:=PopPromptN("First","Message",{||calls+="P"},"F",{||.T.})
q:=PopPromptN("Second")
Emit(out,"pop prompt", {p:Key,p:Status,ValType(p:ActionBlock),ValType(p:AvailBlock),q:Key,q:Status,ValType(q:ActionBlock),ValType(q:AvailBlock)})
Emit(out,"pop add",{ValType(m:AddPrompt(p)),ValType(m:AddPrompt(q)),m:Current,Len(m:Prompts),m:RowPos,p:Status,p:Row,p:Col,p:HiColor,p:LoColor})
Emit(out,"pop block",{Attempt({||ValType(m:GetBlock(1))}),Attempt({||ValType(m:GetBlock(2))}),Attempt({||ValType(m:GetBlock(3))})})
m:PreBlock:={||calls+="{"}
m:PostBlock:={||calls+="}"}
KEYBOARD Chr(13)
Emit(out,"pop exec",Attempt({||m:Execute()}))
Emit(out,"pop calls",{calls,m:Current,m:RowPos,p:Status,q:Status,LastKey()})
FWrite(frames,SaveScreen(0,0,24,79))
KEYBOARD Chr(24)+Chr(13)+Chr(27)
Emit(out,"pop down",{m:Execute(),m:Current,m:RowPos,LastKey()})
KEYBOARD Chr(27)
Emit(out,"pop escape",{m:Execute(),m:Current,m:RowPos,LastKey()})
Eval(m:GetBlock(1))
Emit(out,"pop action",calls)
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
