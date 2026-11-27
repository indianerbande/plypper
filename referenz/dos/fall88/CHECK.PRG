#include "ACHOICE.CH"

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT")
LOCAL aItems := {"Alpha one", "Beta locked", "Gamma three", "Alpha four", ;
    "Delta five", "Zeta six", "Alpha seven", "Eta eight"}
LOCAL aEnabled := {.T., .F., .T., .T., .T., .T., .T., .T.}
LOCAL aLocked := {.F., .F., .F., .F., .F., .F., .F., .F.}
LOCAL cUp := Chr(5), cDown := Chr(24), cEnter := Chr(13), cEsc := Chr(27)

Probe(h, "Navigation", aItems, aEnabled, cUp + cDown + "aa" + cEnter, lLive)
Probe(h, "Cancel", aItems, aEnabled, Chr(3) + Chr(1) + cEsc, lLive)
Probe(h, "Redraw", aItems, aEnabled, "r" + cDown + cEnter, lLive)
IF !lLive
    Probe(h, "Hit bottom", aItems, aEnabled, Chr(30) + cDown + cEnter)
    Probe(h, "All locked", aItems, .F., cEsc)
    Probe(h, "Empty", {}, NIL, cEsc)
    Probe(h, "No item select", aItems, .F., cEsc)
    Probe(h, "No item cont", aItems, .F., cEsc)
    Probe(h, "No item goto", aItems, .F., cEsc)
    Probe(h, "Idle abort", aItems, aEnabled, cDown)
    Probe(h, "Idle select", aItems, aEnabled, cDown)
    Probe(h, "Continue Enter", aItems, aEnabled, cEnter + cDown + cEsc)
    Probe(h, "Unknown letter", aItems, aEnabled, "q" + cEnter)
    Probe(h, "Pass arrows", aItems, aEnabled, Chr(19) + Chr(4) + Chr(1) + Chr(6) + cEnter)
    Probe(h, "Invalid action", aItems, aEnabled, "x" + cEsc)
    Probe(h, "Nil action", aItems, aEnabled, "x" + cEsc)
    Probe(h, "Fraction action", aItems, aEnabled, "x" + cEsc)
    Probe(h, "Top select", aItems, aEnabled, cUp + cEsc)
    Probe(h, "Continue change", aItems, aEnabled, "r" + cDown + cEnter)
    Probe(h, "No item redraw", aItems, .F., cEsc)
    Probe(h, "Redraw disabled", aItems, aEnabled, "s" + cEnter)
    Probe(h, "Redraw all locked", aItems, aEnabled, "s" + cEnter)
    Probe(h, "No item unlock", aItems, aLocked, cEnter)
ENDIF
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, aItems, xEnabled, cKeys, lLive)
MEMVAR pHandle, pCase, pCalls, pItems, pAllowed, pLive
LOCAL nChoice, cScreen
PRIVATE pHandle := h, pCase := cName, pCalls := 0
PRIVATE pItems := AClone(aItems), pAllowed := xEnabled, pLive := lLive
IF ValType(xEnabled) == "A"
    pAllowed := AClone(xEnabled)
ENDIF
FWrite(h, cName + Chr(13) + Chr(10))
CLS
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
KEYBOARD "z"
Inkey(0)
IF lLive != .T. .AND. cKeys != NIL
    KEYBOARD cKeys
ENDIF
nChoice := AChoice(3, 5, 6, 16, pItems, pAllowed, "traceMenu")
cScreen := SaveScreen(3, 5, 6, 16)
FWrite(h, "Result" + Str(nChoice, 3) + "|" + Str(Row(), 2) + "|" + Str(Col(), 2) + ;
    "|" + Str(LastKey(), 3) + "|" + Str(SetCursor(), 2) + "|" + cScreen + Chr(13) + Chr(10))
IF lLive == .T.
    @ 10, 5 SAY "Result" + Str(nChoice, 3)
    Inkey(0)
ENDIF
RETURN

FUNCTION TraceMenu(nMode, nItem, nScreenRow)
MEMVAR pHandle, pCase, pCalls, pItems, pAllowed, pLive
LOCAL nKey := LastKey(), nAction := AC_CONT
pCalls += 1
DO CASE
CASE pCalls > 16
    nAction := AC_ABORT
CASE nMode == AC_NOITEM
    DO CASE
    CASE pCase == "No item select"
        nAction := AC_SELECT
    CASE pCase == "No item cont"
        nAction := AC_CONT
    CASE pCase == "No item goto"
        nAction := AC_GOTO
    CASE pCase == "No item redraw"
        nAction := AC_REDRAW
    CASE pCase == "No item unlock"
        pAllowed[2] := .T.
        nAction := AC_REDRAW
    OTHERWISE
        nAction := AC_ABORT
    ENDCASE
CASE nMode == AC_IDLE .AND. pCase == "Idle abort"
    nAction := AC_ABORT
CASE nMode == AC_IDLE .AND. pCase == "Idle select"
    nAction := AC_SELECT
CASE nMode == AC_HITTOP .AND. pCase == "Top select"
    nAction := AC_SELECT
CASE nMode == AC_EXCEPT
    DO CASE
    CASE nKey == 27
        nAction := AC_ABORT
    CASE nKey == 13 .AND. pCase != "Continue Enter"
        nAction := AC_SELECT
    CASE nKey == Asc("x") .AND. pCase == "Invalid action"
        nAction := 9
    CASE nKey == Asc("x") .AND. pCase == "Nil action"
        nAction := NIL
    CASE nKey == Asc("x") .AND. pCase == "Fraction action"
        nAction := 1.8
    CASE nKey == Asc("r")
        pItems[2] := "Beta open"
        pAllowed[2] := .T.
        nAction := IIf(pCase == "Redraw", AC_REDRAW, AC_CONT)
    CASE nKey == Asc("s")
        IF pCase == "Redraw all locked"
            AFill(pAllowed, .F.)
        ELSE
            pAllowed[nItem] := .F.
        ENDIF
        nAction := AC_REDRAW
    CASE nKey == Asc("a") .OR. nKey == Asc("q")
        nAction := AC_GOTO
    ENDCASE
ENDCASE
FWrite(pHandle, Str(nMode, 2) + "|" + Str(nItem, 3) + "|" + Str(nScreenRow, 3) + "|" + ;
    Str(nKey, 3) + "|" + Str(Row(), 2) + "|" + Str(Col(), 2) + "|" + Str(SetCursor(), 2) + ;
    "|" + Str(Asc(SubStr(SaveScreen(3 + nScreenRow, 5, 3 + nScreenRow, 5), 2, 1)), 3) + ;
    "|" + IIf(nAction == NIL, "NIL", Str(nAction, 4, 1)) + Chr(13) + Chr(10))
IF pLive == .T.
    @ 1, 0 SAY "Mode" + Str(nMode, 2) + " item" + Str(nItem, 3)
ENDIF
RETURN nAction
