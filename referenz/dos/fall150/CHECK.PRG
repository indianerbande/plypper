PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, text, attr, row, size, date, time
LOCAL attrs := {"", "A", "H", "D", "DH", "HD", "S", "HS", "L"}
LOCAL names := {"a.MiX.x", "alOnE", ".hide", "..", "F..OO", "TOOLONGNAME.LONG", " x.Y  "}
LOCAL view, snap := FCreate("WINDOWS.BIN")
LOCAL old := ErrorBlock({|err| Break(err)}), w := NCWindow(), list, i, j
LOCAL saved := DiskName()
SET DATE GERMAN
SET CENTURY OFF
FOR i := 1 TO Len(names)
   FOR j := 1 TO Len(attrs)
      text := names[i]
      attr := attrs[j]
      row := PrepName(@text,@attr)
      Emit(h,"prepare",row)
      Emit(h,"name argument",text)
      Emit(h,"extract",Bar2File(row))
   NEXT
NEXT
FOR j := 1 TO Len(attrs)
   text := "MiX.eXt"
   size := 123
   date := CToD("04.12.96")
   time := "09:08:07"
   attr := attrs[j]
   Emit(h,"display",FilesAsBar(@text,@size,@date,@time,@attr))
   Emit(h,"arguments",text+"|"+time+"|"+attr)
NEXT
text := "hELLo"
Emit(h,"upright",Upright(@text))
Emit(h,"upright argument",text)
Emit(h,"name",NameOf("lOng"))
Emit(h,"no extension",NameOf(""))
Emit(h,"invalid bar",Bar2File(NIL))
TryIt(h,"upright nil",{|| Upright(NIL)})
TryIt(h,"name nil",{|| NameOf(NIL)})
TryIt(h,"prepare nil",{|| PrepName(NIL,"H")})
TryIt(h,"prepare missing attributes",{|| PrepName("file")})
TryIt(h,"display invalid",{|| FilesAsBar()})
TryIt(h,"invalid display size",{|| FilesAsBar("ok","large",Date(),"12:30","")})
TryIt(h,"invalid display date",{|| FilesAsBar("ok",1,7,"12:30","")})
TryIt(h,"invalid display time",{|| FilesAsBar("ok",1,Date(),NIL,"")})
TryIt(h,"invalid display flags",{|| FilesAsBar("ok",1,Date(),"12:30",NIL)})
TryIt(h,"invalid standard name",{|| PrepName(NIL,"")})
TryIt(h,"invalid directory name",{|| PrepName(NIL,"D")})
list := GetMedia()
Emit(h,"drive list",ValType(list))
Emit(h,"drive restored",saved==DiskName())
FOR i := 1 TO Len(list)
   IF Len(list[i])!=8 .OR. Left(list[i],3)!="[- "
      Emit(h,"bad drive label",list[i])
   ENDIF
NEXT
Emit(h,"class",w:ClassName())
Emit(h,"initial",w:WindowID)
Emit(h,"readonly",w:WindowID := 4)
TryIt(h,"new window",{|| w:NewWindow("","",".OOP")})
TryIt(h,"array class",{|| w:ArrayTab:ClassName()})
Emit(h,"position",w:Row)
Emit(h,"height",w:DeltaRows)
Emit(h,"highlight",w:StandardHighlight)
Emit(h,"flags",w:lShowMedia)
Emit(h,"attributes",w:Attributes)
w:SetPosition(2,3,7)
w:Colors("W/B","R/B")
Emit(h,"height after set",w:DeltaRows)
Emit(h,"lowlight",w:StandardLowlight)
Emit(h,"help",w:Help)
w:lShowMedia := .F.
w:WildCard := "*.OOP"
n := FCreate("CASE.OOP")
FWrite(n,"abc")
FClose(n)
TryIt(h,"read directory",{|| w:RefreshWin()})
Emit(h,"files",Len(w:FileList))
IF Len(w:FileList)>0
   Emit(h,"first filename",Bar2File(w:FileList[1]))
ENDIF
TryIt(h,"array refresh",{|| w:RefreshArr()})
TryIt(h,"mark",{|| w:ArrayTab:Marked[1]:=.T.})
TryIt(h,"marks refresh",{|| w:RefreshMarked()})
IF Len(w:MarkedFiles)>0
   Emit(h,"marked file",w:MarkedFiles[1])
ENDIF
TryIt(h,"size",{|| w:Size()})
TryIt(h,"hide before draw",{|| w:Hide()})
TryIt(h,"mark dialog",{|| MarkFiles(w)})
TryIt(h,"box",{|| w:DrawBox()})
Emit(h,"window number",w:WindowID)
Emit(h,"box label",CharOdd(ScreenStr(1,5,4)))
TryIt(h,"hide box",{|| w:Hide()})
SetFDaTi("CASE.OOP",CToD("04.12.96"),"08:42:00")
view := NCWindow():NewWindow("","","*.OOP")
view:SetPosition(0,0,7)
view:lShowMedia := .F.
view:Show(.T.)
FWrite(snap,SaveScreen(0,0,7,39))
view:Hide()
view := NCWindow():NewWindow("","","*.OOP")
view:SetPosition(0,0,7)
view:lShowMedia := .F.
Keyboard Chr(13)
view:Show()
Emit(h,"selected number",view:SelNum)
Emit(h,"selected path",view:SelChar)
FWrite(snap,SaveScreen(0,0,7,39))
view:Hide()
n := FCreate("NEXT.OOP")
FWrite(n,"xyz")
FClose(n)
SetFDaTi("NEXT.OOP",CToD("04.12.96"),"08:42:00")
view := NCWindow():NewWindow("","","*.OOP")
view:SetPosition(0,0,9)
view:lShowMedia := .F.
Keyboard Chr(22)+Chr(13)
view:Show()
Emit(h,"marked count",Len(view:MarkedFiles))
Emit(h,"marked choice",view:SelChar)
IF Len(view:MarkedFiles)>0
   Emit(h,"marked first",view:MarkedFiles[1])
ENDIF
FWrite(snap,SaveScreen(0,0,9,39))
view:Hide()
Keyboard Chr(13)
TryIt(h,"update message",{|| ForUpdate()})
ErrorBlock({|err| IIf(err:Operation=="ALLTRIM","",Break(err))})
TryIt(h,"mark pattern",{|| MarkFiles(view,.T.)})
view:RefreshMarked()
Emit(h,"marked via dialog",Len(view:MarkedFiles))
TryIt(h,"remove pattern",{|| MarkFiles(view,.F.)})
view:RefreshMarked()
Emit(h,"remaining marks",Len(view:MarkedFiles))
FClose(snap)
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE TryIt(h,label,action)
LOCAL e
BEGIN SEQUENCE
   Emit(h,label,Eval(action))
RECOVER USING e
   Emit(h,label,e:Subsystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation)
END SEQUENCE
RETURN

STATIC PROCEDURE Emit(h,label,v)
LOCAL t := ValType(v)
DO CASE
CASE t=="C"
   v := "["+v+"]"
CASE t=="N"
   v := LTrim(Str(v))
CASE t=="L"
   v := IIf(v,"T","F")
OTHERWISE
   v := t
ENDCASE
FWrite(h,label+"="+v+Chr(13)+Chr(10))
RETURN

FUNCTION ReadModal(fields)
Eval(fields[1]:Block,"*.OOP")
RETURN NIL
