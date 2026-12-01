PROCEDURE Main
   LOCAL oBrowse, uBrowse := NIL, GetList := {}, hLog
   DbCreate("T", {{"NAME","C",4,0}})
   USE T
   APPEND BLANK
   REPLACE NAME WITH "One"
   APPEND BLANK
   REPLACE NAME WITH "Two"
   GO TOP
   oBrowse := TBrowseDB(3, 2, 6, 12)
   oBrowse:AddColumn(TBColumnNew("Name", {|| NAME}))
   CLEAR SCREEN
   @ 3,2,6,12 GET uBrowse TBROWSE oBrowse
   hLog := FCreate("RESULT.TXT")
   FWrite(hLog, SaveScreen(2,2,6,12))
   FClose(hLog)
   KEYBOARD Chr(24) + Chr(13) + Chr(27)
   READ
   hLog := FOpen("RESULT.TXT",2)
   FSeek(hLog, 0, 2)
   FWrite(hLog, LTrim(Str(RecNo())) + ValType(uBrowse))
   FClose(hLog)
   ErrorLevel(7)
   RETURN
