PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), d:=Dbf(), b:=Dbf(), i
ErrorBlock({|err| Break(err)})
DbCreate("SAMPLE",{{"CODE","C",5,0},{"VALUE","N",6,2}})
DbCreate("CHILD",{{"CODE","C",5,0}})
d:aIndex:={}
b:aIndex:={}
Emit(out,"init",{ValType(d:Init("SAMPLE")),ValType(b:Init("CHILD")),d:nWorkArea,b:nWorkArea,Select(),Alias()})
Emit(out,"records",{ValType(d:Append()),d:FieldPut(1,"X"),d:FieldPut(2,7),d:RecNo(),Select(),Alias()})
Emit(out,"lock",{Attempt({||d:LockTable()}),d:lFileLocked,Attempt({||d:LockRecord()}),d:lRecLocked,Attempt({||ValType(d:Unlock())}),d:lFileLocked,d:lRecLocked})
Emit(out,"visibility",{Attempt({||ValType(d:Delete())}),d:Deleted(),Attempt({||ValType(d:Recall())}),d:Deleted(),Attempt({||ValType(d:Commit())}),Attempt({||ValType(d:Reread())}),Attempt({||ValType(d:CommitKids())})})
Emit(out,"indexes0",{Attempt({||ValType(d:IndexAdd("TMP"))}),Len(d:aIndex),Attempt({||ValType(d:IndexObj(1))}),Attempt({||ValType(d:IndexClear())}),Len(d:aIndex)})
Emit(out,"create",{Attempt({||ValType(d:IndexCreate("TEST","CODE",{||SAMPLE->CODE},.F.))}),Len(d:aIndex),d:nOrder})
i:=Attempt({||d:IndexObj(1)})
Emit(out,"index obj",ValType(i))
IF ValType(i)=="O"
 Emit(out,"index state",{i:cName,i:lOpen,i:nOrder})
ENDIF
Emit(out,"index order",{Attempt({||ValType(d:IndexOrder(1))}),d:nOrder,Attempt({||d:Seek("X")}),d:Found(),d:RecNo()})
Emit(out,"relation before",{Attempt({||d:RelCount()}),Attempt({||ValType(d:RelClear())})})
Emit(out,"relation add",{Attempt({||ValType(d:RelAdd(1,b,1))}),Attempt({||d:RelCount()}),Attempt({||ValType(d:RelKeyField(1))}),Attempt({||ValType(d:RelChildTable(1))}),Attempt({||ValType(d:RelChildIndex(1))})})
Emit(out,"relation after",{Attempt({||ValType(d:RelPosition())}),Attempt({||ValType(d:RelClear())}),Attempt({||d:RelCount()})})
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
