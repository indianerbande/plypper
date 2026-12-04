PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db(), table, column
database:Define("Sample",,,.F.,,NtxIndex())
table := Table():New(database,"items","it","Inventory",.T.,.F.,.F.)
Column():New(table,"CODE","C",5)
Column():New(table,"QTY","N",5,0)
Column():New(table,"DAY","D",8)
Column():New(table,"FLAG","L",1)
NtxIndex():New(table,"CODE",{"CODE"},,.F.,.T.)
NtxIndex():New(table,"BYQTY",{"QTY"},,.F.)
NtxIndex():New(table,"BYMIX",{"CODE","QTY"},{.F.,.T.},.F.)
NtxIndex():New(table,"BYDOWN",{"CODE"},{.T.},.T.)
NtxIndex():New(table,"BYDAY",{"DAY"},,.F.)
NtxIndex():New(table,"BYFLAG",{"FLAG"},,.F.,.F.,.T.)
OdAddUser("FIXTURE","DEMO",0)
database:Logon("FIXTURE","DEMO")
database:Open()
Emit(out,"created",{table:Open(),table:Status(),table:NumRecs(),File("ITEMS.DBF")})
database:Close()

DbUseArea(.T.,,"ITEMS","SEED",.F.,.F.)
DbAppend()
FieldPut(1,"a")
FieldPut(2,-7)
FieldPut(3,CToD("12/03/25"))
FieldPut(4,.T.)
DbAppend()
FieldPut(1,"A")
FieldPut(2,9)
FieldPut(3,CToD("12/04/25"))
FieldPut(4,.F.)
DbDelete()
DbCloseArea()

FErase("ITEMS.K01")
FErase("ITEMS.K02")
FErase("ITEMS.K03")
FErase("ITEMS.K04")
FErase("ITEMS.K05")
FErase("ITEMS.K06")
FErase("ITEMS.K07")
database:Open()
Emit(out,"reopened",{table:Open(),table:Status(),table:NumRecs()})
column := table:GetColumn("QTY")
Emit(out,"field",{column:Name,column:Width,column:Decs})
database:Close()
database:Logoff()

SET DELETED OFF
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
