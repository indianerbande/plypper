PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT")
   FIELD CODE
   DbCreate("DATA", {{ "CODE", "C", 4, 0 }})
   USE DATA
   Add("B")
   Add("A")
   Add("A")
   Add("C")
   Add("A")
   INDEX ON CODE TO UNIQ UNIQUE
   AllRows(n, "build")
   GO 3
   Emit(n, "goto omitted")
   SKIP
   Emit(n, "next omitted")
   GO 5
   SKIP -1
   Emit(n, "prev omitted")
   GO 3
   SKIP 0
   Emit(n, "zero omitted")
   GO 1
   REPLACE CODE WITH "A"
   Emit(n, "winner changes to duplicate")
   AllRows(n, "collapse")
   GO 2
   REPLACE CODE WITH "D"
   Emit(n, "winning change")
   SEEK "A"
   Emit(n, "duplicate promotion")
   AllRows(n, "changed")
   Add("D")
   Emit(n, "appended duplicate")
   AllRows(n, "appended")
   GO 3
   REPLACE CODE WITH "E"
   AllRows(n, "omitted changed")
   REINDEX
   AllRows(n, "reindex")
   FClose(n)
   USE
   ErrorLevel(7)
   RETURN

PROCEDURE Add(cValue)
   APPEND BLANK
   REPLACE CODE WITH cValue
   RETURN

PROCEDURE AllRows(n, cLabel)
   GO TOP
   DO WHILE ! Eof()
      Emit(n, cLabel)
      SKIP
   ENDDO
   RETURN

PROCEDURE Emit(n, cLabel)
   FWrite(n, cLabel+"="+Ltrim(Str(RecNo()))+"/"+RTrim(FieldGet(1))+"/"+LTrim(Str(LastRec()))+"/"+Iif(Eof(),"E","-")+Iif(Bof(),"B","-")+Iif(Found(),"F","-")+Chr(13)+Chr(10))
   RETURN
