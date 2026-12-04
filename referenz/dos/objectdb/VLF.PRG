PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table, column
ErrorBlock({|err| Break(err)})
database:Define("Sample",,,.F.,,NtxIndex())
table := Table():New(database,"items","it","Inventory",.T.,.F.,.F.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
column := Attempt({|| Column():New(table,"NOTES","VLF")})
Emit(out,"column-result",ValType(column))
IF ValType(column)=="O"
 Emit(out,"column",{Attempt({||column:Name}),Attempt({||column:Type}),Attempt({||column:Width}),Attempt({||column:Decs}),Attempt({||column:nPos})})
ELSE
 Emit(out,"column-error",column)
ENDIF
column := Attempt({|| Column():New(table,"DETAILS","VLF",12,2)})
Emit(out,"explicit-result",ValType(column))
IF ValType(column)=="O"
 Emit(out,"explicit",{Attempt({||column:Name}),Attempt({||column:Type}),Attempt({||column:Width}),Attempt({||column:Decs})})
ELSE
 Emit(out,"explicit-error",column)
ENDIF
OdAddUser("FIXTURE","DEMO",0)
database:Logon("FIXTURE","DEMO")
database:Open()
Emit(out,"no-primary",Attempt({||table:Open()}))
NtxIndex():New(table,"CODE",{"CODE"},,,.T.)
Emit(out,"created",{Attempt({||table:Open()}),table:Status(),table:NumCols(),table:NumPhysCols()})
Emit(out,"files",{File("ITEMS.DBF"),File("ITEMS.DBT"),File("ITEMS.FPT"),File("ITEMS.BLO"),File("ITEMS.VLF")})
database:Close()
database:Logoff()
IF File("ITEMS.DBF")
 DbUseArea(.T.,,"ITEMS","SEED",.F.,.F.)
 Emit(out,"fields",DbStruct())
 DbAppend()
 FieldPut(1,"A")
 FieldPut(3,Replicate("0123456789",117)+"-END")
 FieldPut(4,"short")
 DbAppend()
 FieldPut(1,"B")
 FieldPut(3,"")
 DbCloseArea()
 DbUseArea(.T.,,"ITEMS","SEED",.F.,.T.)
 DbGoTop()
 FWrite(out,FieldGet(3)+":"+FieldGet(4)+Chr(13)+Chr(10))
 DbSkip(1)
 FWrite(out,"empty="+LTrim(Str(Len(FieldGet(3))))+Chr(13)+Chr(10))
 DbCloseArea()
ENDIF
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
