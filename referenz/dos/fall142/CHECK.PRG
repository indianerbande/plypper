#include "CT.CH"
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"),s, v, b
MEMVAR cnt, args
PUBLIC cnt:=0, args:=""
SET KEY 65 TO Handler
Emit(h,"cset",CSetKey(65))
Emit(h,"numeric",CSetKey(65,123))
Emit(h,"new",CSetKey(65,"FakeProc"))
Emit(h,"query",CSetKey(65))
Emit(h,"reset",CSetKey(65,"Handler"))
s:=SaveSetKey()
Emit(h,"snapshot",ValType(s))
Emit(h,"length",Len(s))
Emit(h,"packed keys",Bytes(s[1]))
Emit(h,"binding",ValType(s[2]))
Emit(h,"name table size",Len(s[3]))
SET KEY 65 TO
Emit(h,"cleared",CSetKey(65))
Emit(h,"restore",RestSetKey(s))
Emit(h,"restored",CSetKey(65))
KeySend(I2Bin(65)+I2Bin(66))
Emit(h,"cold trap",InkeyTrap())
Emit(h,"cold callback count",cnt)
Emit(h,"initialize regular input",Inkey())
KeySend(I2Bin(65)+I2Bin(66))
Emit(h,"warm trap",InkeyTrap())
Emit(h,"warm callback count",cnt)
Emit(h,"callback parameters",args)
KbdEmulate("a"+Chr(30)+Chr(0)+Chr(77))
Emit(h,"alpha",Inkey())
Emit(h,"keycodes",Bytes(KeyRead()))
Emit(h,"right",Inkey())
SET TYPEAHEAD TO 50
Emit(h,"after set",Bytes(KeyRead()))
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Handler(x,y,z)
MEMVAR cnt, args
cnt++
args:=x+"/"+LTrim(Str(y))+"/"+z
RETURN
STATIC FUNCTION Bytes(s)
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
