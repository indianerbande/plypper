#include "DBEDIT.CH"

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT"), i
LOCAL aFields := {{"CODE", "C", 4, 0}, {"LABEL", "C", 12, 0}, {"QTY", "N", 6, 1}}
LOCAL cUp := Chr(5), cDown := Chr(24), cRight := Chr(4), cEnter := Chr(13), cEsc := Chr(27)
DbCreate("STOCK.DBF", aFields)
USE STOCK
FOR i := 1 TO 12
    APPEND BLANK
    REPLACE CODE WITH "K" + Str(i, 2), LABEL WITH "Artikel " + Str(i, 2), QTY WITH i * 1.5
NEXT

Probe(h, "Choose column", 1, "x" + cDown + cRight + cEnter, lLive)
Probe(h, "Refresh stock", 3, cRight + cRight + "r" + cDown + cEsc, lLive)
IF !lLive
    Probe(h, "Initial idle", 2, NIL)
    Probe(h, "Hit top", 1, cUp + cUp + cEnter)
    Probe(h, "Hit bottom", 12, cDown + cDown + cEsc)
    Probe(h, "Idle after top", 1, cUp)
    Probe(h, "Idle after bottom", 12, cDown)
    Probe(h, "Top followed by right", 1, cUp + cRight)
    Probe(h, "Continue Enter", 1, cEnter + cDown + cEsc)
    Probe(h, "Continue key", 1, "x" + cDown + cEnter)
    Probe(h, "Refresh move", 3, cRight + "r" + cEnter)
    Probe(h, "Refresh and idle", 3, "r")
    Probe(h, "Refresh from idle", 3, NIL)
    Probe(h, "Move without refresh", 3, "r" + cDown + cEnter)
    Probe(h, "Move inside page", 3, "r" + cEnter)
    Probe(h, "Refresh same row", 1, cDown + "r" + cEnter)
    Probe(h, "Change without refresh", 1, cDown + "r" + cEnter)
    Probe(h, "Abort moves", 1, cEnter)
    Probe(h, "Invalid action", 1, "x" + cEsc)
    Probe(h, "Nil action", 1, "x" + cEsc)
    Probe(h, "Fraction action", 1, "x" + cEsc)
    Probe(h, "Fraction abort", 1, "x" + cEsc)
    Probe(h, "Append at bottom", 12, cDown)
ENDIF
USE

DbCreate("EMPTY.DBF", aFields)
USE EMPTY
IF !lLive
    Probe(h, "Empty abort", 1, NIL)
    Probe(h, "Empty pending", 1, cDown + cEsc)
ENDIF
Probe(h, "Fill empty", 1, "r" + cEnter, lLive)
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, nStart, cKeys, lLive)
MEMVAR pHandle, pCase, pCalls, pLive, pAppended
LOCAL x, cScreen
PRIVATE pHandle := h, pCase := cName, pCalls := 0, pLive := lLive, pAppended := .F.
GO nStart
CLS
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
@ 1, 2
IF lLive != .T.
    KEYBOARD "z"
    Inkey(0)
    IF ValType(cKeys) == "C"
        KEYBOARD cKeys
    ENDIF
ENDIF
FWrite(h, cName + Chr(13) + Chr(10))
x := DbEdit(3, 3, 8, 39, NIL, "traceEdit")
cScreen := SaveScreen(3, 3, 8, 39)
FWrite(h, "Result|" + IIf(x, "T", "F") + "|" + Str(RecNo(), 2) + "|" + ;
    Str(LastKey(), 3) + "|" + Str(Row(), 2) + "|" + Str(Col(), 2) + "|" + Str(SetCursor(), 2) + "|" + ;
    IIf(Bof(), "B", "-") + IIf(Eof(), "E", "-") + "|" + cScreen + Chr(13) + Chr(10))
IF lLive == .T.
    @ 10, 3 SAY "Record " + Str(RecNo(), 2) + " key " + Str(LastKey(), 3)
    Inkey(0)
ENDIF
RETURN

FUNCTION TraceEdit(nMode, nColumn)
MEMVAR pHandle, pCase, pCalls, pLive, pAppended
LOCAL nKey := LastKey(), nAction := DE_CONT, nRecord := RecNo(), nRow := Row(), nCol := Col()
LOCAL nColor := Asc(SubStr(SaveScreen(nRow, nCol, nRow, nCol), 2, 1))
LOCAL cFlags := IIf(Bof(), "B", "-") + IIf(Eof(), "E", "-")
pCalls += 1
DO CASE
CASE pCalls > 16
    nAction := DE_ABORT
CASE nMode == DE_EMPTY .AND. pCase == "Empty abort"
    nAction := DE_ABORT
CASE nMode == DE_HITBOTTOM .AND. pCase == "Append at bottom" .AND. !pAppended
    AddItem()
    pAppended := .T.
    nAction := DE_REFRESH
CASE nMode == DE_IDLE .AND. pCase == "Refresh from idle" .AND. pCalls == 1
    GO 9
    nAction := DE_REFRESH
CASE nMode != DE_EXCEPT .AND. (pCase == "Initial idle" .OR. pCase == "Idle after top" .OR. ;
        pCase == "Idle after bottom" .OR. pCase == "Refresh and idle" .OR. pCase == "Refresh from idle" .OR. ;
        pCase == "Append at bottom" .OR. pCase == "Top followed by right")
    nAction := DE_ABORT
CASE nMode == DE_EXCEPT
    DO CASE
    CASE nKey == 27 .OR. (nKey == 13 .AND. pCase != "Continue Enter")
        IF pCase == "Abort moves"
            GO 9
        ENDIF
        nAction := DE_ABORT
    CASE nKey == Asc("r")
        DO CASE
        CASE pCase == "Refresh stock" .OR. pCase == "Refresh same row"
            FieldPut(3, 99.5)
        CASE pCase == "Change without refresh"
            FieldPut(3, 87.5)
        CASE pCase == "Move inside page"
            GO 4
        CASE pCase == "Fill empty"
            AddItem()
        OTHERWISE
            GO 9
        ENDCASE
        nAction := IIf(pCase == "Move without refresh" .OR. pCase == "Move inside page" .OR. ;
            pCase == "Change without refresh", DE_CONT, DE_REFRESH)
    CASE nKey == Asc("x") .AND. pCase == "Invalid action"
        nAction := 9
    CASE nKey == Asc("x") .AND. pCase == "Nil action"
        nAction := NIL
    CASE nKey == Asc("x") .AND. pCase == "Fraction action"
        nAction := 1.8
    CASE nKey == Asc("x") .AND. pCase == "Fraction abort"
        nAction := 0.8
    ENDCASE
ENDCASE
FWrite(pHandle, Str(nMode, 2) + "|" + Str(nColumn, 2) + "|" + Str(nKey, 3) + "|" + ;
    Str(nRecord, 2) + "|" + Str(nRow, 2) + "|" + Str(nCol, 2) + "|" + ;
    Str(SetCursor(), 2) + "|" + Str(nColor, 3) + "|" + cFlags + "|" + ;
    IIf(nAction == NIL, "NIL", Str(nAction, 4, 1)) + Chr(13) + Chr(10))
IF pLive == .T.
    @ 1, 0 SAY "Mode" + Str(nMode, 2) + " column" + Str(nColumn, 2)
ENDIF
RETURN nAction

STATIC PROCEDURE AddItem()
APPEND BLANK
REPLACE CODE WITH "NEW", LABEL WITH "Nachtrag", QTY WITH 42.5
RETURN
