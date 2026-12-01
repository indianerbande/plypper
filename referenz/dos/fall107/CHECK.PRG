PROCEDURE Main
   LOCAL lCheck := .F., GetList := {}, hLog
   CLEAR SCREEN
   @ 2,2 GET lCheck CHECKBOX CAPTION "&Check"
   hLog := FCreate("RESULT.TXT")
   FWrite(hLog, SaveScreen(2,2,2,12))
   FClose(hLog)
   KEYBOARD " " + Chr(13)
   READ
   hLog := FOpen("RESULT.TXT",2)
   FSeek(hLog, 0, 2)
   FWrite(hLog, IIF(lCheck,"T","F"))
   FClose(hLog)
   ErrorLevel(7)
   RETURN
