PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT")
   FIELD CODE, QTY
   USE DATA INDEX BYCODE, BYQTY, BYUNIQ
   GO 2
   REPLACE CODE WITH "AAAA", QTY WITH -1
   COMMIT
   REPLACE CODE WITH "MID", QTY WITH 9
   IF LastRec() == 30
      APPEND BLANK
      REPLACE CODE WITH "ZEBRA", QTY WITH 12
   ENDIF
   COMMIT
   Scan(n, "updated")
   USE
   USE DATA INDEX BYCODE, BYQTY, BYUNIQ
   Scan(n, "persisted")
   REINDEX
   Scan(n, "reindexed")
   USE
   USE DATA INDEX BYCODE, BYQTY, BYUNIQ
   Scan(n, "reopened")
   USE
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Scan(n, cLabel)
   LOCAL i, j
   FOR i := 1 TO 3
      SET ORDER TO i
      GO TOP
      FOR j := 1 TO 5
         Emit(n, cLabel)
         SKIP
      NEXT
      GO BOTTOM
      Emit(n, cLabel)
      IF i < 3
         GO 2
         SKIP -1
         Emit(n, cLabel + " previous")
      ENDIF
   NEXT
   RETURN

PROCEDURE Emit(n, cLabel)
   FWrite(n, cLabel + "/" + LTrim(Str(IndexOrd())) + "=" + LTrim(Str(RecNo())) + "/" + RTrim(FieldGet(1)) + "/" + LTrim(Str(FieldGet(2))) + Chr(13) + Chr(10))
   RETURN
