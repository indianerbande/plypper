PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), snap, err, old
FIELD NAME
MEMVAR DBObject
PRIVATE DBObject
LogVal(h,"XBROWSE without table",ValType(XBrowse()))
LogVal(h,"BROWSE without table",ValType(Browse()))
LogVal(h,"XAPPEND without mask",ValType(XAppend()))
LogVal(h,"ADDFIELD argument count",AddField("ITEMS"))
old := ErrorBlock({|e| Break(e)})
BEGIN SEQUENCE
 AddField("ABSENT","NAME","C",8,0)
RECOVER USING err
 LogVal(h,"ADDFIELD missing",err:subcode)
END SEQUENCE
ErrorBlock(old)
DbCreate("ITEMS",{{"NAME","C",8,0}})
LogVal(h,"NETUSE",NetUse("ITEMS",.F.,1))
LogVal(h,"alias",Alias())
LogVal(h,"NETAPPEND",NetAppend())
REPLACE NAME WITH "Alice"
DbUnlock()
LogVal(h,"NETRLOCK",NetRLock())
DbUnlock()
LogVal(h,"NETFLOCK",NetFLock())
DbUnlock()
DbCloseArea()
USE ITEMS EXCLUSIVE
APPEND BLANK
REPLACE NAME WITH "Bob"
APPEND BLANK
REPLACE NAME WITH "Cleo"
GO TOP
KEYBOARD "x"+Chr(24)+Chr(27)
Browse()
LogVal(h,"BROWSE selected",RecNo())
GO TOP
snap := SaveScreen(0,0,24,79)
KEYBOARD "x"+Chr(24)+"x"+Chr(13)
LogVal(h,"XBROWSE exit",ValType(XBrowse()))
LogVal(h,"XBROWSE selected",RecNo())
LogVal(h,"XBROWSE restores",snap==SaveScreen(0,0,24,79))
GO TOP
KEYBOARD "x"+Chr(4)+"x"+Chr(66)+"x"+Chr(13)
XBrowse()
LogVal(h,"LETTER1ST selected",AllTrim(NAME))
DBObject := TBrowseDB(1,1,6,40)
DBObject:AddColumn(TBColumnNew("Del",{||" "}))
DBObject:AddColumn(TBColumnNew("Name",{||NAME}))
DBObject:Right()
Jump2()
LogVal(h,"JUMP2 selected",RecNo())
GO BOTTOM
REPLACE NAME WITH "Bobtail"
GO TOP
Search()
LogVal(h,"SEARCH selected",RecNo())
SearchMore()
LogVal(h,"SEARCHMORE next match",RecNo())
KEYBOARD "xx"+Chr(13)
SearchMore()
LogVal(h,"SEARCHMORE exhausted",RecNo())
snap := SaveScreen(0,0,24,79)
KEYBOARD Chr(13)
Sheet()
KEYBOARD Chr(13)
StructInfo()
KEYBOARD Chr(13)
DateiInfo()
KEYBOARD Chr(13)
KeyHelp()
LogVal(h,"detail views restore",snap==SaveScreen(0,0,24,79))
DBStatus(3)
LogVal(h,"DBSTATUS row",RTrim(CharOdd(ScreenStr(3,0,80))))
GO BOTTOM
DELETE
CleanUp()
LogVal(h,"CLEANUP count",LastRec())
DbCloseArea()
LogVal(h,"ADDFIELD duplicate",AddField("ITEMS","NAME","C",6,0))
LogVal(h,"ADDFIELD success",AddField("ITEMS","CODE","N",4,0))
LogVal(h,"backup",File("ITEMS.DBK"))
USE ITEMS
LogVal(h,"field count",Len(DbStruct()))
LogVal(h,"new field",FieldName(2))
LogVal(h,"first value",AllTrim(NAME))
GO BOTTOM
LogVal(h,"last value",AllTrim(NAME))
DbCloseArea()
LogVal(h,"XAPPEND exit",ValType(XAppend("ITEMS.DBF","INPUTMASK")))
LogVal(h,"XAPPEND saved",LastRec())
LogVal(h,"XAPPEND discarded",Deleted())
SKIP -1
LogVal(h,"XAPPEND accepted",AllTrim(NAME))
DbCloseArea()
FClose(h)
ErrorLevel(7)
RETURN

PROCEDURE InputMask
FIELD NAME
IF LastRec() == 3
 REPLACE NAME WITH "Delta"
ENDIF
RETURN

STATIC PROCEDURE LogVal(h,label,x)
LOCAL value:=ValType(x)
DO CASE
CASE value=="N"
 value:=LTrim(Str(x))
CASE value=="L"
 value:=IIf(x,"T","F")
CASE value=="C"
 value:=x
ENDCASE
FWrite(h,label+"="+value+Chr(13)+Chr(10))
RETURN

FUNCTION TempFile()
RETURN "TEMPSTRU.DBF"

FUNCTION Eingabe(title)
RETURN IIf(Left(title,8)=="Springen","3","Bob")

FUNCTION JaNein(title)
IF LastRec() == 4 .AND. Left(title,5) != "Keine"
 RETURN "NEIN"
ENDIF
RETURN "JA"
