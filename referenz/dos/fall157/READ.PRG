PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
USE TEST INDEX TEST READONLY
GO TOP
DO WHILE !Eof()
   OutRecord(h)
   SKIP
ENDDO
SEEK "01.02"
FWrite(h,IIf(Found(),"found","missing")+Chr(13)+Chr(10))
IF Found()
   OutRecord(h)
ENDIF
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE OutRecord(h)
FWrite(h,LTrim(Str(RecNo()))+"|"+LTrim(Str(Len(BinID2Text(FieldGet(1)))))+"|"+Right(BinID2Text(FieldGet(1)),5)+"|"+FieldGet(2)+"|"+FieldGet(4)+Chr(13)+Chr(10))
RETURN

FUNCTION FindSysTable()
RETURN "."

FUNCTION SelectColor()
RETURN "W/N"

FUNCTION GetPrinter()
RETURN "LPT1"
