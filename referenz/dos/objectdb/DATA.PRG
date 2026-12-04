PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table, column
database:Define("Sample",,,.F.,,NtxIndex())
table := Table():New(database,"items","it","Inventory",.T.,.F.,.F.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
NtxIndex():New(table,"CODE",{"CODE"},,.F.,.T.)
OdAddUser("FIXTURE","DEMO",0)
database:Logon("FIXTURE","DEMO")
database:Open()
Emit(out,"created",{table:Open(),table:Status(),table:NumRecs(),File("ITEMS.DBF")})
database:Close()

DbUseArea(.T.,,"ITEMS","SEED",.F.,.F.)
DbAppend()
FieldPut(1,"A")
FieldPut(2,7)
DbAppend()
FieldPut(1,"B")
FieldPut(2,9)
DbCloseArea()

database:Open()
Emit(out,"reopened",{table:Open(),table:Status(),table:NumRecs()})
column := table:GetColumn("QTY")
Emit(out,"field",{column:Name,column:Width,column:Decs})
database:Close()
database:Logoff()

DbUseArea(.T.,,"ITEMS","SEED",.F.,.T.)
DbGoTop()
Emit(out,"first",{FieldGet(1),FieldGet(2)})
DbSkip(1)
Emit(out,"second",{FieldGet(1),FieldGet(2)})
DbCloseArea()
FClose(out)
ErrorLevel(7)
RETURN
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
