REQUEST DBFCDX

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), aFields := {{"ID", "N", 4, 0}, {"NOTE", "M", 10, 0}}
FIELD ID, NOTE
RDDSETDEFAULT("DBFNTX")
ErrorBlock({|e| Break(e)})
DbCreate("INPUT", aFields)
USE INPUT
APPEND BLANK
REPLACE ID WITH 20, NOTE WITH Replicate("M", 600) + Chr(132)
APPEND BLANK
REPLACE ID WITH 10, NOTE WITH "short"
COPY TO FILE.DBF
COPY TO FOX VIA "DBFCDX"
USE FOX VIA "DBFCDX"
INDEX ON ID TAG BYID
COPY TO BACK VIA "DBFNTX"
USE BACK VIA "DBFNTX"
EmitRows(h, "back")
USE
DbCreate("DEST", aFields)
USE DEST
APPEND FROM FOX VIA "DBFCDX"
EmitRows(h, "dest")
TryCommand(h, "missing")
TryCommand(h, "target open")
DbCreate("WRONG", {{"ID", "C", 5, 0}, {"OTHER", "L", 1, 0}})
USE WRONG NEW
APPEND BLANK
REPLACE ID WITH "X", OTHER WITH .T.
USE
SELECT DEST
TryCommand(h, "different types")
DbCreate("OTHER", {{"ONLY", "C", 6, 0}})
USE OTHER NEW
APPEND BLANK
REPLACE ONLY WITH "value"
USE
SELECT DEST
TryCommand(h, "no match")
Emit(h, "target records", LTrim(Str(LastRec())))
USE
TryCommand(h, "no source")
TryCommand(h, "no target")
USE INPUT SHARED
APPEND FROM INPUT NEXT 1
Emit(h, "self import", LTrim(Str(LastRec())))
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE TryCommand(h, cCase)
LOCAL oError
BEGIN SEQUENCE
    DO CASE
    CASE cCase == "missing" .OR. cCase == "no target"
        APPEND FROM MISSING
    CASE cCase == "target open"
        COPY TO DEST
    CASE cCase == "different types"
        APPEND FROM WRONG
    CASE cCase == "no match"
        APPEND FROM OTHER
    CASE cCase == "no source"
        COPY TO EMPTY
    ENDCASE
    Emit(h, cCase, "ok")
RECOVER USING oError
    Emit(h, cCase, oError:operation + "|" + oError:description + "|" + oError:subsystem + "|" + ;
        LTrim(Str(oError:gencode)) + "|" + LTrim(Str(oError:subcode)) + "|" + oError:filename + "|" + ;
        LTrim(Str(oError:oscode)) + "|" + IIf(oError:canDefault, "D", "-") + IIf(oError:canRetry, "R", "-"))
END SEQUENCE
RETURN

STATIC PROCEDURE EmitRows(h, cLabel)
FIELD ID, NOTE
GO TOP
DO WHILE !Eof()
    Emit(h, cLabel, LTrim(Str(ID)) + "/" + LTrim(Str(Len(NOTE))) + "/" + LTrim(Str(Asc(Right(NOTE, 1)))))
    SKIP
ENDDO
RETURN

STATIC PROCEDURE Emit(h, cLabel, cValue)
FWrite(h, cLabel + "=" + cValue + Chr(13) + Chr(10))
RETURN
