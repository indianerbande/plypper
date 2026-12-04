PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), o := Db(), t
ErrorBlock({|err| Break(err)})
Emit(out,"define",{Attempt({||ValType(o:Define("Sample",,,.F.,,NtxIndex()))}),o:Name,Attempt({||o:DbPath}),Attempt({||o:LogPath}),Attempt({||o:InProcess}),Attempt({||o:Tx()})})
Emit(out,"tablename",Attempt({||ValType(Table():New(o,"items","it","Inventory",.T.,.F.,.F.))}))
Emit(out,"column",{Attempt({||ValType(Column():New(o:TopTab(),"CODE","C",5))}),Attempt({||ValType(Column():New(o:TopTab(),"QTY","N",5,0))})})
t:=Attempt({||o:Table("IT")})
Emit(out,"table",ValType(t))
IF ValType(t)=="O"
 Emit(out,"shape",{t:ClassName(),t:FileName,t:Alias,t:Desc,t:NumCols(),t:NumPhysCols(),t:ColPos("QTY")})
ENDIF
Emit(out,"index",Attempt({||ValType(NtxIndex():New(t,"CODE",{"CODE"},,.F.,.T.))}))
Emit(out,"user",{OdAddUser("FIXTURE","DEMO",0),o:Logon("FIXTURE","WRONG"),o:Logon("FIXTURE","DEMO")})
Emit(out,"open",{Attempt({||ValType(o:Open())}),t:Status(),ValType(t:Area),t:NumRecs(),Attempt({||o:Tx()})})
Emit(out,"table opening",{Attempt({||t:Open()}),t:Status(),ValType(t:Area)})
Emit(out,"physical",{File("ITEMS.DBF"),t:NumRecs()})
Emit(out,"before",{o:Tx(),o:InProcess,o:SysRollback})
Emit(out,"active",{Attempt({||ValType(o:Begin())}),o:Tx(),o:InProcess,Attempt({||ValType(o:Begin())}),o:Tx()})
Emit(out,"save",{Attempt({||ValType(o:Save("one"))}),o:Tx(),Attempt({||ValType(o:Save("two"))}),Attempt({||ValType(o:Save("ONE"))})})
Emit(out,"rollback to point",{Attempt({||ValType(o:Rollback("one"))}),o:Tx(),Attempt({||ValType(o:Rollback("two"))}),o:Tx()})
Emit(out,"commit",{Attempt({||o:Commit()}),o:Tx(),o:InProcess,Attempt({||o:Commit()})})
Emit(out,"rollback",{Attempt({||ValType(o:Begin())}),o:Tx(),Attempt({||ValType(o:Rollback())}),o:Tx(),o:InProcess,o:SysRollback})
Emit(out,"close",{Attempt({||ValType(o:Close())}),o:Tx(),o:InProcess,Attempt({||ValType(o:Open())}),Attempt({||ValType(o:Close())}),Attempt({||ValType(o:Logoff())})})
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
