PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), s := FCreate("SCREENS.BIN"), obj, a
LOCAL oldBlock, dialogs := FCreate("DIALOGS.BIN"), dbWork := FCreate("DBWORK.BIN"), beforePopup, afterPopup, oldColors
LOCAL popRow := 2, popCol := 3, popTitle := "Pick", popColor := "W/NW"
LOCAL yesTitle := "Test", withDefault, withPicture
MEMVAR lErrorFile
PUBLIC lErrorFile := .F.
SetColor("W/B,N/W")
CLS
SetPos(2,7)
* These two menus flush Clipper typeahead on entry. Supply physical keys.
Emit(h,"popup",Popup("Alpha| |Omega",@popRow,@popCol,.F.,@popTitle,1))
Emit(h,"popup row",popRow)
Emit(h,"popup col",popCol)
Emit(h,"popup title",popTitle)
Emit(h,"popup cursor",Row()*100+Col())
FWrite(s,SaveScreen(1,2,9,21))
beforePopup := SaveScreen(0,0,24,79)
Emit(h,"popup2",Popup2("Red|Blue",10,8,1,@popColor,.F.,2))
Emit(h,"popup2 color",popColor)
Emit(h,"popup2 cursor",Row()*100+Col())
afterPopup := SaveScreen(0,0,24,79)
RestScreen(0,0,24,79,beforePopup)
SetKey(126,{|| FWrite(dialogs,SaveScreen(0,0,24,79))})
Keyboard "~"+Chr(13)
Emit(h,"yes",JaNein(@yesTitle,"Keep?","NEIN"))
Emit(h,"yes title",yesTitle)
Keyboard "~"+Chr(13)
Emit(h,"choice",Nachfrage("Menu","Pick one",{" One "," Two "},2))
Emit(h,"choice cursor",Row()*100+Col())
oldColors := SetColor("W/B,G/R,R/B,GR/G,B/W")
SetKey(126,{|| InspectInput(h,dialogs)})
Keyboard "~abc"+Chr(13)
Emit(h,"edit",Eingabe("Text","Name","   ",3,"!!!"))
SetColor(oldColors)
SetKey(126,{|| FWrite(dialogs,SaveScreen(0,0,24,79))})
Keyboard "~z"
Emit(h,"wait",WaitForKey("Continue",@withDefault))
Emit(h,"wait default",withDefault)
Keyboard "~z"
SetKey(126,{|caller,line| KeySite(h,dialogs,caller,line)})
Emit(h,"key",Taste())
SetKey(126,{|| FWrite(dialogs,SaveScreen(0,0,24,79))})
Keyboard "~z"
Emit(h,"update",ForUpdate())
Keyboard "~z"
Emit(h,"flash",ShowError(2,2,3,7,"Continue"))
Emit(h,"nobounds",ShowError())
SetKey(126,NIL)
FWrite(dialogs,afterPopup)
FClose(dialogs)
Emit(h,"printer default",PrintStat())
Emit(h,"printer port 0",PrintStat(0))
Emit(h,"printer port 1",PrintStat(1))
Emit(h,"printer port 2",PrintStat(2))
Emit(h,"printer port 3",PrintStat(3))
Emit(h,"prn",CheckPrn())
MenumasK("Tools",".")
Emit(h,"mask cursor",Row()*100+Col())
ShadowBox(3,3,8,19,@withPicture)
Emit(h,"box cursor",Row()*100+Col())
Emit(h,"box frame",withPicture)
Flagge("OK",11,10,.F.,0)
FWrite(s,SaveScreen(0,0,20,39))
Emit(h,"edges",KantenFarbe("W/B"))
Kante(1,1,7,14,"W/B",.T.,.T.)
FWrite(s,SaveScreen(1,1,7,14))
obj := EventError():Create("Load","Example",0)
Keyboard Chr(13)
Emit(h,"info",obj:Info("note","Header"):ClassName())
Emit(h,"find",FindField({Server():New("one"),Server():New("two")}," TWO "))
Emit(h,"eval",EvalObject(Prompt():New(1,1,"Text")))
oldBlock := ErrorBlock()
ErrorSys()
Emit(h,"zero",12/0)
CheckErrors(h)
ErrorBlock(oldBlock)
DbCreate("ORIGIN",{{"CODE","C",4,0},{"QTY","N",3,0}})
USE ORIGIN NEW EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH "X", QTY WITH 7
APPEND BLANK
REPLACE CODE WITH "Z", QTY WITH 11
Emit(h,"expand",DBAddFields("ORIGIN",{{"FLAG","L",1,0}},"COPIED"))
FWrite(dbWork,SaveScreen(0,0,24,79))
USE
Emit(h,"copy",DBTransfer("ORIGIN","COPIED"))
FWrite(dbWork,SaveScreen(0,0,24,79))
Emit(h,"copy area",Select())
Emit(h,"copy alias",Alias())
Emit(h,"copied open",NetUse("COPIED","NEWDB",.T.,.F.))
GO BOTTOM
Emit(h,"copied count",LastRec())
Emit(h,"copied item",FIELD->CODE)
Emit(h,"copied qty",FIELD->QTY)
Emit(h,"copied flag",FIELD->FLAG)
Emit(h,"rlock",NetRLock())
DbUnlock()
Emit(h,"flock",NetFLock())
DbUnlock()
Emit(h,"append",NetAppend())
Emit(h,"close",NetClose("NEWDB"))
CheckSysDB()
Add2SysDB("Toggle",.F.,"switch","MAIN")
Add2SysDB("Znote","abc","label","MAIN")
Keyboard Chr(9)+Chr(13)+Chr(27)
a := EditSysDB()
Emit(h,"changes",Len(a))
IF Len(a)>0
  Emit(h,"change key",a[1,1])
  Emit(h,"new",a[1,2])
  Emit(h,"old",a[1,3])
