PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), parent, child, rule
ErrorBlock({|err| Break(err)})
database:Define("Sample",,,.F.,,NtxIndex())
parent := Table():New(database,"PARENT","PARENT","Parent",.T.)
Column():New(parent,"ID","N",5,0)
NtxIndex():New(parent,"ID",{"ID"},,,.T.)
child := Table():New(database,"CHILD","CHILD","Child",.T.)
Column():New(child,"PID","N",5,0)
ErrorBlock({|err| Capture(out,err)})
rule := Rule():New(parent,{"PID"},child,"restrict","cascade")
Emit(out,"explicit",{ValType(rule),rule:ClassName()})
rule := Rule():New(parent,{"PID"},child)
Emit(out,"default",{ValType(rule),rule:ClassName()})
Column():New(child,"OTHER","N",4,0)
rule := Rule():New(parent,{"OTHER"},child,"RESTRICT","CASCADE")
Emit(out,"invalid",ValType(rule))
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



STATIC FUNCTION Capture(out,err)
Emit(out,"error",{err:Subsystem,err:SubCode,err:Operation})
FClose(out)
ErrorLevel(7)
QUIT
RETURN NIL
