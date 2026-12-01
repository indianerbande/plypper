#INCLUDE "SET.CH"
REQUEST DBFCDX

STATIC hOut
SET PROCEDURE TO FORMAT.FMT

PROCEDURE Main
   LOCAL GetList := {}, cName := "abc", cRead
   PRIVATE cFormat := "old"
   hOut := FCreate("RESULT.TXT")
   SET BELL OFF
   SET FIXED ON
   SET DECIMALS TO 3
   SET INTENSITY OFF
   SET OPTIMIZE OFF
   SET DELIMITERS TO "()"
   SET DELIMITERS ON
   SET MESSAGE TO 10 CENTER
   SET EVENTMASK TO 128
   LogLine(IIF(Set(_SET_BELL),"T","F") + IIF(Set(_SET_FIXED),"T","F") + IIF(Set(_SET_INTENSITY),"T","F") + IIF(Set(_SET_OPTIMIZE),"T","F") + IIF(Set(_SET_DELIMITERS),"T","F") + Set(_SET_DELIMCHARS))
   LogLine(LTrim(Str(Set(_SET_MESSAGE))) + " " + IIF(Set(_SET_MCENTER),"T","F") + " " + LTrim(Str(Set(_SET_EVENTMASK))))
   SET CONSOLE OFF
   SET ALTERNATE TO NUMBERS.TXT
   SET ALTERNATE ON
   ? 3, 5.2, 1/4
   SET ALTERNATE OFF
   SET ALTERNATE TO
   SET CONSOLE ON
   CLEAR SCREEN
   @ 2,10 GET cName
   cRead := SaveScreen(2, 9, 2, 14)
   LogLine(SubStr(cRead,1,1) + SubStr(cRead,3,1) + SubStr(cRead,5,1) + SubStr(cRead,7,1) + SubStr(cRead,9,1) + SubStr(cRead,11,1))
   CLEAR GETS
   SET FORMAT TO DrawFormat
   READ
   CLOSE FORMAT
   READ
   LogLine(cFormat)
   RddSetDefault("DBFCDX")
   SET MEMOBLOCK TO 128
   DbCreate("NOTES", {{"T","M",10,0}})
   USE NOTES
   APPEND BLANK
   REPLACE T WITH "Sample"
   CLOSE
   FClose(hOut)
   ErrorLevel(7)
   RETURN

PROCEDURE LogLine(cLine)
   FWrite(hOut,cLine + Chr(13)+Chr(10))
   RETURN