ENDIF
Emit(h,"read switch",SetupVar("toggle"))
SetKey(126,{|| FWrite(dbWork,SaveScreen(0,0,24,79))})
Keyboard Chr(9)+Chr(24)+Chr(13)+"~X"+Chr(13)+Chr(27)
a := EditSysDB()
Emit(h,"edit text changes",Len(a))
Emit(h,"edit text value",SetupVar("Znote"))
SetKey(126,NIL)
FClose(dbWork)
FClose(h)
FClose(s)
ErrorLevel(7)
RETURN

STATIC PROCEDURE InspectInput(h,dialogs)
MEMVAR InputObj
FWrite(dialogs,SaveScreen(0,0,24,79))
Emit(h,"get colors",InputObj:ColorSpec)
Emit(h,"get name",InputObj:Name)
Emit(h,"get field",InputObj:Picture)
RETURN

STATIC PROCEDURE KeySite(h,dialogs,caller,line)
FWrite(dialogs,SaveScreen(0,0,24,79))
Emit(h,"key caller",caller)
Emit(h,"key line",line)
RETURN

STATIC PROCEDURE Emit(h,label,v)
LOCAL t:=ValType(v), value:=""
DO CASE
CASE t=="C"
   value := v
CASE t=="N"
   value := LTrim(Str(v))
CASE t=="L"
   value := IIf(v,"T","F")
ENDCASE
FWrite(h,label+"="+t+":"+value+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE CheckErrors(h)
LOCAL err := ErrorNew(), details
MEMVAR lErrorFile, fileErrors
PUBLIC fileErrors := "ERRFILE.LOG"
Emit(h,"net initial",NetErr())
Emit(h,"net set",NetErr(.T.))
Emit(h,"net clear",NetErr(.F.))
err:GenCode := 21
err:OsCode := 32
err:CanDefault := .T.
Emit(h,"share default",Eval(ErrorBlock(),err))
Emit(h,"share flag",NetErr())
NetErr(.F.)
err:GenCode := 40
Emit(h,"append default",Eval(ErrorBlock(),err))
Emit(h,"append flag",NetErr())
lErrorFile := .T.
Emit(h,"logged zero",17/0)
lErrorFile := .F.
details := MemoRead(fileErrors)
Emit(h,"log reason","Division by Zero!" $ details)
Emit(h,"log object","ErrorObject:<Instance>" $ details)
Emit(h,"log argument","ValType: N" $ details)
Emit(h,"log caller","CHECKERROR" $ details)
Emit(h,"log main","MAIN(" $ details)
RETURN
