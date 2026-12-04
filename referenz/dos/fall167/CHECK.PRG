PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("WCL.BIN"), ok
MEMVAR FTS_DIR, WCL_DIR, W_NR, W_WINDOW, RDISP, CDISP
PUBLIC FTS_DIR := "A:"+Space(48), WCL_DIR := "B:"+Space(48)
WinBorderColor("G+/B")
WinTextColor("W/B")
SayInfoColor("W/B")
GetSelColor("N/W")
GetNonSelColor("W/B")
SayDataColor("GR+/B")
SetColor("W/N")
CLS
@ 4,21 SAY "background"
FWrite(frames,SaveScreen(0,0,24,79))
SayDef(4,21)
FWrite(out,W_WINDOW+"@"+AllTrim(Str(RDISP))+","+AllTrim(Str(CDISP))+Chr(13)+Chr(10))
FWrite(frames,SaveScreen(0,0,24,79))
CloseWin("SAYDEF")
Keyboard Chr(27)
ok := GetsDef(4,21)
FWrite(out,IIf(ok,"saved","escaped")+" depth="+AllTrim(Str(W_NR))+Chr(13)+Chr(10))
FWrite(out,RTrim(FTS_DIR)+"|"+RTrim(WCL_DIR)+Chr(13)+Chr(10))
FWrite(frames,SaveScreen(0,0,24,79))
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)
FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
