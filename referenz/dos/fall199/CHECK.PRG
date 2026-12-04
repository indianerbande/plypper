PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), d:=Dbf(), f, v, r
ErrorBlock({|err| Break(err)})
DbCreate("SAMPLE",{{"CODE","C",5,0},{"VALUE","N",6,2}})
DbUseArea(.T.,,"SAMPLE","SRC",.F.,.F.)
DbAppend()
FieldPut(1,"X")
FieldPut(2,7)
DbCloseArea()
Emit(out,"unseeded",{Attempt({||ValType(d:Init("SAMPLE",.F.))}),d:lOpen})
Emit(out,"unseeded open",{Attempt({||ValType(d:Init("SAMPLE"))}),d:lOpen})
DbCloseArea()
d:=Dbf()
d:aIndex:={}
Emit(out,"init",Attempt({||ValType(d:Init("SAMPLE"))}))
Emit(out,"post",{d:nWorkArea,d:cDbfName,d:lReadonly,d:lExclusive,d:nFields,d:lOpen,d:lFileLocked,d:lRecLocked,d:AutoPos,ValType(d:aFields),ValType(d:aIndex),ValType(d:aRelations),d:nOrder})
Emit(out,"get",{Attempt({||d:FieldName(1)}),Attempt({||d:FieldGet(1)}),Attempt({||d:FieldGet("CODE")}),Attempt({||d:RecNo()}),Attempt({||d:Eof()})})
f:=Attempt({||d:FieldObj(1)})
Emit(out,"field",ValType(f))
IF ValType(f)=="O"
 Emit(out,"object",{f:ClassName(),f:nPos,f:cName,f:cType,f:nLen,f:nDec,Attempt({||f:Value()}),Attempt({||f:FldExp()}),Attempt({||f:TableName()})})
ENDIF
Emit(out,"modern",{Attempt({||ValType(d:Skip(1))}),Attempt({||d:Eof()}),Attempt({||ValType(d:GoTop())}),Attempt({||d:RecNo()}),Attempt({||d:FieldGet(2)})})
Emit(out,"write",{d:FieldPut(2,9),f:Value:="Y",d:FieldGet(1),d:FieldGet(2)})
Emit(out,"virtual add",{ValType(d:AddVirtual("TOTAL","VALUE+1")),d:nFields,d:FieldPos("total"),d:FieldGet(3)})
v:=d:FieldObj(3)
Emit(out,"virtual",{v:ClassName(),Len(v),v:FldExp(),v:Value:=80,v:Value()})
r:=ORelation():Init(d,f,v,"TEST")
Emit(out,"relation",{r:ClassName(),Len(r),r:oParentTable:ClassName(),r:oParentField:ClassName(),r:oChildTable:ClassName(),r:oChildIndex})
Emit(out,"close",{Attempt({||ValType(d:Close())}),d:lOpen,Used()})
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
