PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("FORMS.BIN")
LOCAL flag := .T., accepted, name
MEMVAR RDISP, CDISP, P_OK
MEMVAR YesFlag
FIELD DEVICE, PAGE_LEN, TOP_LINE, RESET, INITIAL, CPI_10, COND_ON, TEXT
PRIVATE YesFlag := .T.
PUBLIC P_OK := .T.
WinBorderColor("W/B")
WinTextColor("N/W")
WinTitleColor("G+/B")
MsgLineColor("N/W")
SayInfoColor("W/B")
GetSelColor("N/W")
GetNonSelColor("W/B")
SetColor("W/N")
CLS
Set(32,.F.)
OpenWin("MAIN",1,1,18,55)
Emit(out,"password",Password())
name := UniqueName()
Emit(out,"unique length",Len(name))
Emit(out,"unique prefix",Left(name,1))
Emit(out,"uppercase suffix",SubStr(name,2)==Upper(SubStr(name,2)) .AND. IsAlpha(Right(name,1)))
Emit(out,"fax date",QToR("199912312359"))
Emit(out,"date reverse",RToQ(QToR("199912312359")))
Emit(out,"date valid",IsR(QToR("199912312359")))
Emit(out,"yes/no",YesNo("YesFlag",7,8))
YesFlag := .F.
SayYesNo("YesFlag",8,8)
FWrite(frames,SaveScreen(0,0,24,79))
Keyboard Chr(27)
accepted := Confirm(5,6,"Continue?",@flag)
Emit(out,"escape",accepted)
Emit(out,"reference",flag)
Set(27,.T.)
Keyboard "y"+Chr(13)
Emit(out,"confirm yes",Confirm(5,6,"Continue?",@flag))
Emit(out,"reference yes",flag)
Keyboard "n"+Chr(13)
Emit(out,"confirm no",Confirm(5,6,"Continue?",@flag))
Emit(out,"reference no",flag)
Echo_On(8,3,"Sending preview")
FWrite(frames,SaveScreen(0,0,24,79))
Echo_Off()
Keyboard "A"
Inkey()
DbCreate("WORK",{{"TEXT","C",8,0}})
NetUse("WORK","ENTRY","E",1)
NetAppend()
REPLACE TEXT WITH "message"
Rec_To_Mem()
Emit(out,"read text",M->TEXT)
Mem_To_Void()
Emit(out,"released",Type("M->TEXT"))
DeleteRec()
Emit(out,"deleted",Deleted())
CloseFile("ENTRY")

CloseWin("MAIN")
FWrite(frames,SaveScreen(0,0,24,79))
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value)
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := AllTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN

FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
