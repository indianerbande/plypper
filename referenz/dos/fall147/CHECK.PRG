PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), exts, sigs, i, name, tree, result
LOCAL k, match, path, files, drives
MEMVAR PathList, _Pfad, Dateien
PRIVATE PathList, _Pfad, Dateien
Emit(h,"no table",ValType(PickField(1,"X")))
DbCreate("TPCROWS",{{"NUM","N",3,0}})
USE TPCROWS ALIAS ONE NEW
APPEND BLANK
REPLACE NUM WITH 9
APPEND BLANK
REPLACE NUM WITH 11
Emit(h,"field expression",LTrim(Str(PickField(1,"NUM + 4","ONE"))))
Emit(h,"record preserved",LTrim(Str(RecNo())))
DbCreate("TPCOTHER",{{"NUM","N",3,0}})
USE TPCOTHER ALIAS TWO NEW
APPEND BLANK
REPLACE NUM WITH 17
Emit(h,"alternate area",LTrim(Str(PickField(1,"NUM","ONE"))))
Emit(h,"area preserved",Alias())
CLOSE DATABASES
Emit(h,"missing kind",KindOfFile("NOTHERE.BIN"))
Emit(h,"missing dbf",IsDBF("NOTHERE.BIN"))
exts := {"COM","EXE","OVL","SYS","OBJ","PLL","C","BAS","PRG","PR","CLP","LNK","BAT","LIB","INI","TXT"}
FOR i:=1 TO Len(exts)
 name := "TPCF."+exts[i]
 MakeFile(name,"text")
 Emit(h,exts[i],KindOfFile(name))
NEXT
Emit(h,"lower",KindOfFile("tpcf.exe"))
sigs := {Chr(3),Chr(131),"1"+Chr(190),Chr(255)+"WPC","{\rtf","%!PS-Adobe",""}
FOR i:=1 TO Len(sigs)
 MakeFile("TPCF.EXE",sigs[i])
 Emit(h,"signature",KindOfFile("TPCF.EXE"))
 Emit(h,"dbf",IsDBF("TPCF.EXE"))
NEXT
Emit(h,"missing directory",PathValid("TPC147\INNER"))
Emit(h,"create directory",PathValid("TPC147\INNER",.T.))
Emit(h,"existing directory",PathValid("TPC147\INNER"))
DirChange("TPC147")
MakeFile("PICK.DAT","x")
MakeFile("PLAIN","x")
DirChange("..")
files := GetFiles("TPC147\","*.DAT")
Emit(h,"formatted match",files[1])
files := GetFiles("TPC147\","PLAIN")
Emit(h,"no extension",files[1])
Emit(h,"empty mask",LTrim(Str(Len(GetFiles("TPC147\","*.XXX")))))
tree := {"Q:\",Chr(195)+Chr(196)+"AAA",Chr(179)+" "+Chr(195)+Chr(196)+"CHILD",Chr(179)+" "+Chr(192)+Chr(196)+"NEXT",Chr(192)+Chr(196)+"BBB"}
FOR i:=1 TO Len(tree)
 Emit(h,"tree",WholePath(tree,i))
NEXT
PathList := {"TPC147\"}
Emit(h,"scan type",ValType(ScanPath("TPC147\")))
Emit(h,"scan count",LTrim(Str(Len(PathList))))
Emit(h,"scan child",WholePath(PathList,2))
tree := GetPathes()
match := .F.
FOR i:=1 TO Len(tree)
 path := Upper(StrTran(WholePath(tree,i),"/","\"))
 IF Right(path,13)=="TPC147\INNER\"
  match := .T.
 ENDIF
NEXT
Emit(h,"getpathes found",match)
drives := Laufwerke()
Emit(h,"drives",ValType(drives))
Emit(h,"media",ValType(GetMedia()))
Emit(h,"absent mask",GetFile(,,,, "*.ZZZ"))
Keyboard Chr(27)
Emit(h,"cancel pick",GetFile(,,,,"TPCF.INI"))
Keyboard Chr(13)
name := GetFile(,,,,"TPCF.INI")
Emit(h,"picked",Upper(Right(name,8)))
_Pfad := "D:\LONG\PATH\TO\FILES\HERE\"
Dateien := {"DEMO    .TXT"}
FOR i:=1 TO 5
 k := {13,4,19,27,65}
 Keyboard Chr(k[i])
 Inkey()
 result := FSelDatACF(,1)
 Emit(h,"callback",LTrim(Str(result)))
NEXT
Emit(h,"callback filename",CharOdd(ScreenStr(4,22,12)))
Emit(h,"callback path",CharOdd(ScreenStr(4,49,22)))
Emit(h,"callback color",LTrim(Str(ScreenAttr(4,22))))
KeySec(13,-8,3)
name := FileSelect("TPCF.INI")
KeySec()
Emit(h,"three pane pick",Upper(Right(name,8)))
KeySec(27,-8,3)
name := FileSelect("TPCF.INI")
KeySec()
Emit(h,"three pane cancel",name)
Emit(h,"progress",ValType(Looking4("TPC147",12)))
Emit(h,"progress label",CharOdd(ScreenStr(14,27,28)))
Emit(h,"progress path",CharOdd(ScreenStr(15,27,6)))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE MakeFile(name,data)
LOCAL h := FCreate(name)
FWrite(h,data)
FClose(h)
RETURN

STATIC PROCEDURE Emit(h,label,v)
IF ValType(v)=="L"
 v := IIf(v,"T","F")
ENDIF
FWrite(h,label+"="+v+Chr(13)+Chr(10))
RETURN
