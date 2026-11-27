PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), i, c
   LOCAL cAlpha := "", cLower := "", cUpper := ""
   FOR i := 0 TO 255
      c := Chr(i)
      IF PosAlpha(c) != 0
         cAlpha += StrZero(i, 3) + " "
      ENDIF
      IF PosLower(c) != 0
         cLower += StrZero(i, 3) + " "
      ENDIF
      IF PosUpper(c) != 0
         cUpper += StrZero(i, 3) + " "
      ENDIF
   NEXT
   Emit(n, "alpha bytes", RTrim(cAlpha))
   Emit(n, "lower bytes", RTrim(cLower))
   Emit(n, "upper bytes", RTrim(cUpper))
   Emit(n, "alpha first", PosAlpha("12aBC"))
   Emit(n, "alpha inverse", PosAlpha("aB3c", .T.))
   Emit(n, "alpha ignore", PosAlpha("12aBC", .F., 3))
   Emit(n, "alpha nil mode", PosAlpha("12aBC", NIL, 3))
   Emit(n, "alpha numeric mode", PosAlpha("12aBC", 1))
   Emit(n, "alpha fractional ignore", PosAlpha("aBCD", .F., 1.9))
   Emit(n, "alpha negative ignore", PosAlpha("12aBC", .F., -1))
   Emit(n, "alpha wide ignore", PosAlpha("12aBC", .F., 65536))
   Emit(n, "alpha text ignore", PosAlpha("12aBC", .F., "3"))
   Emit(n, "alpha ignore all", PosAlpha("ABC", .F., 3))
   Emit(n, "alpha empty", PosAlpha(""))
   Emit(n, "alpha nonstring", PosAlpha(12))
   Emit(n, "lower first", PosLower("12Abc"))
   Emit(n, "lower inverse", PosLower("ab3C", .T.))
   Emit(n, "lower ignore", PosLower("12Abc", .F., 4))
   Emit(n, "upper first", PosUpper("12aBC"))
   Emit(n, "upper inverse", PosUpper("AB3c", .T.))
   Emit(n, "upper ignore", PosUpper("12aBC", .F., 4))
   Emit(n, "embedded zero", PosAlpha(Chr(0) + "x"))
   Emit(n, "range first", PosRange("a", "z", "1Zbz"))
   Emit(n, "range inverse", PosRange("a", "z", "abZ", .T.))
   Emit(n, "range ignore", PosRange("a", "z", "1Zbz", .F., 3))
   Emit(n, "range no match", PosRange("a", "z", "1Z"))
   Emit(n, "range exact", PosRange("z", "z", "1Zbz"))
   Emit(n, "range bytes", PosRange(Chr(128), Chr(255), "x" + Chr(255)))
   Emit(n, "range zero", PosRange(Chr(0), Chr(31), "x" + Chr(0) + "z"))
   Emit(n, "range reversed", PosRange("z", "a", "az"))
   Emit(n, "range reversed inverse", PosRange("z", "a", "az", .T.))
   Emit(n, "range long bounds", PosRange("abc", "zzz", "1Zbz"))
   Emit(n, "range empty bound", PosRange("", "z", "abc"))
   Emit(n, "range empty inverse", PosRange("", "z", "abc", .T.))
   Emit(n, "range empty lower byte", PosRange("", Chr(31), Chr(0) + Chr(31) + " "))
   Emit(n, "range empty upper byte", PosRange(Chr(0), "", " " + Chr(0)))
   Emit(n, "range both bounds empty", PosRange("", "", " " + Chr(0)))
   Emit(n, "range numeric bounds", PosRange(97, 122, "abc"))
   Emit(n, "range numeric exact", PosRange(98, 98, "abc"))
   Emit(n, "range decimal bounds", PosRange(1.9, 2.9, Chr(0) + Chr(1) + Chr(2)))
   Emit(n, "range wide bounds", PosRange(256, 256, Chr(0) + "a"))
   Emit(n, "range missing lower", PosRange(NIL, "A", Chr(0) + "a"))
   Emit(n, "range missing upper", PosRange("a", NIL, "a" + Chr(0)))
   Emit(n, "range invalid inverse", PosRange(.T., "z", "abc", .T.))
   Emit(n, "range negative bound", PosRange(-1, 255, Chr(0) + Chr(255)))
   Emit(n, "range wide ignore", PosRange("a", "z", "1Zbz", .F., 65536))
   Emit(n, "range nonstring", PosRange("a", "z", 123))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, x)
   IF ValType(x) == "N"
      x := LTrim(Str(x))
   ENDIF
   FWrite(n, cLabel + "=" + x + Chr(13) + Chr(10))
   RETURN
