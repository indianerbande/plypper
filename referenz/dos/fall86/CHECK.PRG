PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), nTop := 4, nLeft := 5
SET COLOR TO W/N
CLS
@ 5, 6 SAY "outside"
@ 6, 8 SAY "inside"
@ 11, 12
SET COLOR TO R+/W
@ nTop + 1, nLeft + 1, 8, 15 BOX "12345678"
Dump(h, "outline", 5, 6, 8, 15)
@ 5, 6, 8, 15 BOX "12345678." COLOR "G+/B"
Dump(h, "fill with explicit color", 5, 6, 8, 15)
SET COLOR TO RB+/BG
@ 6, 8 CLEAR TO 7, 12
Dump(h, "clear interior", 5, 6, 8, 15)
@ 7, 9 CLEAR TO 7, 9
Dump(h, "clear cell", 7, 8, 7, 10)
@ 8, 6, 8, 15 BOX "12345678."
Dump(h, "box one row", 8, 6, 8, 15)
@ 4, 5, 8, 5 BOX "12345678."
Dump(h, "box one column", 4, 5, 8, 5)
@ 4, 5, 4, 5 BOX "12345678."
Dump(h, "box one cell", 4, 5, 4, 5)
@ 4, 6, 6, 9 BOX "ab"
Dump(h, "short frame", 4, 6, 6, 9)
@ 4, 6, 6, 9 BOX ""
Dump(h, "empty frame", 4, 6, 6, 9)
@ 8, 8, 6, 5 BOX "12345678."
Dump(h, "reversed box", 6, 5, 8, 8)
@ 7, 8 CLEAR TO 6, 6
Dump(h, "reversed clear", 6, 5, 8, 8)
@ 23, 77, 26, 81 BOX "12345678."
Dump(h, "clipped box", 23, 77, 24, 79)
@ 23, 78 CLEAR TO 26, 81
Dump(h, "clipped clear", 23, 77, 24, 79)
@ -1, -2, 2, 2 BOX "12345678."
Dump(h, "negative box top left", 0, 0, 2, 2)
@ -1, -2 CLEAR TO 1, 1
Dump(h, "negative clear top left", 0, 0, 2, 2)
@ 24, 79, 26, 81 BOX "12345678."
Dump(h, "bottom right box cursor", 24, 79, 24, 79)
@ 1, 20, 3, 24 BOX 1
Dump(h, "numeric frame", 1, 20, 3, 24)
@ 1, 20, 3, 24 BOX 2 COLOR 31
Dump(h, "double frame with numeric color", 1, 20, 3, 24)
@ 1, 20, 3, 24 BOX 0 COLOR "B/N,G/N"
Dump(h, "other numeric frame and color list", 1, 20, 3, 24)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Dump(h, cLabel, nTop, nLeft, nBottom, nRight)
LOCAL cRegion := SaveScreen(nTop, nLeft, nBottom, nRight), i
LOCAL cLine := ""
FWrite(h, cLabel + ":" + LTrim(Str(Row())) + "," + LTrim(Str(Col())) + Chr(13) + Chr(10))
FOR i := 1 TO Len(cRegion) STEP 2
    cLine += StrZero(Asc(SubStr(cRegion, i, 1)), 3) + "/" + StrZero(Asc(SubStr(cRegion, i + 1, 1)), 3) + " "
    IF ((i + 1) / 2) % (nRight - nLeft + 1) == 0
        FWrite(h, RTrim(cLine) + Chr(13) + Chr(10))
        cLine := ""
    ENDIF
NEXT
RETURN
