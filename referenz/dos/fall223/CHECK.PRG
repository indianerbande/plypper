PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), start := CurDir(), disk := DiskName(), file
LOCAL saved := ErrorBlock({|err| Break(err)})
Emit(out,"drive spelling",Len(disk)<=1 .AND. .NOT.(":" $ disk))
Emit(out,"cwd spelling",Left(start,1)<>"\" .AND. Right(start,1)<>"\" .AND. .NOT.(":" $ start))
Emit(out,"IsDisk missing argument",IsDisk())
Emit(out,"IsDisk invalid",IsDisk("?"))
Emit(out,"IsDisk mounted",IsDisk("a:anything"))
Emit(out,"IsDisk without media",IsDisk("B"))
Emit(out,"drive unchanged after probes",DiskName()==disk)
Emit(out,"DiskChange missing argument",DiskChange())
Emit(out,"DiskChange invalid",DiskChange("?"))
Emit(out,"drive unchanged after failure",DiskName()==disk)
Emit(out,"current drive accepts a name suffix",DiskChange(IIf(Empty(disk),"",Lower(disk)+"ignored")) == (.NOT. Empty(disk)))
Emit(out,"current drive remains selected",DiskName()==disk)
Emit(out,"space current positive",DiskSpace()>0)
Emit(out,"space default number",DiskSpace(0)>0)
Emit(out,"space nonnumeric defaults",DiskSpace("Q")>0)
Emit(out,"space FAT12",DiskSpace(1))
Emit(out,"space low byte and truncation",DiskSpace(257.9))
Probe(out,"space drive without media",{||DiskSpace(2)})
Probe(out,"space invalid byte",{||DiskSpace(-1)})
Emit(out,"MakeDir NIL",MakeDir(NIL))
Emit(out,"MakeDir empty",MakeDir(""))
Emit(out,"DirChange NIL",DirChange(NIL))
Emit(out,"DirChange empty",DirChange(""))
Emit(out,"DirRemove NIL",DirRemove(NIL))
Emit(out,"DirRemove empty",DirRemove(""))
Emit(out,"make mixed case",MakeDir("Tree"))
Emit(out,"make existing directory",MakeDir("TREE"))
Emit(out,"make existing file",MakeDir("RESULT.TXT"))
Emit(out,"make missing parent",MakeDir("ABSENT\SUB"))
Emit(out,"make nested directory",MakeDir("tree\Child"))
Emit(out,"change nested mixed case",DirChange("tReE\cHiLd"))
Emit(out,"nested cwd",Right(CurDir(),10))
Emit(out,"CurDir NIL",CurDir(NIL)==CurDir())
Emit(out,"CurDir numeric",CurDir(1)==CurDir())
Emit(out,"CurDir invalid",CurDir("?"))
Emit(out,"CurDir empty",CurDir(""))
SET DEFAULT TO ABSENT
Emit(out,"CurDir independent of SET DEFAULT",Right(CurDir(),10))
SET DEFAULT TO
Emit(out,"remove current",DirRemove("."))
file := FCreate("LOCAL.TXT")
FWrite(file,"inside")
FClose(file)
Emit(out,"directory change affects file calls",File("LOCAL.TXT"))
Emit(out,"leave nested directory",DirChange("..\.."))
Emit(out,"cwd restored",CurDir()==start)
Emit(out,"file in its new directory",File("tree\child\LOCAL.TXT"))
Emit(out,"change missing",DirChange("ABSENT"))
Emit(out,"remove regular file",DirRemove("RESULT.TXT"))
Emit(out,"remove nonempty directory",DirRemove("TREE"))
Emit(out,"erase using DOS path",FErase("TREE\CHILD\LOCAL.TXT"))
Emit(out,"remove child",DirRemove("tree\child"))
Emit(out,"remove parent",DirRemove("TREE"))
Emit(out,"remove missing",DirRemove("TREE"))
ErrorBlock({|err| .F.})
Emit(out,"space error default",DiskSpace(-1))
ErrorBlock(saved)
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   Emit(out,label,value)
RECOVER USING err
   Emit(out,label,err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+LTrim(Str(err:GenCode))+"/"+IIf(err:CanDefault,"D","-")+IIf(err:CanRetry,"R","-")+IIf(err:CanSubstitute,"S","-"))
END SEQUENCE
RETURN
STATIC PROCEDURE Emit(out,label,value)
LOCAL kind := ValType(value), display := ""
DO CASE
CASE kind == "C"
   display := value
CASE kind == "L"
   display := IIf(value,"T","F")
CASE kind == "N"
   display := LTrim(Str(value,20))
ENDCASE
FWrite(out,label+"|"+kind+"/"+display+Chr(13)+Chr(10))
RETURN
