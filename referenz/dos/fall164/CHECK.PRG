PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("WINDOWS.BIN"), i
LOCAL y := 23, x := 77, h := 4, w := 9
MEMVAR W_WINDOW, W_NR, RDISP, CDISP, W_SOUTER, W_W
Emit(out,"uninitialized close",Attempt({||CloseWin()}))
SetColor("W/B,N/W")
CLS
FOR i := 0 TO 24
   @ i,0 SAY Replicate(Chr(65+i),79)
NEXT
WinBorderColor("G+/B")
WinTextColor("W/R")
WinTitleColor("GR+/N")
SetCursor(2)
SetPos(11,17)
Snap(out,frames,"base")
Emit(out,"outer",OpenWin("OUTER",3,5,8,24,"S","first"))
Snap(out,frames,"outer")
Emit(out,"buffer",Len(W_SOUTER[9]))
Emit(out,"inner",OpenWin("INNER",5,8,4,12,"D","two","R/W","B/G"))
Snap(out,frames,"inner")
Emit(out,"select",SlctWin("OUTER"))
Emit(out,"active",W_WINDOW)
Emit(out,"close",CloseWin("INNER"))
Snap(out,frames,"outer again")
Emit(out,"close",CloseWin())
Snap(out,frames,"base again")
Emit(out,"released",Type("W_SOUTER"))
Emit(out,"empty",CloseWin())
Emit(out,"edge",OpenWin("EDGE",@y,@x,@h,@w,"N","edge"))
Emit(out,"y",y)
Emit(out,"x",x)
Emit(out,"h",h)
Emit(out,"w",w)
Snap(out,frames,"edge")
CloseWin("EDGE")
Snap(out,frames,"end")
OpenWin("PLAIN",6,2,5,16)
Snap(out,frames,"default frame")
CloseWin()
OpenWin("BARE",6,2,5,16,"none")
Snap(out,frames,"no title")
CloseWin()
FOR i := 1 TO 25
   OpenWin("W"+AllTrim(Str(i)),1,1,3,6,"none")
NEXT
Emit(out,"one too many",Attempt({||OpenWin("LIMIT",1,1,3,6,"none")}))
Emit(out,"after overflow",W_NR)
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Snap(out,frames,stage)
MEMVAR W_NR,W_WINDOW,RDISP,CDISP
Emit(out,stage,SetColor())
Emit(out,"row",Row())
Emit(out,"col",Col())
Emit(out,"cursor",SetCursor())
IF Type("W_NR")=="N"
   Emit(out,"depth",W_NR)
   Emit(out,"window",W_WINDOW)
   Emit(out,"top",RDISP)
   Emit(out,"left",CDISP)
ENDIF
FWrite(frames,SaveScreen(0,0,24,79))
RETURN

STATIC FUNCTION Attempt(block)
LOCAL old := ErrorBlock({|e| Break(e)}), e, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING e
   result := e:Subsystem+"/"+AllTrim(Str(e:SubCode))+"/"+e:Operation
END SEQUENCE
ErrorBlock(old)
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := ""
IF ValType(value)=="N"
   s := AllTrim(Str(value))
ELSEIF ValType(value)=="C"
   s := value
ENDIF
FWrite(out,label+"="+ValType(value)+":"+s+Chr(13)+Chr(10))
RETURN

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)

FUNCTION SVFunc()
RETURN NIL

FUNCTION SVAlias()
RETURN NIL
