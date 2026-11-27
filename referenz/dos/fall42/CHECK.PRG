PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), i
   FOR i := 0 TO 13
      Emit(n, "month " + LTrim(Str(i)), NToCMonth(i))
   NEXT
   FOR i := 0 TO 8
      Emit(n, "day " + LTrim(Str(i)), NToCDoW(i))
   NEXT
   Emit(n, "month negative", NToCMonth(-1))
   Emit(n, "month wide", NToCMonth(65537))
   Emit(n, "month fraction", NToCMonth(2.9))
   Emit(n, "month text", NToCMonth("2"))
   Emit(n, "month nil", NToCMonth(NIL))
   Emit(n, "month omitted", NToCMonth())
   Emit(n, "day negative", NToCDoW(-1))
   Emit(n, "day wide", NToCDoW(65537))
   Emit(n, "day fraction", NToCDoW(2.9))
   Emit(n, "day text", NToCDoW("2"))
   Emit(n, "day omitted", NToCDoW())
   Emit(n, "day nil", NToCDoW(NIL))
   Emit(n, "day logical", NToCDoW(.T.))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, cValue)
   FWrite(n, cLabel + "=[" + cValue + "]" + Chr(13) + Chr(10))
   RETURN
