PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), row := -1, col := -2, r
ErrorBlock({|err| Break(err)})
Emit(out,"driver",{Attempt({||MouPresent()}),Attempt({||ChyDale_Mo()}),Attempt({||Mou()}),Attempt({||MouVisible()}),Attempt({||MouNumEven()}),Attempt({||MouRow()}),Attempt({||MouCol()})})
r:=Attempt({||MouGetPosi(@row,@col)})
Emit(out,"position",{r,row,col})
Emit(out,"toggle",{Attempt({||MouShow()}),MouVisible(),Attempt({||MouShow()}),MouVisible(),Attempt({||MouHide()}),MouVisible(),Attempt({||MouHide()}),MouVisible()})
Emit(out,"underflow",{Attempt({||MouHide()}),MouVisible(),Attempt({||MouShow()}),MouVisible()})
Emit(out,"initialise",{Attempt({||MouInitial()}),MouVisible(),MouRow(),MouCol()})
Emit(out,"set position",{Attempt({||MouSetPosi(7,12)}),MouRow(),MouCol(),Attempt({||MouGetPosi(@row,@col)}),row,col})
Emit(out,"limits",{ValType(MouSetPosi(-3,-8)),ValType(MouGetPosi(@row,@col)),row,col,ValType(MouSetPosi(8)),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"button",{Attempt({||MouButtons()}),Attempt({||MouButtons(0)}),Attempt({||MouButtons(1)}),Attempt({||MouButtons(2)}),Attempt({||MouButtons(3)})})
Emit(out,"events",{Attempt({||MouEvent(0)}),Attempt({||MouEvent(1)}),Attempt({||MouEvent(128)}),Attempt({||MouGetEven()}),MouNumEven(),Attempt({||MouStop()}),Attempt({||MouStart(0)})})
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
