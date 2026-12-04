PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
USE STOCK INDEX BYCOD READONLY
GO TOP
DO WHILE !Eof()
   OutRecord(h)
   SKIP
ENDDO
SEEK "A"
IF Found()
   OutRecord(h)
ENDIF
SEEK "Z"
IF Found()
   OutRecord(h)
ENDIF
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE OutRecord(h)
FWrite(h,LTrim(Str(RecNo()))+"|"+RTrim(FieldGet(1))+"|"+LTrim(Str(FieldGet(2)))+Chr(13)+Chr(10))
RETURN
