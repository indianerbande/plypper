PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), dLeap, dMarch, dEmpty
   Emit(n, "month full", CToMonth("February"))
   Emit(n, "month lowercase", CToMonth("february"))
   Emit(n, "month prefix", CToMonth("Feb"))
   Emit(n, "month short prefix", CToMonth("J"))
   Emit(n, "month ambiguous prefix", CToMonth("ma"))
   Emit(n, "month surrounding spaces", CToMonth("  March  "))
   Emit(n, "month trailing spaces", CToMonth("March  "))
   Emit(n, "month trailing text", CToMonth("Marching"))
   Emit(n, "month empty", CToMonth(""))
   Emit(n, "month invalid", CToMonth("unknown"))
   Emit(n, "month nonstring", CToMonth(5))
   Emit(n, "day full", CToDoW("Wednesday"))
   Emit(n, "day mixed case", CToDoW("wEdNeSdAy"))
   Emit(n, "day prefix", CToDoW("Thu"))
   Emit(n, "day short prefix", CToDoW("T"))
   Emit(n, "day Sunday or Saturday", CToDoW("S"))
   Emit(n, "day surrounding spaces", CToDoW("  Sunday  "))
   Emit(n, "day trailing spaces", CToDoW("Sunday  "))
   Emit(n, "day trailing text", CToDoW("Saturday night"))
   Emit(n, "day empty", CToDoW(""))
   Emit(n, "day invalid", CToDoW("unknown"))
   Emit(n, "day nonstring", CToDoW(.T.))
   SET DATE AMERICAN
   SET CENTURY ON
   dLeap := CToD("02/29/2000")
   dMarch := CToD("03/01/1999")
   dEmpty := CToD("")
   Emit(n, "day first long", DMY(dLeap))
   Emit(n, "day first long dotted", DMY(dMarch, .T.))
   Emit(n, "day first nonlogical mode", DMY(dMarch, 1))
   Emit(n, "month first long", MDY(dLeap))
   Emit(n, "month first single digit", MDY(dMarch))
   Emit(n, "day first empty date", DMY(dEmpty))
   Emit(n, "day first empty dotted", DMY(dEmpty, .T.))
   Emit(n, "month first empty date", MDY(dEmpty))
   SET CENTURY OFF
   Emit(n, "day first short", DMY(dLeap))
   Emit(n, "month first short", MDY(dLeap))
   Emit(n, "day first short dotted", DMY(dMarch, .T.))
   SET DATE GERMAN
   Emit(n, "day first German date setting", DMY(dMarch))
   Emit(n, "month first German date setting", MDY(dMarch))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, x)
   IF ValType(x) == "N"
      x := LTrim(Str(x))
   ENDIF
   FWrite(n, cLabel + "=[" + x + "]" + Chr(13) + Chr(10))
   RETURN
