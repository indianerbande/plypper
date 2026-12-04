PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a, i, clip, v
LOCAL sRow:=0,sCol:=0,sLen:=1,shot:=""
SetKey(126,{|| shot:=Capture(sRow,sCol,sLen)})
SET COLOR TO W/N,N/W
SETCURSOR(1)
CLS
Emit(h,"colors",ColorDef())
Emit(h,"background",MenuMask("TPC"," "))
Emit(h,"clear character",GetClearB())
Emit(h,"mask sample",CharOdd(ScreenStr(0,37,5))+CharOdd(ScreenStr(3,0,2)))
SetPos(2,7)
Emit(h,"temporary flag",Flagge("F",3,4,.T.))
Emit(h,"flag restored",CharOdd(ScreenStr(5,7,3)))
Emit(h,"cursor after flag",Str(Row(),2)+Str(Col(),2))
Emit(h,"permanent flag",Flagge("A",3,4,.F.))
Emit(h,"flag text",CharOdd(ScreenStr(5,6,3)))
Emit(h,"shadow",ShadowBox(3,4,7,15,"12345678*"))
Emit(h,"shadow top",CharOdd(ScreenStr(3,4,12)))
Emit(h,"shadow body",CharOdd(ScreenStr(4,4,12)))
Emit(h,"shadow attr",Asc(CharEven(ScreenStr(8,16,1))))
clip:=SaveScreen(0,0,24,79)
SetPos(2,7)
sRow:=10
sCol:=36
sLen:=4
KEYBOARD "~ab"+Chr(13)
Emit(h,"entry picture",Eingabe("T","Value",Space(5),5,"!!!!!"))
Emit(h,"visible entry",shot)
Emit(h,"entry cursor",Str(Row(),2)+Str(Col(),2)+Str(SetCursor(),2))
Emit(h,"entry restored",clip==SaveScreen(0,0,24,79))
sRow:=8
sCol:=34
sLen:=11
KEYBOARD "~"+Chr(13)
Emit(h,"yes",JaNein("T","?", "JA"))
Emit(h,"visible menu",shot)
KEYBOARD Chr(13)
Emit(h,"no",JaNein("T","?", "ja"))
KEYBOARD Chr(27)
Emit(h,"cancel",JaNein("T","?"))
KEYBOARD "k"
Emit(h,"wait",WaitForKey("Test","W+/R",11))
KEYBOARD "k"
Emit(h,"key",Taste())
sRow:=12
sCol:=17
sLen:=46
KEYBOARD "~k"
Emit(h,"notice",ForUpdate())
Emit(h,"visible notice",shot)
Emit(h,"missing rectangle",ShowError())
KEYBOARD "k"
Emit(h,"marked rectangle",ShowError(17,8,18,21))
SetPos(6,12)
KEYBOARD Chr(13)
Emit(h,"choice",Nachfrage("T","One|Two",{" A "," B "},2))
Emit(h,"choice cursor",Str(Row(),2)+Str(Col(),2))
SetPos(4,8)
KEYBOARD "B"
Emit(h,"popup",Popup("Alpha|Beta",2,4))
Emit(h,"popup cursor",Str(Row(),2)+Str(Col(),2))
KEYBOARD Chr(27)
Emit(h,"popup2 cancel",Popup2("Alpha|Beta",2,4,1,"W+/B",.T.))
Emit(h,"dialogs restored",clip==SaveScreen(0,0,24,79))
KEYBOARD Chr(13)
Emit(h,"popup2 select",Popup2("First|Last",4,5,0,"W+/B",.F.))
Emit(h,"popup2 text",CharOdd(ScreenStr(7,7,9)))
Emit(h,"popup2 attr",Asc(CharEven(ScreenStr(4,5,1))))
SetPos(1,9)
sRow:=11
sCol:=38
sLen:=3
KEYBOARD "pw~"+Chr(13)
Emit(h,"password",GetPwd())
Emit(h,"password field",shot)
Emit(h,"password cursor",Str(Row(),2)+Str(Col(),2))
FOR i:=0 TO 255
 a:=Asc2BigStr(Chr(i))
 Emit(h,"glyph "+Str(i,3),a[1]+a[2]+a[3])
NEXT
Emit(h,"compound glyph",Asc2BigStr("Ab")[1])
Emit(h,"empty glyph",Asc2BigStr("")[1])
Emit(h,"big letters",DrawChar(10,6,"Hb",3))
Emit(h,"big text",CharOdd(ScreenStr(10,6,11)))
Emit(h,"big cursor",Str(Row(),2)+Str(Col(),2))
Emit(h,"omitted glyph",Asc2BigStr()[1])
SetPos(11,14)
Emit(h,"omitted position",DrawChar(,,"A"))
Emit(h,"default cursor",Str(Row(),2)+Str(Col(),2))
Emit(h,"empty text",DrawChar(3,5,""))
Emit(h,"empty cursor",Str(Row(),2)+Str(Col(),2))
Emit(h,"screen edge",DrawChar(23,78,"12"))
Emit(h,"edge text",CharOdd(ScreenStr(23,78,2)))
Emit(h,"edge cursor",Str(Row(),2)+Str(Col(),2))
SetPos(0,0)
Emit(h,"missing font",SetTpcFont())
v:=FCreate("CHECK.FNT")
FWrite(v,Replicate("A",4096))
FClose(v)
Emit(h,"load font",SetTpcFont())
Emit(h,"loaded bytes",Left(GetFont(2),4))
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION Capture(sRow,sCol,sLen)
LOCAL saved:=ScreenStr(sRow,sCol,sLen)
RETURN CharOdd(saved)+Left(CharEven(saved),1)

STATIC PROCEDURE Emit(h,label,v)
LOCAL s:=ValType(v)
DO CASE
CASE s=="N"
 s:=s+"/"+LTrim(Str(v,20,0))
CASE s=="L"
 s:=s+"/"+IIf(v,"yes","no")
CASE s=="C"
 s:=s+"/"+v
ENDCASE
FWrite(h,label+"="+s+Chr(13)+Chr(10))
RETURN
