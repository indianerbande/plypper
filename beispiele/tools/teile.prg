PROCEDURE Main()
   LOCAL cListe := "02|Joystick|19.90"
   LOCAL cCode := Token(cListe, "|", 1)
   LOCAL cTeil := Token(cListe, "|", 2)
   LOCAL cPreis := Token(cListe, "|", 3)
   LOCAL cKennung := PadLeft(NToC(CToN(cCode, 10), 16), 4, "0")

   ? cKennung + " " + cTeil + " " + cPreis
   ? "Zweiter Trenner: " + LTrim(Str(AtNum("|", cListe, 2)))
   ? "Binaerdaten als Hex: " + HexToStr(Chr(0) + Chr(255))
RETURN
