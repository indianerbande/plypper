PROCEDURE Main
   LOCAL lButton := .F., nPressed := 0, GetList := {}, hLog
   CLEAR SCREEN
   @ 2,2 GET lButton PUSHBUTTON CAPTION "&Go" STATE {|| nPressed++, ReadKill(.T.)}
   hLog := FCreate("RESULT.TXT")
   FWrite(hLog, SaveScreen(2,2,6,12))
   FClose(hLog)
   KEYBOARD " " + Chr(13) + Chr(27)
   READ
   hLog := FOpen("RESULT.TXT",2)
   FSeek(hLog, 0, 2)
   FWrite(hLog, IIF(lButton,"T","F") + LTrim(Str(nPressed)))
   FClose(hLog)
   ErrorLevel(7)
   RETURN
