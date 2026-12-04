PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), row := -1, col := -2, r
ErrorBlock({|err| Break(err)})
Emit(out,"present",MouPresent())
Emit(out,"center",{ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"setrow only",{Attempt({||MouSetPosi(8)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"setcol only",{Attempt({||MouSetPosi(,9)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"fraction",{Attempt({||MouSetPosi(2.9,13.8)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"negative",{Attempt({||MouSetPosi(-3,-8)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"over",{Attempt({||MouSetPosi(900,900)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"inval",{Attempt({||MouSetPosi("a",10)}),ValType(MouGetPosi(@row,@col)),row,col})
Emit(out,"vis init",{ValType(MouShow()),MouVisible(),ValType(MouShow()),MouVisible(),ValType(MouInitial()),MouVisible()})
Emit(out,"queued",{ValType(MouStart(127)),ValType(MouSetPosi(7,8)),MouNumEven(),MouGetEven(),MouRow(),MouCol()})
KEYBOARD "x"
Emit(out,"event+key",{MouEvent(0),LastKey(),Inkey(),LastKey()})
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
