PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), database := Db()
FWrite(out,ValType(database)+Chr(13)+Chr(10))
FWrite(out,database:Version()+Chr(13)+Chr(10))
FClose(out)
ErrorLevel(7)
RETURN
