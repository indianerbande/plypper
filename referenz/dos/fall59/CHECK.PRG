PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), i
CLS
SET COLOR TO W+/B
SetPos(6,7)
Emit(h,"down return",SayDown("A"+Chr(9)+"C",0,1,2))
FOR i:=1 TO 3
  Emit(h,"down",Asc(ScreenStr(i,2,1)))
  Emit(h,"down attr",ScreenAttr(i,2))
NEXT
Emit(h,"cursor down",Position())
SayDown("XY",0)
Emit(h,"down default",ScreenStr(6,7,1)+ScreenStr(7,7,1))
SayDown("ABCD",0,23,9)
Emit(h,"down bottom",ScreenStr(23,9,1)+ScreenStr(24,9,1))
Emit(h,"spread return",SaySpread("ABCDE",0,10,8))
Emit(h,"spread odd",ScreenStr(10,0,16))
SaySpread("ABCD",0,11,8)
Emit(h,"spread even",ScreenStr(11,0,16))
SaySpread("TEST",0,12)
Emit(h,"spread default col",ScreenStr(12,0,16))
Emit(h,"spread row centered",ScreenStr(12,34,12))
SaySpread("ABCDE",0,13,0)
Emit(h,"spread left",ScreenStr(13,0,8))
SaySpread("ABCDE",0,14,79)
Emit(h,"spread right",ScreenStr(14,73,7))
Emit(h,"cursor spread",Position())
Emit(h,"move left return",SayMoveIn("ABC",0,15,5))
Emit(h,"move left result",ScreenStr(15,0,12))
Emit(h,"cursor move left",Position())
SayMoveIn("ABC",0,16,5,.T.)
Emit(h,"move right result",ScreenStr(16,0,12))
Emit(h,"cursor move right",Position())
SayMoveIn("ABCDE",0,17,78)
Emit(h,"move left at edge",ScreenStr(17,76,4))
Emit(h,"cursor move left edge",Position())
?? "Z"
Emit(h,"qout cursor after move edge",Position())
Emit(h,"last char after move edge",Asc(ScreenStr(17,79,1)))
SayMoveIn("ABCDE",0,18,1,.T.)
Emit(h,"move right at edge",ScreenStr(18,0,6))
Emit(h,"cursor move right edge",Position())
Emit(h,"invert low",InvertAttr(31))
Emit(h,"invert high",InvertAttr(145))
Emit(h,"invert all bits",InvertAttr(255))
Emit(h,"invert symbolic",InvertAttr("W+/B*"))
Emit(h,"invert return",InvertWin(1,2,3,2))
Emit(h,"inverted",ScreenAttr(1,2))
Emit(h,"neighbour",ScreenAttr(1,3))
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Position()
RETURN LTrim(Str(Row()))+"/"+LTrim(Str(Col()))
PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="N"
 c:=LTrim(Str(x,12,0))
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
