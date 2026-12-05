PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), a := RddList()
FWrite(h, a[1] + "," + a[2] + Chr(13) + Chr(10))
FClose(h)
BEGIN SEQUENCE
   RddRegister("NONEXISTENT", 1)
RECOVER
   ? "RDD error recovered"
END SEQUENCE
? "Unexpected continuation"
ErrorLevel(7)
RETURN
