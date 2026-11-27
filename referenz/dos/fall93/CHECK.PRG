PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), aItems := {"Alpha", "Beta", "Bravo", "Delta", "Echo", "Foxtrot", "Golf"}
IF File("LIVE.TXT")
    Probe(h, "scroll", 3, aItems, NIL)
    Probe(h, "escape", 2, aItems, NIL)
    Probe(h, "adjacent field", 1, aItems, NIL)
ELSE
    Buffered(h, aItems)
ENDIF
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Buffered(h, aItems)
Probe(h, "default color", 1, aItems, Chr(28) + Chr(13))
Probe(h, "initial", 2, aItems, Chr(13))
Probe(h, "down", 2, aItems, Chr(24) + Chr(13))
Probe(h, "escape", 2, aItems, Chr(24) + Chr(27))
Probe(h, "up", 1, aItems, Chr(5) + Chr(13))
Probe(h, "letter", 1, aItems, "B" + Chr(13))
Probe(h, "repeat letter", 1, aItems, "BB" + Chr(13))
Probe(h, "page", 1, aItems, Chr(3) + Chr(13))
Probe(h, "end", 1, aItems, Chr(6) + Chr(13))
Probe(h, "home", 6, aItems, Chr(1) + Chr(13))
Probe(h, "tab", 1, aItems, Chr(24) + Chr(9) + Chr(13))
Probe(h, "zero", 0, aItems, Chr(13))
Probe(h, "out of range", 100, aItems, Chr(13))
Probe(h, "character", "Beta", aItems, Chr(24) + Chr(13))
Probe(h, "scroll", 3, aItems, Chr(28) + Chr(24) + Chr(28) + Chr(24) + Chr(28) + Chr(13))
Probe(h, "back scroll", 5, aItems, Chr(28) + Chr(5) + Chr(28) + Chr(5) + Chr(28) + Chr(13))
Probe(h, "changed back", 2, aItems, Chr(24) + Chr(5) + Chr(13))
Probe(h, "letter wraps", 4, aItems, "b" + Chr(13))
Probe(h, "zero down", 0, aItems, Chr(28) + Chr(24) + Chr(28) + Chr(13))
Probe(h, "item data", "code2", {{"First", "code1"}, {"Second", "code2"}, {"Third", "code3"}}, Chr(24) + Chr(13))
Probe(h, "missing character", "None", aItems, Chr(28) + Chr(24) + Chr(13))
Probe(h, "cut off caption", 1, {"Longer than the available space"}, Chr(28) + Chr(13))
Probe(h, "disabled", 1, aItems, Chr(13))
Probe(h, "validation", 1, aItems, Chr(24) + Chr(13) + Chr(24) + Chr(13))
Probe(h, "adjacent field", 1, aItems, Chr(24) + Chr(9) + "Z" + Chr(13))
Probe(h, "page up", 5, aItems, Chr(18) + Chr(13))
Probe(h, "control end", 1, aItems, Chr(23) + Chr(13))
Probe(h, "control home", 5, aItems, Chr(29) + Chr(13))
Probe(h, "left and right", 1, aItems, Chr(19) + Chr(4) + Chr(13))
Probe(h, "escape off", 1, aItems, Chr(24) + Chr(27) + Chr(24) + Chr(13))
EmptyList(h)
RETURN

STATIC PROCEDURE Probe(h, cName, xPick, aItems, cKeys)
LOCAL GetList := {}, cCR := Chr(13) + Chr(10), cOther := "  "
CLS
IF cName != "default color"
    SET COLOR TO W+/N,GR+/B,,,R/N
ENDIF
Set(28, cName != "escape off")
IF cName == "cut off caption"
    @ 3, 4, 7, 16 GET xPick LISTBOX aItems CAPTION "&Choices" COLOR "B/N,G/N,BG/N,R/N,RB/N,GR/N,W/N"
ELSEIF cName == "default color"
    @ 3, 4, 7, 16 GET xPick LISTBOX aItems CAPTION "&Go"
ELSE
    @ 3, 4, 7, 16 GET xPick LISTBOX aItems WHEN cName != "disabled" VALID CheckPick(h, cName, xPick)
ENDIF
IF cName == "adjacent field" .OR. cName == "disabled"
    @ 9, 4 GET cOther
ENDIF
FWrite(h, cName + cCR)
FWrite(h, "Before|" + Str(Row(),2) + "," + Str(Col(),2) + "|" + SaveScreen(3,4,7,16) + cCR)
IF cName == "cut off caption" .OR. cName == "default color"
    FWrite(h, "Caption|" + SaveScreen(3,0,3,3) + cCR)
ENDIF
SetKey(28, {|| Snapshot(h, xPick)})
IF cKeys != NIL
    KEYBOARD cKeys
ENDIF
READ
SetKey(28, NIL)
FWrite(h, "After|" + Value(xPick) + "|" + Str(LastKey(),3) + "|" + IIf(Updated(),"T","F") + "|" + ;
    Str(Row(),2) + "," + Str(Col(),2) + "|" + cOther + "|" + SaveScreen(3,4,7,16) + cCR)
IF cKeys == NIL
    @ 11, 4 SAY "Enter: next case"
    Inkey(0)
ENDIF
RETURN

STATIC FUNCTION Value(xValue)
DO CASE
CASE ValType(xValue) == "N"
    RETURN "N:" + LTrim(Str(xValue))
CASE ValType(xValue) == "C"
    RETURN "C:" + xValue
ENDCASE
RETURN ValType(xValue)

STATIC FUNCTION Snapshot(h, xPick)
FWrite(h, "Focus|" + Value(xPick) + "|" + Str(Row(),2) + "," + Str(Col(),2) + "|" + ;
    Str(SetCursor(),2) + "|" + SaveScreen(3,4,7,16) + Chr(13) + Chr(10))
RETURN NIL

STATIC FUNCTION CheckPick(h, cName, xPick)
IF cName == "validation"
    FWrite(h, "Valid|" + Value(xPick) + Chr(13) + Chr(10))
    RETURN xPick == 3
ENDIF
RETURN .T.

STATIC PROCEDURE EmptyList(h)
LOCAL GetList := {}, nPick := 1, oError, bOriginal := ErrorBlock({|e| Break(e)})
BEGIN SEQUENCE
    @ 3, 4, 7, 16 GET nPick LISTBOX {}
RECOVER USING oError
    FWrite(h, "Empty|" + oError:operation + "|" + LTrim(Str(oError:subCode)) + Chr(13) + Chr(10))
END SEQUENCE
ErrorBlock(bOriginal)
RETURN
