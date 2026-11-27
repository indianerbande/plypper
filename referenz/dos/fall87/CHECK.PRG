PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT")
LOCAL aLong[120], i
LOCAL aItems := {"Alpha one with a long label", "Beta locked", "Gamma three", ;
    "Alpha four", "Delta locked", "Epsilon six", "Zeta seven", "Alpha locked", ;
    "Eta nine", "Theta ten", "Iota eleven", "Alpha twelve", "Kappa locked", ;
    "Lambda fourteen", "Mu fifteen", "Alpha sixteen", "Nu seventeen", "Xi locked"}
LOCAL aEnabled := {.T., .F., .T., .T., .F., .T., .T., .F., .T., .T., .T., .T., .F., .T., .T., .T., .T., .F.}
LOCAL cDown := Chr(24), cUp := Chr(5), cEnter := Chr(13), cEsc := Chr(27)
LOCAL cPageDown := Chr(3), cPageUp := Chr(18), cHome := Chr(1), cEnd := Chr(6)

Probe(h, "Skip locked", aItems, aEnabled, cDown + cDown + cEnter, NIL, NIL, lLive)
Probe(h, "Page and select", aItems, aEnabled, cPageDown + cPageDown + cDown + cEnter, NIL, NIL, lLive)
Probe(h, "End and abort", aItems, aEnabled, cEnd + cUp + cEsc, NIL, NIL, lLive)
Probe(h, "Window controls", aItems, aEnabled, Chr(29) + Chr(23) + Chr(31) + Chr(30) + cEnter, 12, 2, lLive)
IF !lLive
    Probe(h, "Default", aItems, aEnabled, cEnter)
    Probe(h, "Up at start", aItems, aEnabled, cUp + cEnter)
    Probe(h, "Down at end", aItems, aEnabled, cEnd + cDown + cEnter)
    Probe(h, "Page down", aItems, aEnabled, cPageDown + cEnter)
    Probe(h, "Page down locked", aItems, aEnabled, cPageDown + cEnter, 3)
    Probe(h, "Page up", aItems, aEnabled, cPageUp + cEnter, 12, 2)
    Probe(h, "Page up locked", aItems, aEnabled, cPageUp + cEnter, 10, 2)
    Probe(h, "End", aItems, aEnabled, cEnd + cEnter)
    Probe(h, "End home", aItems, aEnabled, cEnd + cHome + cEnter)
    Probe(h, "Window end", aItems, aEnabled, Chr(23) + cEnter)
    Probe(h, "Window home", aItems, aEnabled, Chr(29) + cEnter, 12, 2)
    Probe(h, "Control pages", aItems, aEnabled, Chr(30) + Chr(31) + cEnter)
    Probe(h, "Control page down", aItems, aEnabled, Chr(30) + cEnter, 4)
    Probe(h, "Initial disabled", aItems, aEnabled, cEnter, 8, 3)
    Probe(h, "Initial outside", aItems, aEnabled, cEnter, 24, 4)
    Probe(h, "Initial near end", aItems, aEnabled, cEnter, 16)
    Probe(h, "Initial explicit row", aItems, aEnabled, cEnter, 12, 3)
    Probe(h, "Initial row outside", aItems, aEnabled, cEnter, 12, 8)
    Probe(h, "Initial row before list", aItems, aEnabled, cEnter, 3, 4)
    Probe(h, "First letter", aItems, aEnabled, "aaa" + cEnter)
    Probe(h, "First letter wraps", aItems, aEnabled, "a" + cEnter, 16)
    Probe(h, "Unknown key", aItems, aEnabled, "q" + cEnter)
    Probe(h, "Left abort", aItems, aEnabled, Chr(19))
    Probe(h, "Right abort", aItems, aEnabled, Chr(4))
    Probe(h, "Short flag array", {"Alpha", "Beta", "Gamma"}, {.F.}, cEnter + cEsc)
    Probe(h, "Scalar false", aItems, .F., cEsc)
    Probe(h, "All array false", {"Disabled", "Inert"}, {.F., .F.}, cEsc)
    Probe(h, "Macro flags", {"Alpha", "Beta", "Gamma"}, {".F.", ".T.", .T.}, cEnter)
    Probe(h, "Short list", {"Alpha", "Beta"}, NIL, cEnd + cEnter)
    Probe(h, "Null row", {"Alpha", "", "Gamma"}, NIL, cEnd + cEnter + cEsc)
    Probe(h, "Empty list", {}, NIL, cEsc)
    FOR i := 1 TO Len(aLong)
        aLong[i] := "Row " + Str(i, 3)
    NEXT
    Probe(h, "Long list", aLong, NIL, cEnd + cUp + cEnter, 110, 2)
ENDIF
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, aItems, xEnabled, cKeys, nInitial, nScreenRow, lLive)
LOCAL n, cView
CLS
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
@ 7, 5 SAY "Underlying row" COLOR "B/W"
@ 1, 2
IF lLive != .T.
    KEYBOARD cKeys
ENDIF
n := AChoice(3, 5, 7, 18, aItems, xEnabled, , nInitial, nScreenRow)
cView := SaveScreen(3, 5, 7, 18)
FWrite(h, cName + "|" + Str(n, 3) + "|" + Str(Row(), 2) + "|" + Str(Col(), 2) + "|" + ;
    Str(LastKey(), 3) + "|" + Str(SetCursor(), 2) + "|" + HexView(cView) + Chr(13) + Chr(10))
IF lLive == .T.
    @ 10, 5 SAY "Result " + Str(n, 3)
    Inkey(0)
ENDIF
RETURN

STATIC FUNCTION HexView(cView)
LOCAL cDigits := "0123456789ABCDEF", cHex := "", i, nByte, nHigh
FOR i := 1 TO Len(cView)
    nByte := Asc(SubStr(cView, i, 1))
    nHigh := Int(nByte / 16)
    cHex += SubStr(cDigits, nHigh + 1, 1) + SubStr(cDigits, nByte - nHigh * 16 + 1, 1)
NEXT
RETURN cHex
