PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), c:="abc", x:="XY", a:={12}, d, b:={||1}, i, t
SET DATE AMERICAN
SET CENTURY ON
d:=CToD("01/01/1900")
Emit(h,"blank default",Blank())
Emit(h,"blank string",Blank(c))
Emit(h,"blank maintains length",Len(Blank(c,.T.)))
Emit(h,"blank number",Blank(-5.25))
Emit(h,"blank logical",Blank(.T.))
Emit(h,"blank date",DToS(Blank(d)))
Emit(h,"blank array type",ValType(Blank(a)))
Emit(h,"blank block",Blank(b))
Emit(h,"blank ref return",ValType(Blank(@c,.T.)))
Emit(h,"blank ref value",c)
CSetRef(.T.)
Emit(h,"blank ref suppressed",ValType(Blank(@x,.T.)))
Emit(h,"blank ref still changed",x)
CSetRef(.F.)
Emit(h,"complement bits",Asc(Complement(Chr(1))))
Emit(h,"complement numeric",Complement(-12.75))
Emit(h,"complement logical",Complement(.T.))
Emit(h,"complement date",DToS(Complement(d)))
Emit(h,"complement empty date",DToS(Complement(CToD(""))))
Emit(h,"complement array",ValType(Complement(a)))
Emit(h,"nul function",Nul(15))
Emit(h,"nul without arg",Nul())
Emit(h,"tools version",ToolVer())
Emit(h,"tools extended driver",ToolVer(.T.))
Emit(h,"millisecond return",ValType(MilliSec(1)))
Emit(h,"random unsigned valid",ValidRandom(.F.))
Emit(h,"random signed valid",ValidRandom(.T.))
Emit(h,"first default random",Str(Rand(),18,15))
Emit(h,"second default random",Str(Rand(),18,15))
Emit(h,"seeded random",Str(Rand(23),18,15))
Emit(h,"seeded random next",Str(Rand(),18,15))
Emit(h,"seeded repeated",Str(Rand(23),18,15))
Emit(h,"seeded repeated next",Str(Rand(),18,15))
Emit(h,"lastkey setter",SetLastKey(-7))
Emit(h,"lastkey signed",LastKey())
SetLastKey()
Emit(h,"lastkey default",LastKey())
FClose(h)
ErrorLevel(7)
RETURN
STATIC FUNCTION ValidRandom(lSigned)
LOCAL i,n
FOR i:=1 TO 30
   n:=Random(lSigned)
   IF n < IIf(lSigned,-32768,0) .OR. n > IIf(lSigned,32767,65535)
      RETURN .F.
   ENDIF
NEXT
RETURN .T.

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
