#include "MEMOEDIT.CH"
#define K_F1 28
#define K_ALT_M 306

PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT"), cCR := Chr(13) + Chr(10)
LOCAL cSave := Chr(23), cEsc := Chr(27), cEnd := Chr(6), cDown := Chr(24)
LOCAL cText := "First note" + cCR + "Second line" + cCR + "Third" + cCR + "Fourth" + cCR + "Fifth"
DbCreate("NOTES.DBF", {{"NOTE","M",10,0}})
USE NOTES
APPEND BLANK
FieldPut(1, cText)
Probe(h, "Save memo", FieldGet(1), cEnd + "!" + cSave, lLive, .T., NIL)
Probe(h, "Discard memo", FieldGet(1), "X" + cEsc, lLive, .T., NIL)
Probe(h, "Browse memo", FieldGet(1), cDown + cDown + "X" + cEsc, lLive, .F., NIL)
Probe(h, "Callback memo", FieldGet(1), Chr(28) + "X" + Chr(28) + cSave, lLive, .T., "MemoKeys")
IF !lLive
    ReadInsert(.F.)
    Probe(h, "Tab overstrike", "abcdefgh", Chr(4) + Chr(9) + "X" + cSave, .F., .T., NIL)
    ReadInsert(.T.)
    Probe(h, "Tab insert", "abcdefgh", Chr(4) + Chr(9) + "X" + cSave, .F., .T., NIL)
    ReadInsert(.F.)
    Probe(h, "Within tab", "a" + Chr(9) + "def", Chr(4) + Chr(4) + "X" + cSave, .F., .T., NIL)
    Probe(h, "Backspace tab", "a" + Chr(9) + "def", Chr(4) + Chr(4) + Chr(8) + cSave, .F., .T., NIL)
    Probe(h, "Delete soft", "one two three four five", Chr(7) + cSave, .F., .T., NIL, 9)
    Probe(h, "Delete at soft break", "one two three four five", cEnd + Chr(7) + cSave, .F., .T., NIL, 9)
    Probe(h, "End plus right", "abcdefg", cEnd + Chr(4) + Chr(4) + "X" + cSave, .F., .T., NIL, 7)
    Probe(h, "Display only", "A" + Chr(9) + "B" + cCR + "C", cEsc, .F., .F., .F.)
    Probe(h, "Return and tab", "abcd", Chr(4) + Chr(13) + Chr(9) + "X" + cSave, .F., .T., NIL, 20, 3)
    Probe(h, "Insert and delete", "abcd", Chr(4) + Chr(22) + "X" + Chr(7) + cSave, .F., .T., NIL)
    Probe(h, "Line joins", "abc" + cCR + "def", cEnd + Chr(7) + cSave, .F., .T., NIL)
    Probe(h, "Backspace joins", "abc" + cCR + "def", cDown + Chr(8) + cSave, .F., .T., NIL)
    Probe(h, "Delete line", cText, cDown + Chr(25) + cSave, .F., .T., NIL)
    Probe(h, "Delete word", "a bc def", Chr(4) + Chr(4) + Chr(20) + cSave, .F., .T., NIL)
    Probe(h, "Initial wrap", "one two three four five", cSave, .F., .T., NIL, 9)
    Probe(h, "Wrap on entry", "one two", cEnd + " three" + cSave, .F., .T., NIL, 9)
    Probe(h, "Unwrap soft breaks", "aaa" + Chr(141) + Chr(10) + "bbb", cSave, .F., .T., NIL)
    Probe(h, "Initial position", cText, cSave, .F., .T., NIL, 20, 4, 4, 3, 2, 2)
    Probe(h, "Window position", cText, cSave, .F., .T., NIL, 20, 4, 2, 6, 1, 3)
    Probe(h, "Horizontal scroll", "012345678901234567890123456789012345", cEnd + cSave, .F., .T., NIL, 45)
    Probe(h, "Press right at end", "abc", cEnd + Chr(4) + "X" + cSave, .F., .T., NIL)
    Probe(h, "Press down at end", "abc", cEnd + cDown + "X" + cSave, .F., .T., NIL)
    Probe(h, "Overstrike return", "abc" + cCR + "def", Chr(4) + Chr(13) + "X" + cSave, .F., .T., NIL)
    Probe(h, "Insert return", "abc" + cCR + "def", Chr(4) + Chr(22) + Chr(13) + "X" + cSave, .F., .T., NIL)
    Probe(h, "Toggle wrap", "aaa bbb ccc", cSave, .F., .T., "MemoKeys", 5)
    Probe(h, "Toggle scroll", cText, cDown + cDown + cSave, .F., .T., "MemoKeys")
    Probe(h, "Save empty", NIL, cSave, .F., .T., NIL)
    Probe(h, "Browse save", cText, cDown + cSave, .F., .F., NIL)
    Probe(h, "Empty escape", "", cEsc, .F., .T., NIL)
    Probe(h, "Hard breaks", "a" + Chr(10) + "b" + Chr(13) + "c" + cCR, cSave, .F., .T., NIL)
    Probe(h, "Exact wrap", "abcdefghijklmno", cSave, .F., .T., NIL, 5)
    Probe(h, "Exact entry", "abcd", cEnd + "e" + cSave, .F., .T., NIL, 5)
    Probe(h, "Browse page", cText, Chr(3) + cEsc, .F., .F., NIL)
    Probe(h, "Vertical columns", "abcdefghij" + cCR + "a" + cCR + "abc", cEnd + cDown + "X" + cSave, .F., .T., NIL)
    Probe(h, "Editing scoreboard", cText, Chr(22) + "X" + cSave, .F., .T., NIL)
    Probe(h, "Callback actions", "one two three", Chr(28) + Chr(15) + Chr(20) + Chr(25) + ;
        Chr(2) + Chr(22) + cEsc, .F., .T., "MemoKeys")
    Probe(h, "Callback data", "test", Chr(15) + Chr(28) + cSave, .F., .T., "MemoKeys")
    Probe(h, "Readonly callback", cText, Chr(28) + "X" + cEsc, .F., .F., "MemoKeys")
