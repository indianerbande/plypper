#include "OBJECTDB.CH"

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database, table, column
INITIALIZE OBJECTDB
database := Db()
table := database:Table("IT")
column := table:GetColumn("QTY")
FWrite(out,database:Name+"|"+database:Version()+Chr(13)+Chr(10))
FWrite(out,table:FileName+"|"+table:Alias+"|"+table:Desc+Chr(13)+Chr(10))
FWrite(out,LTrim(Str(table:NumCols()))+"|"+column:Name+"|"+column:Type+"|"+LTrim(Str(column:Width))+Chr(13)+Chr(10))
FWrite(out,LTrim(Str(table:ColPos("CODE")))+"|"+ValType(table:PrimaryKey())+Chr(13)+Chr(10))
table := database:Table("LI")
FWrite(out,table:FileName+"|"+table:Alias+"|"+LTrim(Str(table:NumCols()))+Chr(13)+Chr(10))
SET TIMEOUT TO 42
SET IMPLICIT TRANSACTIONS ON
FWrite(out,LTrim(Str(database:nTimeout))+"|"+IIf(database:lImplicit,"T","F")+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
RETURN
