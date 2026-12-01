PROCEDURE Main
   LOCAL nChoice := 1, GetList := {}, hLog
   LOCAL aButtons := {RadioButto(4,4,"&One","A"),RadioButto(5,4,"&Two","B")}
   CLEAR SCREEN
   @ 3,2,6,12 GET nChoice RADIOGROUP aButtons
   hLog := FCreate("RESULT.TXT")
   FWrite(hLog, SaveScreen(2,2,6,12))
   FClose(hLog)
   KEYBOARD Chr(24) + Chr(13) + Chr(27)
   READ
   hLog := FOpen("RESULT.TXT",2)
   FSeek(hLog, 0, 2)
   FWrite(hLog, LTrim(Str(nChoice)))
   FClose(hLog)
   ErrorLevel(7)
   RETURN