ENDIF
USE
USE NOTES
FWrite(h, "Stored|" + HexText(FieldGet(1)) + cCR)
USE
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, cText, cKeys, lLive, lEdit, xCallback, nWidth, nTab, nRow, nCol, nWinRow, nWinCol)
MEMVAR pHandle, pCase, pInit
LOCAL cResult, cScreen
PRIVATE pHandle := h, pCase := cName, pInit := 0
CLS
Set(32, cName == "Editing scoreboard")
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
@ 1, 2
IF !lLive
    KEYBOARD "z"
    Inkey(0)
    KEYBOARD cKeys
ENDIF
FWrite(h, cName + Chr(13) + Chr(10))
cResult := MemoEdit(cText, 3, 3, 5, 24, lEdit, xCallback, nWidth, nTab, nRow, nCol, nWinRow, nWinCol)
cScreen := SaveScreen(3, 3, 5, 24)
IF cName == "Editing scoreboard"
    cScreen += SaveScreen(0, 60, 0, 79)
ENDIF
FWrite(h, "Result|" + HexText(cResult) + "|" + Str(LastKey(),3) + "|" + ;
    Str(Row(),2) + "|" + Str(Col(),2) + "|" + Str(SetCursor(),2) + "|" + cScreen + Chr(13) + Chr(10))
IF cName == "Save memo" .OR. cName == "Discard memo"
    FieldPut(1, cResult)
ENDIF
IF lLive
    @ 7, 3 SAY "Done " + Str(LastKey(),3)
    Inkey(0)
ENDIF
RETURN

FUNCTION MemoKeys(nMode, nRow, nCol)
MEMVAR pHandle, pCase, pInit
LOCAL nKey := LastKey(), nResult := ME_DEFAULT
IF nMode == ME_INIT
    pInit++
    IF pInit == 1 .AND. pCase == "Toggle wrap"
        nResult := ME_TOGGLEWRAP
    ELSEIF pInit == 1 .AND. pCase == "Toggle scroll"
        nResult := ME_TOGGLESCROLL
    ENDIF
ELSEIF nMode == ME_UNKEY .OR. nMode == ME_UNKEYX
    IF nKey == K_ALT_M
        nResult := ME_IGNORE
    ELSEIF nKey == 15 .AND. pCase == "Callback data"
        nResult := ME_DATA
    ELSEIF nKey == K_F1 .AND. pCase == "Callback actions"
        nResult := 4
    ELSEIF nKey == 15 .AND. pCase == "Callback actions"
        nResult := ME_IGNORE
    ELSEIF nKey == K_F1
        nResult := IIf(nMode == ME_UNKEY, ME_WORDRIGHT, ME_BOTTOMRIGHT)
    ENDIF
ENDIF
FWrite(pHandle, "Mode|" + Str(nMode,1) + "|" + Str(nRow,2) + "|" + Str(nCol,2) + "|" + ;
    Str(nKey,3) + "|" + Str(nResult,3) + Chr(13) + Chr(10))
RETURN nResult

STATIC FUNCTION HexText(cText)
LOCAL cHex := "0123456789ABCDEF", cResult := "", nByte, i
FOR i := 1 TO Len(cText)
    nByte := Asc(SubStr(cText,i,1))
    cResult += SubStr(cHex,Int(nByte/16)+1,1) + SubStr(cHex,Int(nByte%16)+1,1)
NEXT
RETURN cResult
