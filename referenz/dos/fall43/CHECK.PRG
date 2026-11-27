PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT")
   LOCAL cOne := StrToHex("000000000000F03F"), cHalf := StrToHex("000000000000E03F")
   LOCAL cBinary := "A" + Chr(0) + Chr(255)
   Emit(n, "float zero", FToC(0))
   Emit(n, "float one", FToC(1))
   Emit(n, "float negative one", FToC(-1))
   Emit(n, "float half", FToC(.5))
   Emit(n, "float negative decimal", FToC(-9.9))
   Emit(n, "float decimal", FToC(1234.55))
   Emit(n, "float text", FToC("123"))
   Emit(n, "float nil", FToC(NIL))
   Emit(n, "float omitted", FToC())
   Emit(n, "float logical", FToC(.T.))
   EmitNum(n, "decode one", CToF(cOne))
   EmitNum(n, "decode half", CToF(cHalf))
   EmitNum(n, "decode short", CToF(SubStr(cOne, 1, 7)))
   EmitNum(n, "decode extended", CToF(cOne + "extra"))
   EmitNum(n, "decode empty", CToF(""))
   EmitNum(n, "decode numeric", CToF(1))
   EmitNum(n, "decode omitted", CToF())
   EmitNum(n, "decode negative", CToF(FToC(-9.9)))
   EmitNum(n, "decode decimal", CToF(FToC(1234.55)))
   Emit(n, "decode signed zero", FToC(CToF(StrToHex("0000000000000080"))))
   Emit(n, "decode ordinary bits", FToC(CToF(StrToHex("555555555555D53F"))))
   Emit(n, "generic number", XToC(-9.9))
   Emit(n, "generic string", XToC(cBinary))
   Emit(n, "generic true", XToC(.T.))
   Emit(n, "generic false", XToC(.F.))
   Emit(n, "generic nil", XToC(NIL))
   Emit(n, "generic omitted", XToC())
   Emit(n, "generic array", XToC({1, 2}))
   SET DATE AMERICAN
   SET CENTURY ON
   Emit(n, "generic leap day", XToC(CToD("02/29/2000")))
   Emit(n, "generic empty date", XToC(CToD("")))
   SET DATE GERMAN
   SET CENTURY OFF
   Emit(n, "generic date uses ANSI", XToC(CToD("01.12.97")))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, cValue)
   FWrite(n, cLabel + "=" + HexToStr(cValue) + Chr(13) + Chr(10))
   RETURN

PROCEDURE EmitNum(n, cLabel, nValue)
   FWrite(n, cLabel + "=" + LTrim(Str(nValue, 20, 6)) + Chr(13) + Chr(10))
   RETURN
