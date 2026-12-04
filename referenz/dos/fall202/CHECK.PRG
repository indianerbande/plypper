PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT")
ErrorBlock({|err| Break(err)})
ChyClassDef("Pt")
ChyInstName("Coin")
Emit(out,"no class key",Attempt({||BaseClassD("Pt")}))
ChyClassDef("Probe")
ChyInstName("Coin")
Emit(out,"application class",Attempt({||BaseClassD("Probe")}))
FClose(out)
ErrorLevel(7)
RETURN
STATIC FUNCTION Attempt(block)
LOCAL caught, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING caught
   IF ValType(caught) == "O"
     result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation+"/"+caught:Description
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
