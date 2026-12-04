#include "set.ch"
EXTERNAL AddQ, DIOCalc

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("FORMS.BIN")
LOCAL a := {"  Red", "Blue  "}, value := "OK  "
LOCAL getlist := {}, browse, calc := "", key, unchanged := "OK  "
MEMVAR BrFrame, W_WINDOW, RDISP, CDISP, M_CLOSING, M_HELPAV, BACK
FIELD NAME, QTY
PRIVATE BrFrame := frames
WinBorderColor("W/B")
WinTextColor("N/W")
WinTitleColor("G+/B")
EditBorderColor("W/B")
EditTextColor("G/N")
EditSelColor("N/W")
MenuBorderColor("W/B")
MenuTextColor("G/N")
MenuSelColor("W+/B")
MsgLineColor("W/B")
FuncNumColor("N/W")
FuncSelColor("W+/R")
FuncNonSelColor("B/N")
SetColor("W/B")
CLS
Emit(out,"open",OpenWin("MAIN",1,1,18,55))
MenuInit()
Emit(out,"closing",M_CLOSING)
Emit(out,"help flag",M_HELPAV)
Keyboard "x2x+3x"+Chr(13)
Emit(out,"calculator",DIOCalc())
DO WHILE (key := Inkey()) != 0
   calc += Chr(key)
ENDDO
Emit(out,"calculator keyboard",SubStr(calc,4))
Keyboard Chr(13)
Emit(out,"help",DIOHelp())
Emit(out,"handler",DIOBrHandl(0,"",NIL))
Emit(out,"line",FuncLine("24"))
Emit(out,"line",FuncLine("58"))
Emit(out,"msg",MsgLine("Test"))
Emit(out,"msg",MsgLine("Next"))
FWrite(frames,SaveScreen(23,0,24,79))
Emit(out,"device",ValDevice("LPT2"))
Emit(out,"inch",ValInch(12))
Emit(out,"page",ValLen(60))
Keyboard Chr(13)
Emit(out,"pick",GetChoice(2,1,a,"Title",2))
Emit(out,"first item",a[1])
Emit(out,"second item",a[2])
Emit(out,"num on",NumOn())
Emit(out,"num off",NumOff())
MenuQuit()
Emit(out,"quit",M_CLOSING)
Emit(out,"queued escape",Inkey())
Keyboard "n"
Inkey()
DbCreate("SAMPLE",{{"NAME","C",8,0},{"QTY","N",3,0}})
Emit(out,"net use",NetUse("SAMPLE","ITEM","E",1))
Emit(out,"net append",NetAppend())
REPLACE NAME WITH "Red", QTY WITH 12
INDEX ON NAME TO BYNAME
Emit(out,"edit",DIOEdit("EDIT",3,2,6,36,"StopBrowse",{"Name","Qty"}, ;
   {{||NAME},{||QTY}},.T.,"Red",{||.T.},0,1,"Items"))
Emit(out,"browse restored",W_WINDOW)
browse := TBrowseDB(1,1,6,40)
browse:cargo := {||.T.}
Emit(out,"dynamic handler",DIOBrHandl(7,"BrHook",browse))
Emit(out,"rlock",NetRLock())
Emit(out,"flock",NetFLock())
Emit(out,"to memory",Rec_To_Mem())
Emit(out,"memory name",M->NAME)
Emit(out,"backup",Mem_To_Bck("BACK"))
Emit(out,"backup qty",BACK[2])
Emit(out,"after backup",Type("M->NAME"))
Emit(out,"restore",Bck_To_Mem("BACK"))
M->QTY := 34
Emit(out,"write",Mem_To_Rec())
Emit(out,"stored",ITEM->QTY)
Emit(out,"close",CloseFile("ITEM"))
Emit(out,"work area",Select("ITEM"))
Emit(out,"read empty",ReadModal({}))
Emit(out,"initial color",SayDataColor())
Emit(out,"new color",SayDataColor("R/W"))
Emit(out,"color alias",SAYDATACOL())
Set(_SET_CONFIRM,.T.)
@ 6,5 GET value
Keyboard "X"+Chr(13)
Emit(out,"read changed",ReadModal(GetList))
Emit(out,"edited",value)
GetList := {}
@ 7,5 GET unchanged
Keyboard Chr(13)
Emit(out,"read unchanged",ReadModal(GetList))
Emit(out,"unchanged",unchanged)
Emit(out,"close",CloseWin("MAIN"))
FWrite(frames,SaveScreen(0,0,24,79))
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(out,label,v)
LOCAL t := ValType(v), s := ""
DO CASE
CASE t=="C"
   s := v
CASE t=="N"
   s := AllTrim(Str(v))
CASE t=="L"
   s := IIf(v,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)
FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL

FUNCTION StopBrowse()
MEMVAR BrFrame
FWrite(BrFrame,SaveScreen(3,2,8,37))
RETURN 0

FUNCTION BrHook(col,mode)
RETURN IIf(ValType(col)=="N" .AND. mode==7,0,4)
