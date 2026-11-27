PROCEDURE Main
   LOCAL n := FCreate("RESULT.TXT"), c
   CLS
   @ 1, 2 SAY "ABC" COLOR "W/B"
   Emit(n,"width", NumCol())
   Emit(n,"direct attr", ScreenAttr(1,2))
   Emit(n,"named attr", ColorToN("W+*/B"))
   Emit(n,"numeric attr", ColorToN("15/08"))
   Emit(n,"attribute stays numeric", ColorToN(287))
   Emit(n,"background only", ColorToN("/7"))
   Emit(n,"invalid attr", ColorToN("XYZ"))
   Emit(n,"attr text", NToColor(143))
   Emit(n,"attr names", NToColor(143,.T.))
   Emit(n,"attr names no blink", NToColor(31,.T.))
   Emit(n,"attr names 0", NToColor(0,.T.))
   Emit(n,"read initial", ScreenStr(1,2,3))
   Emit(n,"write str return", StrScreen("Z"+Chr(143)+"Y"+Chr(3),2,3))
   Emit(n,"write str", ScreenStr(2,3,3))
   Emit(n,"write mix return", ScreenMix("XYZ", Chr(31)+Chr(42),3,1))
   Emit(n,"write mix", ScreenStr(3,1,4))
   Emit(n,"write say return", SayScreen("pqr",1,2))
   Emit(n,"write say", ScreenStr(1,2,4))
   Emit(n,"line clear", ClearEol(1,3))
   Emit(n,"cleared cells", ScreenStr(1,2,4))
   Emit(n,"cursor", LTrim(Str(Row()))+"/"+LTrim(Str(Col())))
   FClose(n)
   ErrorLevel(7)
   RETURN

PROCEDURE Emit(n, cLabel, x)
   LOCAL cValue := ""
   DO CASE
   CASE ValType(x) == "C"
      cValue := HexToStr(x)
   CASE ValType(x) == "N"
      cValue := LTrim(Str(x))
   ENDCASE
   FWrite(n,cLabel+"="+ValType(x)+"/"+cValue+Chr(13)+Chr(10))
   RETURN
