PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), cFirst, cSecond
Make("A.TXT","base"+Chr(0))
Make("B.BIN","end")
Emit(h,"initial attr",FileAttr())
Emit(h,"initial size",FileSize())
Emit(h,"initial date",FileDate())
Emit(h,"initial time",FileTime())
Emit(h,"explicit attr",FileAttr("a.txt"))
Emit(h,"explicit size",FileSize("a.txt"))
Emit(h,"explicit date matches today",FileDate("a.txt")==Date())
Emit(h,"explicit valid time",TimeValid(FileTime("a.txt")))
Emit(h,"explicit leaves name",FileName())
Emit(h,"seek a",FileSeek("a.*"))
Emit(h,"seek attr",FileAttr())
Emit(h,"filename ignores arguments",FileName("B.BIN"))
Emit(h,"seek size",FileSize())
Emit(h,"seek date matches",FileDate()==FileDate("A.TXT"))
Emit(h,"seek time matches",FileTime()==FileTime("A.TXT"))
Emit(h,"read other file",FileSize("B.BIN"))
Emit(h,"state after other lookup",FileName())
Emit(h,"seek exhausted",FileSeek())
Emit(h,"name after exhaustion",FileName())
Emit(h,"size after exhaustion",FileSize())
Emit(h,"seek missing",FileSeek("ZZZ.*"))
Emit(h,"name after no match",FileName())
Emit(h,"missing name",FileName("NONE.BIN"))
Emit(h,"missing attr",FileAttr("NONE.BIN"))
Emit(h,"missing size",FileSize("NONE.BIN"))
Emit(h,"missing date",FileDate("NONE.BIN"))
Emit(h,"missing time",FileTime("NONE.BIN"))

Make("A1.DAT","x")
Make("A2.DAT","xy")
cFirst := FileSeek("A?.DAT")
cSecond := FileSeek()
Emit(h,"enumerates both matches", (cFirst=="A1.DAT" .AND. cSecond=="A2.DAT") .OR. ;
   (cFirst=="A2.DAT" .AND. cSecond=="A1.DAT"))
Emit(h,"second search exhausted",FileSeek())
cFirst := FileSeek("A?.DAT")
Emit(h,"replaces previous search",FileSize("B.BIN"))
Emit(h,"lookup erased previous cursor",FileSeek())

Emit(h,"copy",FileCopy("A.TXT","COPY.BIN",.F.))
Emit(h,"copy content",HexToStr(FileStr("COPY.BIN")))
Emit(h,"copy same date",FileDate("A.TXT")==FileDate("COPY.BIN"))
Emit(h,"copy existing",FileCopy("B.BIN","COPY.BIN"))
Emit(h,"after overwrite",HexToStr(FileStr("COPY.BIN")))
Emit(h,"copy missing",FileCopy("MISSING.X","COPY.BIN"))
Emit(h,"after missing",HexToStr(FileStr("COPY.BIN")))
Emit(h,"append existing",FileAppend("A.TXT","COPY.BIN"))
Emit(h,"after append",HexToStr(FileStr("COPY.BIN")))
Emit(h,"append creates",FileAppend("B.BIN","NEW.BIN"))
Emit(h,"new content",HexToStr(FileStr("NEW.BIN")))
Emit(h,"append missing",FileAppend("MISSING.X","COPY.BIN"))
Emit(h,"after append missing",HexToStr(FileStr("COPY.BIN")))
Emit(h,"move existing destination",FileMove("COPY.BIN","NEW.BIN"))
Emit(h,"move missing source",FileMove("MISSING.X","FINAL.BIN"))
Emit(h,"move missing directory",FileMove("COPY.BIN","NONE\FINAL.BIN"))
Emit(h,"move",FileMove("COPY.BIN","FINAL.BIN"))
Emit(h,"source disappeared",File("COPY.BIN"))
Emit(h,"final content",HexToStr(FileStr("FINAL.BIN")))
Make("SELF.TMP","dup")
Emit(h,"append same file once",FileAppend("SELF.TMP","SELF.TMP"))
Emit(h,"self append result",FileStr("SELF.TMP"))
Emit(h,"copy same file truncates",FileCopy("SELF.TMP","SELF.TMP"))
Emit(h,"self copy result",FileSize("SELF.TMP"))
FClose(h)
ErrorLevel(7)
RETURN

PROCEDURE Make(cName,cValue)
LOCAL h := FCreate(cName)
FWrite(h,cValue)
FClose(h)
RETURN

PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
   c:=x
CASE cType=="D"
   c:=DToS(x)
CASE cType=="N"
   c:=LTrim(Str(x,12,0))
CASE cType=="L"
   c:=IIf(x,"T","F")
OTHERWISE
   c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
