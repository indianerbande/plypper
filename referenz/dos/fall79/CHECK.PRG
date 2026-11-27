PROCEDURE Main
LOCAL h:=0, v
CLS
SetPos(9,10)
SET CONFIRM ON
SET COLOR TO "W/N,N/W"
KEYBOARD "xy"+Chr(13)
v:=GetInput("abcd",2,3,.T.,"ID:")
Line(h,"plain","["+v+"]")
Line(h,"plain attr",N(ScreenAttr(2,6)))
Line(h,"plain cursor",N(Row())+"/"+N(Col()))
Line(h,"plain cells",Chars(ScreenStr(2,3,8)))
Line(h,"plain input attr",N(ScreenAttr(2,7)))
KEYBOARD "z"+Chr(27)
v:=GetInput("abcd",3,3,.F.)
Line(h,"escape value","["+v+"]")
Line(h,"escape display",Chr(Asc(ScreenStr(3,3,1))))
Line(h,"escape attr",N(ScreenAttr(3,3)))
KEYBOARD "pq"+Chr(13)
v:=GetSecret("abcd",4,3,.T.,"PW:")
Line(h,"secret","["+v+"]")
Line(h,"secret display",Chr(Asc(ScreenStr(4,6,1))))
Line(h,"secret attr",N(ScreenAttr(4,6)))
Line(h,"secret cells",Chars(ScreenStr(4,3,8)))
Line(h,"secret input attr",N(ScreenAttr(4,7)))
KEYBOARD "q"+Chr(13)
v:=GetSecret("abcd",5,3,.F.)
Line(h,"secret unsaid","["+v+"]")
Line(h,"secret unsaid display",Chr(Asc(ScreenStr(5,3,1))))
Line(h,"secret unsaid attr",N(ScreenAttr(5,3)))
Line(h,"last key",N(LastKey()))
SetPos(12,20)
SET CONFIRM OFF
KEYBOARD "XYZ"
v:=GetInput("ab")
Line(h,"auto finish","["+v+"]")
Line(h,"auto last key",N(LastKey()))
Line(h,"auto next key",N(InKey(0)))
Line(h,"default cells",Chars(ScreenStr(12,20,2)))
Line(h,"default cursor",N(Row())+"/"+N(Col()))
ErrorLevel(7)
RETURN

STATIC FUNCTION Chars(s)
LOCAL index, out:=""
FOR index:=1 TO Len(s) STEP 2
 out:=out+SubStr(s,index,1)
NEXT
RETURN out

STATIC FUNCTION N(x)
RETURN LTrim(Str(x))

STATIC PROCEDURE Line(h,k,v)
h:=FOpen("RESULT.TXT",2)
IF h<0
 h:=FCreate("RESULT.TXT")
ENDIF
FSeek(h,0,2)
FWrite(h,k+"="+v+Chr(13)+Chr(10))
FClose(h)
RETURN
