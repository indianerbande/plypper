PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), i
   FIELD CODE, QTY
   DbCreate("DATA", {{ "CODE", "C", 40, 0 }, { "QTY", "N", 5, 0 }})
   USE DATA
   Add("MID", -2)
   Add("ALFA", 0)
   Add("MID", 9)
   Add("MIDWEST", 9)
   Add("ZULU", -8)
   Add("DELTA", 5)
   FOR i := 1 TO 24
      Add("MID", 1)
   NEXT

   INDEX ON CODE TO BYCODE DESCENDING
   GO TOP
   Emit(n, "top")
   GO BOTTOM
   Emit(n, "bottom")
   SKIP -1
   Emit(n, "backward")
   SEEK "MID"
   Emit(n, "prefix")
   SKIP
   Emit(n, "first duplicate")
   SKIP
   Emit(n, "second duplicate")
   SEEK "MID" + Space(37)
   Emit(n, "exact duplicate")
   SEEK "MISS"
   Emit(n, "hard miss")
   SET SOFTSEEK ON
   SEEK "ZZZ"
   Emit(n, "soft above top")
   SEEK "MISS"
   Emit(n, "soft between")
   SEEK "AAA"
   Emit(n, "soft below bottom")
   SET SOFTSEEK OFF

   INDEX ON QTY TO BYQTY DESCENDING
   GO TOP
   Emit(n, "numeric top")
   SKIP
   Emit(n, "numeric duplicate")
   GO BOTTOM
   Emit(n, "numeric bottom")
   SEEK -2
   Emit(n, "negative exact")
   SET SOFTSEEK ON
   SEEK -3
   Emit(n, "negative soft")
   SET SOFTSEEK OFF

   INDEX ON CODE TO BYUNIQ UNIQUE DESCENDING
   SEEK "MID" + Space(37)
   Emit(n, "unique winner")
   SKIP
   Emit(n, "next unique")
   USE
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Add(cCode, nQty)
   APPEND BLANK
   REPLACE CODE WITH cCode, QTY WITH nQty
   RETURN

PROCEDURE Emit(n, cLabel)
   FWrite(n, cLabel + "=" + LTrim(Str(RecNo())) + "/" + RTrim(FieldGet(1)) + "/" + LTrim(Str(FieldGet(2))) + "/" + Iif(Eof(), "E", "-") + Iif(Found(), "F", "-") + Chr(13) + Chr(10))
   RETURN
