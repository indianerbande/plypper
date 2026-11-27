PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), i, cBytes := "", cSkew := "", cPlain := "ABCDEFGHIJ", cRleFixture

   FOR i := 0 TO 255
      cBytes += Chr(i)
   NEXT
   FOR i := 1 TO 16
      cSkew += Replicate(Chr(i), 240)
   NEXT

   Emit(n, "pack omitted", CharPack())
   Emit(n, "pack non-string", CharPack(42))
   Emit(n, "unpack omitted", CharUnpack())
   Emit(n, "unpack non-string", CharUnpack(42))
   Emit(n, "pack empty", CharPack("", 1))
   Emit(n, "unpack empty", CharUnpack(""))
   Emit(n, "unpack plain", CharUnpack(cPlain + Chr(0) + Chr(255)))

   RoundTrip(n, "rle equal size", Replicate("A", 5), 0)
   RoundTrip(n, "rle first saving", Replicate("A", 6), 0)
   cRleFixture := Chr(158) + Chr(158) + Chr(0) + Chr(30) + "A" + Chr(16) + Replicate("R", 16)
   Emit(n, "rle already packed packed", CharPack(cRleFixture, 0))
   Emit(n, "rle already packed unpacked", CharUnpack(cRleFixture))
   RoundTrip(n, "rle literal pairs", "ABB" + Replicate("Q", 28), 0)
   RoundTrip(n, "rle several runs", "ABBBC" + Replicate("Q", 28) + "XYZZZZ", 0)
   RoundTrip(n, "rle run of 255", Replicate("A", 255) + "BC", 0)
   RoundTrip(n, "rle run of 256", Replicate("A", 256) + "BC", 0)
   RoundTrip(n, "rle run of 513", Replicate(Chr(0), 513) + Replicate(Chr(255), 10), 0)
   RoundTrip(n, "rle literal of 255", Left(cBytes, 255) + Replicate("Q", 30), 0)
   RoundTrip(n, "rle literal of 256", cBytes + Replicate("Q", 30), 0)
   RoundTrip(n, "rle literal at end", Replicate("Q", 30) + cBytes, 0)
   RoundTrip(n, "rle default", Replicate("B", 20), NIL)
   RoundTrip(n, "rle logical method", Replicate("B", 20), .T.)

   RoundTrip(n, "dict equal size", Replicate("A", 9), 1)
   RoundTrip(n, "dict first saving", Replicate("A", 10), 1)
   RoundTrip(n, "dict aligned byte falls back", "LL" + Replicate("X", 9) + "Z", 1)
   RoundTrip(n, "dict equal size with padding", "ABAADCECDAABAADCE", 1)
   RoundTrip(n, "dict can grow", "WWRXYYZLL", 1)
   RoundTrip(n, "dict singleton NUL", Replicate(Chr(0), 20), 1)
   RoundTrip(n, "dict singleton FF", Replicate(Chr(255), 20), 1)
   RoundTrip(n, "dict other method", Replicate("A", 30), -1)
   RoundTrip(n, "dict method overflow", Replicate("A", 30), 65536)
   RoundTrip(n, "dict two symbols", Replicate("AB", 12), 1)
   RoundTrip(n, "dict three symbols", Replicate("ABC", 12), 1)
   RoundTrip(n, "dict four symbols", Replicate("ABCD", 12), 1)
   RoundTrip(n, "dict five symbols", Replicate("ABCDE", 12), 1)
   RoundTrip(n, "dict 16 symbols", Replicate(Left(cBytes, 16), 12), 1)
   RoundTrip(n, "dict 17 symbols", Replicate(Left(cBytes, 17), 12), 1)
   RoundTrip(n, "dict 65 symbols", cSkew + Left(cBytes, 65), 1)
   RoundTrip(n, "dict 129 symbols", cSkew + Left(cBytes, 129), 1)
   RoundTrip(n, "dict 255 symbols", cSkew + Left(cBytes, 255), 1)
   RoundTrip(n, "dict 256 symbols", cSkew + cBytes, 1)
   RoundTrip(n, "dict frequency carry", Replicate("A", 258) + Replicate("B", 9) + "CC", 1)
   RoundTrip(n, "dict frequency zero", Replicate("A", 256) + Replicate("B", 9) + "CC", 1)

   Emit(n, "read run fixture", CharUnpack(Chr(158) + Chr(158) + Chr(1) + "A" + Chr(3) + "B" + Chr(1) + "R"))
   Emit(n, "read dict fixture", CharUnpack(Chr(238) + Chr(238) + Chr(2) + "BA" + Chr(24) + Chr(0) + "UUU"))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, cValue)
   FWrite(n, cLabel + "=" + AsHex(cValue) + Chr(13) + Chr(10))
   RETURN

PROCEDURE RoundTrip(n, cLabel, cData, xMethod)
   LOCAL cPacked := CharPack(cData, xMethod), cUnpacked
   cUnpacked := CharUnpack(cPacked)
   IF !(cUnpacked == cData)
      FWrite(n, "round-trip mismatch: " + cLabel + Chr(13) + Chr(10))
      RETURN
   ENDIF
   IF Len(cPacked) <= 64
      Emit(n, cLabel + " packed", cPacked)
   ELSE
      FWrite(n, cLabel + " packed=" + Summary(cPacked) + Chr(13) + Chr(10))
   ENDIF
   IF Len(cUnpacked) <= 64
      Emit(n, cLabel + " unpacked", cUnpacked)
   ELSE
      FWrite(n, cLabel + " unpacked=" + Summary(cUnpacked) + Chr(13) + Chr(10))
   ENDIF
   RETURN

FUNCTION Summary(cData)
   LOCAL cHead := Left(cData, 24), cMiddle, cTail := Right(cData, 24)
   cMiddle := SubStr(cData, Int(Len(cData) / 2), 24)
   RETURN LTrim(Str(Len(cData))) + ":" + AsHex(cHead + cMiddle + cTail)

FUNCTION AsHex(cValue)
   LOCAL i, nByte, cResult := "", cDigits := "0123456789ABCDEF"
   FOR i := 1 TO Len(cValue)
      nByte := Asc(SubStr(cValue, i, 1))
      cResult += SubStr(cDigits, Int(nByte / 16) + 1, 1) + SubStr(cDigits, Int(nByte % 16) + 1, 1)
   NEXT
   RETURN cResult
