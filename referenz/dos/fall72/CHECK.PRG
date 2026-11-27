PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
CLS
SetPos(5,6)
Emit(h,"clear default attr",GetClearA())
Emit(h,"clear default char type",ValType(GetClearB()))
Emit(h,"clear default char",GetClearB())
Emit(h,"clear attr setter",SetClearA("W+/B"))
Emit(h,"clear attr getter",GetClearA())
Emit(h,"clear char setter",SetClearB("."))
Emit(h,"clear char getter",GetClearB())
Emit(h,"clear win return",ValType(ClearWin(1,2,2,5)))
Emit(h,"clear win chars",Codes(ScreenStr(1,2,4)))
ClearWin(1,3,1,4,8,65)
Emit(h,"clear explicit chars",Codes(ScreenStr(1,2,4)))
Emit(h,"attr after clear",ScreenAttr(2,2))
Emit(h,"clear right edge",ScreenAttr(2,6))
@ 3,1 SAY "aAbA" COLOR "W/N"
Emit(h,"charwin return",ValType(CharWin(3,1,3,4,"x","A")))
Emit(h,"charwin result",Codes(ScreenStr(3,1,4)))
@ 6,1 SAY "CAT cat SCAT CAT." COLOR "W/N"
Emit(h,"mark no match",ScreenMark("none",11,.T.))
Emit(h,"mark exact",ScreenMark("cat",12,.T.))
Emit(h,"mark first",Codes(ScreenStr(6,1,16)))
Emit(h,"mark words",ScreenMark("CAT",13,.F.,.T.," "," ."))
Emit(h,"mark final",Codes(ScreenStr(6,1,16)))
Emit(h,"cursor row",Row())
Emit(h,"cursor col",Col())
SET COLOR TO W+/G
@ 8,4 SAY "ZZZ" COLOR "G/R"
@ 9,4 SAY "ZZZ" COLOR "GR/B"
Emit(h,"slow return",ValType(ClearSlow(1,8,4,9,6,"-")))
Emit(h,"slow first",Codes(ScreenStr(8,4,3)))
Emit(h,"slow second",Codes(ScreenStr(9,4,3)))
@ 10,75 SAY "ZZZ" COLOR "G/R"
ClearEol(10,75)
Emit(h,"clear eol obeys settings",Codes(ScreenStr(10,75,3)))
@ 11,4 SAY "AB" COLOR "G/R"
ColorWin(11,4,11,5)
Emit(h,"default color win",Codes(ScreenStr(11,4,2)))
SetClearA()
SetClearB()
Emit(h,"reset clear attr",GetClearA())
Emit(h,"reset clear char",GetClearB())
SetPos(12,12)
CharWin()
Emit(h,"char win from start",Codes(ScreenStr(0,0,1)))
Emit(h,"char win at cursor",Codes(ScreenStr(12,12,1)))
SetClearB("p")
SetClearA(29)
SetPos(20,8)
ClearWin()
Emit(h,"clear default starts at cursor",Codes(ScreenStr(20,7,3)))
StrScreen("W"+Chr(7)+"X"+Chr(7),21,79)
Emit(h,"mark across line",ScreenMark("WX",17,.T.))
Emit(h,"mark edge",Codes(ScreenStr(21,79,2)))
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Codes(s)
LOCAL i,c:=""
FOR i:=1 TO Len(s)
   c+=LTrim(Str(Asc(SubStr(s,i,1))))+"/"
NEXT
RETURN c

STATIC PROCEDURE Emit(h,k,v)
LOCAL t:=ValType(v), s:=""
DO CASE
CASE t=="N"
 s:=LTrim(Str(v,22,8))
CASE t=="C"
 s:=v
CASE t=="L"
 s:=IIf(v,"yes","no")
ENDCASE
FWrite(h,k+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
