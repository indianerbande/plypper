PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT"), i
LOCAL aFields := {{"CODE", "C", 4, 0}, {"LABEL", "C", 12, 0}, ;
    {"QTY", "N", 6, 1}, {"ACTIVE", "L", 1, 0}, {"ADDED", "D", 8, 0}}
LOCAL cUp := Chr(5), cDown := Chr(24), cRight := Chr(4), cLeft := Chr(19)
LOCAL cPageUp := Chr(18), cPageDown := Chr(3), cEnter := Chr(13), cEsc := Chr(27)
FIELD CODE, QTY
SET DATE AMERICAN
SET CENTURY OFF
SET DELETED OFF
DbCreate("ARTIKEL.DBF", aFields)
USE ARTIKEL
FOR i := 1 TO 18
    APPEND BLANK
    REPLACE CODE WITH "K" + Str(19 - i, 2), LABEL WITH "Artikel " + Str(i, 2), ;
        QTY WITH i * 1.5, ACTIVE WITH i < 10, ADDED WITH CToD("12/31/24")
NEXT

Probe(h, "Choose stock", cDown + cDown + cRight + cPageDown + cEnter, 1, 47, lLive)
IF !lLive
    Probe(h, "Initial", cEnter, 1, 47)
    Probe(h, "Middle", cEnter, 8, 47)
    Probe(h, "Tail", cEnter, 17, 47)
    Probe(h, "Row down", cDown + cEnter, 1, 47)
    Probe(h, "Row up", cUp + cEnter, 8, 47)
    Probe(h, "Scroll one", Replicate(cDown, 4) + cEnter, 1, 47)
    Probe(h, "Page down", cPageDown + cEnter, 8, 47)
    Probe(h, "Page up", cPageUp + cEnter, 8, 47)
    Probe(h, "Tail page", cPageDown + cEnter, 17, 47)
    Probe(h, "Partial page", cPageDown + cEnter, 14, 47)
    Probe(h, "Toward tail", Replicate(cDown, 3) + cPageDown + cEnter, 13, 47)
    Probe(h, "Cross top", Replicate(cDown, 2) + cPageUp + cEnter, 3, 47)
    Probe(h, "Last record", cEnter, 18, 47)
    Probe(h, "Tail ctrl end", Chr(30) + cEnter, 18, 47)
    Probe(h, "Past bottom", Chr(30) + cDown + cEnter, 1, 47)
    Probe(h, "Past top", Chr(31) + cUp + cEnter, 8, 47)
    Probe(h, "Right column", cRight + cEnter, 1, 47)
    Probe(h, "Home and End", Chr(6) + Chr(1) + cEnter, 1, 24)
    Probe(h, "Screen End", Chr(6) + cEnter, 1, 24)
    Probe(h, "Pan right", Chr(2) + cEnter, 1, 24)
    Probe(h, "Pan left", Chr(23) + Chr(26) + cEnter, 1, 24)
    Probe(h, "Pan at right", Chr(23) + Chr(2) + cEnter, 1, 24)
    Probe(h, "Wide pan right", Chr(2) + cEnter, 1, 60)
    Probe(h, "First column", Chr(23) + Chr(29) + cEnter, 1, 24)
    Probe(h, "Previous column", Chr(23) + cLeft + cEnter, 1, 24)
    Probe(h, "Unknown key", "x" + cEnter, 1, 47)
    Probe(h, "Escape after down", cDown + cEsc, 1, 47)
    Probe(h, "Start at EOF", cEnter, 19, 47)
ENDIF

GO 16
DELETE
SET DELETED ON
INDEX ON CODE TO ARTIKEL
SET FILTER TO QTY >= 6
GO TOP
Probe(h, "Cancel index", cPageDown + cDown + cEsc, RecNo(), 47, lLive)
Probe(h, "Other columns", cRight + Chr(2) + Chr(2) + cRight + cEnter, RecNo(), 24, lLive)
IF !lLive
    Probe(h, "Custom columns", cRight + cEnter, RecNo(), 47, .F., .T.)
    Probe(h, "Hidden start", cEnter, 16, 47)
    SET FILTER TO QTY > 999
    GO TOP
    Probe(h, "Filtered empty", cEsc, RecNo(), 47)
    SET FILTER TO
    USE
    DbCreate("LEER.DBF", aFields)
    USE LEER
    Probe(h, "Empty DBF", cEsc, 1, 47)
ENDIF
USE
IF !lLive
    ProbeNoArea(h)
ENDIF
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, cKeys, nStart, nRight, lLive, lCustom)
LOCAL uReturn, cScreen, cRecord, cReturn, nKey, nRow, nCol, nStyle
GO nStart
CLS
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
@ 1, 2
IF lLive != .T.
    KEYBOARD cKeys
ENDIF
IF lCustom == .T.
    uReturn := DbEdit(3, 3, 8, nRight, {"LABEL", "QTY * 2", "ACTIVE"}, , , ;
        {"Artikel", "Menge", "Aktiv"}, "-", " : ")
ELSE
    uReturn := DbEdit(3, 3, 8, nRight)
ENDIF
nKey := LastKey()
nRow := Row()
nCol := Col()
nStyle := SetCursor()
cScreen := SaveScreen(3, 3, 8, nRight)
cRecord := Str(RecNo(), 2) + "|" + RTrim(FieldGet(1))
cReturn := IIf(ValType(uReturn) == "L", IIf(uReturn, "T", "F"), ValType(uReturn))
FWrite(h, cName + "|" + cReturn + "|" + cRecord + "|" + Str(nKey, 3) + "|" + ;
    Str(nRow, 2) + "|" + Str(nCol, 2) + "|" + Str(nStyle, 2) + "|" + ;
    IIf(Eof(), "E", "-") + IIf(Bof(), "B", "-") + "|" + ViewHex(cScreen) + Chr(13) + Chr(10))
IF lLive == .T.
    @ 10, 3 SAY "Record " + cRecord + " key " + Str(nKey, 3)
    Inkey(0)
ENDIF
RETURN

STATIC PROCEDURE ProbeNoArea(h)
LOCAL oOld := ErrorBlock({|e| Break(e)}), oErr, x
BEGIN SEQUENCE
    KEYBOARD Chr(27)
    x := DbEdit()
    FWrite(h, "No area|" + ValType(x) + Chr(13) + Chr(10))
RECOVER USING oErr
    FWrite(h, "No area|" + oErr:SubSystem + "|" + LTrim(Str(oErr:SubCode)) + "|" + oErr:Operation + Chr(13) + Chr(10))
END SEQUENCE
ErrorBlock(oOld)
RETURN

STATIC FUNCTION ViewHex(cView)
LOCAL cDigits := "0123456789ABCDEF", cHex := "", i, nByte, nHigh
FOR i := 1 TO Len(cView)
    nByte := Asc(SubStr(cView, i, 1))
    nHigh := Int(nByte / 16)
    cHex += SubStr(cDigits, nHigh + 1, 1) + SubStr(cDigits, nByte - nHigh * 16 + 1, 1)
NEXT
RETURN cHex
