#include "set.ch"
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT")
Emit(h,"date american",CSetDate())
SET DATE GERMAN
Emit(h,"date german",CSetDate())
SET DATE FRENCH
Emit(h,"date french",CSetDate())
SET DATE BRITISH
Emit(h,"date british",CSetDate())
SET DATE ITALIAN
Emit(h,"date italian",CSetDate())
SET DATE USA
Emit(h,"date usa",CSetDate())
SET DATE JAPAN
Emit(h,"date japan",CSetDate())
SET DATE ANSI
Emit(h,"date ansi",CSetDate())
Set(_SET_DATEFORMAT,"yyyy/mm/dd")
Emit(h,"date custom",CSetDate())
SET DECIMALS TO 4
Emit(h,"decimals from SET",CSetDeci())
Emit(h,"decimal arg ignored old",CSetDeci(2))
Emit(h,"decimal arg ignored new",Set(_SET_DECIMALS))
SET PATH TO META
SET DEFAULT TO ROOT
Emit(h,"default from SET",CSetDefa())
Emit(h,"path from SET",CSetPath())
Emit(h,"default with arg",CSetDefa("NIL"))
Emit(h,"path with arg",CSetPath("NIL"))
Emit(h,"default unchanged",Set(_SET_DEFAULT))
Emit(h,"path unchanged",Set(_SET_PATH))
SetKey(28,{|| 35})
Emit(h,"missing binding",ValType(CSetKey(48)))
Emit(h,"existing binding type",ValType(CSetKey(28)))
Emit(h,"function key count",NumFKey())
FClose(h)
ErrorLevel(7)
RETURN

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
