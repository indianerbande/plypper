PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), n, a
ErrorBlock({|err| Break(err)})
FOR n:=1 TO 5
 a:={1.5,-2.25,0,.125,12.875}[n]
 Emit(out,"encode",{a,Bytes(D2Bin(a)),Bin2D(D2Bin(a))})
NEXT
Emit(out,"errors",{Attempt({||Bytes(D2Bin("a"))}),Attempt({||Bytes(D2Bin())}),Attempt({||Bin2D("a")}),Attempt({||Bin2D()})})
FClose(out)
ErrorLevel(7)
RETURN
STATIC FUNCTION Bytes(s)
LOCAL n, r:=""
FOR n:=1 TO Len(s)
 r+=LTrim(Str(Asc(SubStr(s,n,1))))+","
NEXT
RETURN r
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
