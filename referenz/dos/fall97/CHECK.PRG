PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), i, cSource := "SOURCE.DBF", cExport := "PICK.DBF", oError
LOCAL aCodes := {"C", "A", "D", "B", "E"}
FIELD CODE, QTY, VALID, DAY, NOTE
ErrorBlock({|e| Break(e)})
BEGIN SEQUENCE

SET DATE AMERICAN
SET CENTURY ON
SET DELETED OFF
DbCreate("SOURCE", {{"CODE", "C", 6, 0}, {"QTY", "N", 8, 2}, ;
                   {"VALID", "L", 1, 0}, {"DAY", "D", 8, 0}, {"NOTE", "M", 10, 0}})
USE SOURCE NEW
FOR i := 1 TO Len(aCodes)
    APPEND BLANK
    REPLACE CODE WITH aCodes[i], QTY WITH i + 0.25, VALID WITH i < 4
    REPLACE DAY WITH CToD("01/0" + LTrim(Str(i)) + "/2024"), NOTE WITH "memo " + aCodes[i]
NEXT
GO 2
DELETE
INDEX ON CODE TO SRCORDER
GO 3
COPY TO FULL
EmitPos(h, "copy all source")
COPY FIELDS QTY, CODE TO (cExport) FOR QTY >= 3
EmitPos(h, "copy for source")
GO 4
COPY NEXT 2 TO NEXTS FOR CODE <> "B"
EmitPos(h, "copy next source")
GO 1
COPY TO STOPS WHILE CODE < "E"
EmitPos(h, "copy while source")
COPY TO SINGLE RECORD 2
EmitPos(h, "copy record source")
SET DELETED ON
SET FILTER TO QTY >= 2
COPY TO VISIBLE
EmitPos(h, "copy visible source")
COPY TO HIDDEN RECORD 2
EmitPos(h, "copy hidden record source")
GO 2
COPY TO START NEXT 1
EmitPos(h, "copy hidden next source")
SET FILTER TO
SET DELETED OFF
GO 1
COPY TO TAIL REST FIELDS CODE
EmitPos(h, "copy rest source")
USE

DbCreate("TARGET", {{"QTY", "N", 7, 1}, {"CODE", "C", 3, 0}, ;
                   {"EXTRA", "C", 5, 0}, {"NOTE", "M", 10, 0}})
USE TARGET NEW
APPEND BLANK
REPLACE CODE WITH "Z", EXTRA WITH "seed"
INDEX ON CODE TO DSTORDER
APPEND FROM SOURCE
EmitPos(h, "append all target")
SEEK "D"
Emit(h, "appended index", LTrim(Str(RecNo())) + "/" + RTrim(CODE))
APPEND FROM (cSource) FIELDS NOTE, CODE FOR QTY >= 3 NEXT 4
EmitPos(h, "append for next target")
APPEND RECORD 2 FROM SOURCE
EmitPos(h, "append record target")
SET DELETED ON
APPEND FROM SOURCE WHILE QTY < 4
EmitPos(h, "append while target")
SET DELETED OFF
SET ORDER TO 0
Dump(h, "target")

USE FULL NEW
Dump(h, "full")
USE (cExport) NEW
Dump(h, "pick")
USE NEXTS NEW
Dump(h, "next")
USE STOPS NEW
Dump(h, "while")
USE SINGLE NEW
Dump(h, "record")
USE VISIBLE NEW
Dump(h, "visible")
USE HIDDEN NEW
Dump(h, "hidden")
USE START NEW
Dump(h, "start")
USE TAIL NEW
Dump(h, "rest")

RECOVER USING oError
    Emit(h, "error", oError:subsystem + "/" + LTrim(Str(oError:subcode)) + "/" + oError:filename)
END SEQUENCE
CLOSE DATABASES
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Dump(h, cLabel)
LOCAL i, cRow, aFields := DbStruct()
FOR i := 1 TO Len(aFields)
    Emit(h, cLabel + " field", aFields[i, 1] + "/" + aFields[i, 2])
NEXT
GO TOP
DO WHILE !Eof()
    cRow := IIf(Deleted(), "*", "+")
    FOR i := 1 TO Len(aFields)
        cRow += "|" + Represent(FieldGet(i))
    NEXT
    Emit(h, cLabel, cRow)
    SKIP
ENDDO
RETURN

STATIC FUNCTION Represent(xValue)
DO CASE
CASE ValType(xValue) == "N"
    RETURN LTrim(Str(xValue, 10, 2))
CASE ValType(xValue) == "D"
    RETURN DToS(xValue)
CASE ValType(xValue) == "L"
    RETURN IIf(xValue, "T", "F")
ENDCASE
RETURN RTrim(xValue)

STATIC PROCEDURE EmitPos(h, cLabel)
Emit(h, cLabel, Alias() + "/" + LTrim(Str(RecNo())) + "/" + IIf(Eof(), "EOF", "-"))
RETURN

STATIC PROCEDURE Emit(h, cLabel, cValue)
FWrite(h, cLabel + "=" + cValue + Chr(13) + Chr(10))
RETURN
