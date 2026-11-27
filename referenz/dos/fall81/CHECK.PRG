#include "set.ch"

PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), value, c:="abcd", masked:="ab-cd"
CLS
SET CONFIRM ON
Emit(h,"default",Flag(ReadInsert()))
Emit(h,"set on",Flag(Set(_SET_INSERT,.T.)))
Emit(h,"read on",Flag(ReadInsert()))
KEYBOARD "X"+Chr(13)
value:=GetInput(c,2,3)
Emit(h,"plain on","["+value+"]")
KEYBOARD "Y"+Chr(13)
value:=GetSecret(c,3,3)
Emit(h,"secret on","["+value+"]")
Emit(h,"read off",Flag(ReadInsert(.F.)))
Emit(h,"set query",Flag(Set(_SET_INSERT)))
KEYBOARD "X"+Chr(13)
value:=GetInput(c,4,3)
Emit(h,"plain off","["+value+"]")
KEYBOARD Chr(22)+"Z"+Chr(13)
value:=GetInput(c,5,3)
Emit(h,"plain toggle","["+value+"]")
Emit(h,"mode after plain",Flag(ReadInsert()))
KEYBOARD Chr(22)+"Z"+Chr(13)
value:=GetSecret(c,6,3)
Emit(h,"secret toggle","["+value+"]")
Emit(h,"mode after secret",Flag(ReadInsert()))
ReadInsert(.T.)
KEYBOARD "Q"+Chr(13)
@ 7,3 GET c
READ
Emit(h,"get on","["+c+"]")
Emit(h,"mode after read",Flag(ReadInsert()))
KEYBOARD Chr(22)+"P"+Chr(13)
@ 8,3 GET c
READ
Emit(h,"get toggle","["+c+"]")
Emit(h,"mode after get toggle",Flag(ReadInsert()))
ReadInsert(.T.)
KEYBOARD "Z"+Chr(13)
@ 9,3 GET masked PICTURE "XX-XX"
READ
Emit(h,"masked","["+masked+"]")
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Flag(value)
IF ValType(value)=="L"
 RETURN IIf(value,"on","off")
ENDIF
RETURN ValType(value)

STATIC PROCEDURE Emit(h,key,value)
FWrite(h,key+"="+value+Chr(13)+Chr(10))
RETURN
