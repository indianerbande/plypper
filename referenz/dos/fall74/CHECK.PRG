PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a,b,c,d
DirMake("TEMP")
a:=TempFile()
b:=TempFile("TEMP","tmp")
c:=TempFile("TEMP",".log")
d:=TempFile("MISSING","TMP")
Emit(h,"first exists",File(a))
Emit(h,"first bytes",FileSize(a))
Emit(h,"first name length",Len(a))
Emit(h,"temp folder prefix",Left(b,5))
Emit(h,"temp folder extension",Right(b,4))
Emit(h,"temp folder exists",File(b))
Emit(h,"temp folder bytes",FileSize(b))
Emit(h,"temp dot extension",Right(c,4))
Emit(h,"temp dot exists",File(c))
Emit(h,"missing target",d)
Emit(h,"absolute suffix",Upper(Right(TrueName("TEMP\\..\\CHECK.PRG"),9)))
Emit(h,"absolute normalized",!(".." $ TrueName("TEMP\\..\\CHECK.PRG")))
Emit(h,"absolute nonexistent",Upper(Right(TrueName("TEMP\\absent.txt"),10)))
Emit(h,"absolute invalid path",TrueName("Q:\\what?.txt"))
Emit(h,"absolute missing argument",TrueName()==TrueName("."))
Emit(h,"delete first",FileDelete(a))
Emit(h,"delete second",FileDelete(b))
Emit(h,"delete third",FileDelete(c))
Emit(h,"remove directory",DirRemove("TEMP"))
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
