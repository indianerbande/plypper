PROCEDURE Main
LOCAL n, h, i, screen, key
h := FCreate("RESULT.TXT")
FOR i := 1 TO 17
    CLS
    SET COLOR TO W/N,N/W
    SET WRAP OFF
    @ 3, 4 PROMPT " Apple "
    @ 5, 9 PROMPT " Banana "
    @ 7, 4 PROMPT " Cherry "
    n := 2
    DO CASE
    CASE i == 1
        KEYBOARD Chr(13)
    CASE i == 2
        KEYBOARD Chr(5) + Chr(13)
    CASE i == 3
        KEYBOARD Chr(24) + Chr(24) + Chr(13)
    CASE i == 4
        KEYBOARD Chr(27)
    CASE i == 5
        KEYBOARD "c"
    CASE i == 6
        KEYBOARD Chr(6) + Chr(13)
    CASE i == 7
        n := 0
        KEYBOARD Chr(13)
    CASE i == 8
        n := 9
        KEYBOARD Chr(13)
    CASE i == 9
        n := "x"
        KEYBOARD Chr(13)
    CASE i == 10
        KEYBOARD Chr(4) + Chr(13)
    CASE i == 11
        KEYBOARD Chr(19) + Chr(13)
    CASE i == 12
        KEYBOARD Chr(9) + Chr(13)
    CASE i == 13
        KEYBOARD Chr(1) + Chr(13)
    CASE i == 14
        n := 1
        SET WRAP ON
        KEYBOARD Chr(5) + Chr(13)
    CASE i == 15
        n := 2.75
        KEYBOARD Chr(13)
    CASE i == 16
        KEYBOARD Chr(18)
    CASE i == 17
        KEYBOARD Chr(3)
    ENDCASE
    MENU TO n
    screen := SaveScreen(3, 4, 7, 16)
    FWrite(h, Str(i) + Str(n) + Str(Row()) + Str(Col()) + Str(LastKey()) + ;
        Str(Asc(SubStr(screen, 2, 1))) + Str(Asc(SubStr(screen, 64, 1))) + ;
        Str(Asc(SubStr(screen, 106, 1))) + Chr(13) + Chr(10))
NEXT
MENU TO n
FWrite(h, "empty" + Str(n) + Chr(13) + Chr(10))
CLS
@ 4, 9
FWrite(h, "position" + Str(Row()) + Str(Col()) + Chr(13) + Chr(10))
KEYBOARD "x"
WAIT
screen := SaveScreen(5, 0, 5, 28)
FWrite(h, "wait" + Str(Row()) + Str(Col()) + Str(LastKey()) + Cells(screen) + Chr(13) + Chr(10))
KEYBOARD Chr(27)
WAIT "Ready" TO key
screen := SaveScreen(6, 0, 6, 4)
FWrite(h, "wait" + Str(Row()) + Str(Col()) + Str(LastKey()) + ;
    Str(Len(key)) + Str(Asc(key)) + Cells(screen) + Chr(13) + Chr(10))
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Cells(screen)
LOCAL result := "", i
FOR i := 1 TO Len(screen) STEP 2
    result += SubStr(screen, i, 1)
NEXT
RETURN result
