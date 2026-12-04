PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a:=MenuToNew("Main")
LOCAL c:=MenuBase():Init(), p, n
ErrorBlock({|err| Break(err)})
p:=BoxPromptN("One",49,{||.T.},"o")
p:Status:=.T.
c:AddPrompt(p)
Emit(out,"key",{Attempt({||c:CheckKey(49)}),Attempt({||c:CheckKey(50)}),Attempt({||c:CheckKey("1")}),Attempt({||ValType(c:CheckKey("o"))}),Attempt({||ValType(c:CheckKey("O"))}),c:Current})
p:SetAction({||"action"})
Emit(out,"matched action",{Attempt({||Eval(c:CheckKey("o"))}),ValType(c:CheckKey("o"))})
FOR n:=1 TO 5
 a:AddPrompt(MenuToProm(n,1,Str(n),,"A"))
NEXT
a:Current:=1
Emit(out,"to nav",{ValType(Eval(SuperBlock("MENUTO","DOWN"),a)),a:Current,ValType(Eval(SuperBlock("MENUTO","UP"),a)),a:Current})
FClose(out)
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
