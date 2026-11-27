REQUEST DBFCDX

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT")
USE FOX VIA "DBFCDX"
SET ORDER TO TAG BYID
EmitRows(h, "fox")
USE BACK VIA "DBFNTX"
EmitRows(h, "back")
USE DEST VIA "DBFNTX"
EmitRows(h, "dest")
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE EmitRows(h, cLabel)
FIELD ID, NOTE
GO TOP
DO WHILE !Eof()
    FWrite(h, cLabel + "=" + LTrim(Str(ID)) + "/" + LTrim(Str(Len(NOTE))) + "/" + ;
        LTrim(Str(Asc(Right(NOTE, 1)))) + Chr(13) + Chr(10))
    SKIP
ENDDO
RETURN
