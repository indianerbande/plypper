#include "set.ch"
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), c,a,b
Emit(h,"buffer default",DSetType())
Emit(h,"initial key history size",Len(KeyRead()))
Emit(h,"send two keys",KeySend(I2Bin(65)+I2Bin(13)))
Emit(h,"history before input",Len(KeyRead()))
a:=Inkey(0)
Emit(h,"first input",a)
Emit(h,"first history",Bytes(KeyRead()))
Emit(h,"add key",KeySend(I2Bin(66),.T.))
Emit(h,"history after add",Bytes(KeyRead()))
b:=Inkey(0)
Emit(h,"pending enter",b)
Emit(h,"added character",Inkey(0))
Emit(h,"history final",Bytes(KeyRead()))
Emit(h,"invalid odd bytes",KeySend("A"))
Emit(h,"history after invalid",Bytes(KeyRead()))
SET TYPEAHEAD TO 40
Emit(h,"larger buffer",DSetType())
Emit(h,"real typeahead",Set(_SET_TYPEAHEAD))
SET TYPEAHEAD TO 120
Emit(h,"buffer after 120",DSetType())
Emit(h,"real after 120",Set(_SET_TYPEAHEAD))
Emit(h,"send function keys",KeySend(I2Bin(-4)+I2Bin(28)))
Emit(h,"function key",Inkey(0))
Emit(h,"second simulated key",Inkey(0))
Emit(h,"clear nil keys",KeySend())
Emit(h,"clear empty keys",KeySend(""))
Emit(h,"history reset",Len(KeyRead()))
Emit(h,"initial cursor switch",CSetCurs())
Emit(h,"hide cursor old",CSetCurs(.F.))
Emit(h,"hidden cursor switch",CSetCurs())
Emit(h,"show cursor old",CSetCurs(.T.))
FClose(h)
ErrorLevel(7)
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
