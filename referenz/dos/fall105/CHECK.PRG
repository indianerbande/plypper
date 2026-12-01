PROCEDURE Main
   LOCAL hOut := FCreate("RESULT.TXT"), nLocal := 99
   MEMVAR CNAME, QTY, ACTIVE, BDAY, GONE, FRESH, LONGERVARNAME, EEMPTY, NILVAL
   PUBLIC CNAME := "Text" + Chr(0) + " Bytes", ACTIVE := .T., GONE := 27
   PRIVATE QTY := -12.35, BDAY := CToD("12/01/26"), LONGERVARNAME := 1, EEMPTY := "", NILVAL := NIL
   SAVE TO ALLVARS ALL
   SAVE TO LIKEVAR ALL LIKE C*
   SAVE TO EXCEPT ALL EXCEPT C*
   SAVE TO SELECTED
   SAVE TO NOVARS ALL LIKE ZZ*
   PUBLIC FRESH := 42
   CNAME := "changed"
   RESTORE FROM LIKEVAR ADDITIVE
   FWrite(hOut, CNAME + " " + LTrim(Str(FRESH)) + Chr(13)+Chr(10))
   RESTORE FROM ALLVARS
   FWrite(hOut, CNAME + " " + LTrim(Str(QTY,10,2)) + " " + DToC(BDAY) + " " + Type("FRESH") + " " + LTrim(Str(nLocal)) + Chr(13)+Chr(10))
   FClose(hOut)
   ErrorLevel(7)
   RETURN
