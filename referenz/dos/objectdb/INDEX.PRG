PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), o := Db(), t, i
ErrorBlock({|err| Break(err)})
Emit(out,"define",{Attempt({||ValType(o:Define("Sample",,,.F.,,NtxIndex()))}),o:Name,Attempt({||o:DbPath}),Attempt({||o:LogPath}),Attempt({||o:InProcess}),Attempt({||o:Tx()})})
Emit(out,"tablename",Attempt({||ValType(Table():New(o,"items","it","Inventory",.T.,.F.,.F.))}))
Emit(out,"column",{Attempt({||ValType(Column():New(o:TopTab(),"CODE","C",5))}),Attempt({||ValType(Column():New(o:TopTab(),"QTY","N",5,0))})})
t:=Attempt({||o:Table("IT")})
Emit(out,"table",ValType(t))
IF ValType(t)=="O"
 Emit(out,"shape",{t:ClassName(),t:FileName,t:Alias,t:Desc,t:NumCols(),t:NumPhysCols(),t:ColPos("QTY")})
ENDIF
i:=NtxIndex():New(t,,{"CODE"},,.F.,.T.)
Emit(out,"primary",{i:ClassName(),i:Alias,i:nOrd,i:lUnique,i:lCaseSens,Attempt({||i:Expression()}),i:CExpr,i:IsExpr})
i:=NtxIndex():New(t,"QTY",{"QTY"},,.T.,.F.,.T.)
Emit(out,"number",{i:Alias,i:nOrd,i:lUnique,i:lCaseSens,Attempt({||i:Expression()}),i:CExpr,i:IsExpr})
i:=NtxIndex():New(t,"MIX",{"CODE","QTY"},{.F.,.T.},.F.,.F.)
Emit(out,"mix",{i:Alias,i:nOrd,Attempt({||i:Expression()}),i:CExpr,i:IsExpr})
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
