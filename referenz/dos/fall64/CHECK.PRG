PROCEDURE Main
LOCAL h:=0, snap, b, a, cName:="ABC", nScore:=3, nHits:=0
MEMVAR GetList
PRIVATE GetList:={}
SetPos(4,7)
snap:=SaveCursor()
Emit(h,"cursor type",ValType(snap))
Emit(h,"cursor raw",snap)
SetPos(8,14)
Emit(h,"cursor restore return",ValType(RestCursor(snap)))
Emit(h,"cursor row",Row())
Emit(h,"cursor column",Col())
Emit(h,"invalid cursor restore",ValType(RestCursor("bad")))
Emit(h,"cursor after invalid",Row())
SetPos(3,5)
SetCursor(0)
Emit(h,"hidden cursor raw",SaveCursor())
SetCursor(1)
Emit(h,"before setkey",1)
b:=SetKey(28,{|| 7})
Emit(h,"before binding",ValType(b))
Emit(h,"current binding",Eval(SetKey(28)))
SetKey(65,{|| 4})
a:=SaveSetKey()
Emit(h,"binding alive after save",ValType(SetKey(28)))
Emit(h,"setkey save type",ValType(a))
IF ValType(a)=="A" .OR. ValType(a)=="C"
   Emit(h,"setkey save length",Len(a))
   Emit(h,"setkey snapshot first type",ValType(a[1]))
   Emit(h,"setkey snapshot second type",ValType(a[2]))
   Emit(h,"snapshot first key bytes",Len(a[1]))
   Emit(h,"snapshot first key code",Asc(a[1]))
   Emit(h,"snapshot second key code",Asc(SubStr(a[1],3,1)))
ENDIF
SetKey(28,{||9})
Emit(h,"new key handler",Eval(SetKey(28)))
Emit(h,"restored keys return",ValType(RestSetKey(a)))
b:=SetKey(28)
Emit(h,"old key handler type",ValType(b))
IF ValType(b)=="B"
 Emit(h,"old key handler",Eval(b))
ENDIF
@ 2,2 GET cName
@ 3,2 GET nScore PICTURE "999"
Emit(h,"getlist size",Len(GetList))
a:=SaveGets()
Emit(h,"savegets type",ValType(a))
IF ValType(a)=="A" .OR. ValType(a)=="C"
   Emit(h,"savegets length",Len(a))
ENDIF
Emit(h,"getlist after save",Len(GetList))
GetList:={}
Emit(h,"getlist restored return",ValType(RestGets(a)))
Emit(h,"getlist after restore",Len(GetList))
SET CONFIRM ON
SetKey(90,{|| nHits:=nHits+1})
KEYBOARD "ZXYZ"+Chr(13)+"42"+Chr(13)
READ
Emit(h,"key handler during read",nHits)
Emit(h,"read name",cName)
Emit(h,"read score",nScore)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,k,v)
LOCAL t:=ValType(v), out:=""
IF t=="N"
   out:=LTrim(Str(v))
ELSEIF t=="C"
   out:=v
ENDIF
h:=FOpen("RESULT.TXT",2)
IF h<0
 h:=FCreate("RESULT.TXT")
ENDIF
FSeek(h,0,2)
FWrite(h,k+"="+t+":"+out+Chr(13)+Chr(10))
FClose(h)
RETURN
