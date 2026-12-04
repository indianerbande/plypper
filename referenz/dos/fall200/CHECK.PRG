PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), d:=DbfScope(), i:=Index(), f:=FldDict()
FIELD CODE
ErrorBlock({|err| Break(err)})
DbCreate("SAMPLE",{{"CODE","C",5,0},{"VALUE","N",6,2}})
DbUseArea(.T.,,"SAMPLE","SRC",.F.,.F.)
DbAppend()
FieldPut(1,"X")
FieldPut(2,7)
DbAppend()
FieldPut(1,"B")
FieldPut(2,5)
DbCloseArea()
d:aIndex:={}
Emit(out,"init",Attempt({||ValType(d:Init("SAMPLE"))}))
Emit(out,"empty scope",{d:ScopeHigh,d:ScopeLo,d:ScopeOn,d:oIndex,d:HitEof,d:HitBof,Attempt({||d:WithinScope()})})
Emit(out,"index init",Attempt({||ValType(i:Init(d,"TEST","CODE",{||CODE},.F.))}))
Emit(out,"index fields",{ValType(i:oTable),i:cName,i:cKeyExp,ValType(i:bKeyExp),i:lUnique,i:nOrder,i:lOpen})
Emit(out,"index build",{Attempt({||ValType(i:Build())}),i:lOpen})
Emit(out,"index open",{Attempt({||ValType(i:Open())}),i:lOpen,IndexOrd()})
Emit(out,"index seek",{Attempt({||i:Seek("X")}),RecNo(),Found()})
Emit(out,"set scope",{Attempt({||ValType(d:SetScope(i,"B","X"))}),d:ScopeHigh,d:ScopeLo,d:ScopeOn,ValType(d:oIndex),d:HitEof,d:HitBof})
Emit(out,"scope nav",{Attempt({||ValType(d:GoTop())}),RecNo(),Attempt({||d:WithinScope()}),Attempt({||ValType(d:Skip(1))}),RecNo(),Attempt({||d:WithinScope()}),d:HitEof,d:HitBof})
Emit(out,"reset scope",{Attempt({||ValType(d:ScopeClear())}),d:ScopeHigh,d:ScopeLo,d:ScopeOn,ValType(d:oIndex),d:HitEof,d:HitBof})
Emit(out,"dict init",{Attempt({||ValType(f:Init(d,2,"VALUE","N",6,2,".T."))}),ValType(f:bUpdate),f:cUpdate})
Emit(out,"dict value",{Attempt({||f:Value:=8}),Attempt({||f:Value()}),FieldGet(2)})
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
