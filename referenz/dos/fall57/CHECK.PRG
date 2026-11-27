PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), f
SET COLOR TO W/N
CLS
@ 0,0 SAY "AB" COLOR "W/B"
@ 0,2 SAY "CD" COLOR "R/W"
@ 1,0 SAY "EF" COLOR "R/W"
Cells(h,"before",0,0,4)
Emit(h,"one color return",ColorWin(0,1,1,2,30,116))
Cells(h,"top after selective",0,0,4)
Cells(h,"lower after selective",1,0,3)
Emit(h,"whole color return",ColorRepl(49,23))
Cells(h,"top after full recolor",0,0,4)
Cells(h,"lower after full recolor",1,0,3)
Emit(h,"screen size",2*(MaxRow()+1)*(MaxCol()+1))
Emit(h,"first screen stored",ScreenFile("SCREEN.BIN"))
Emit(h,"file size first",FileSize("SCREEN.BIN"))
@ 0,0 SAY "NEW!" COLOR "B/G"
Emit(h,"append second screen",ScreenFile("SCREEN.BIN",.T.))
Emit(h,"file size after append",FileSize("SCREEN.BIN"))
Emit(h,"first screen restored",FileScreen("SCREEN.BIN",0))
Cells(h,"restored first page",0,0,4)
Emit(h,"second screen restored",FileScreen("SCREEN.BIN",4000))
Cells(h,"restored second page",0,0,4)
CSetSafety(.T.)
Emit(h,"safe overwrite",ScreenFile("SCREEN.BIN"))
CSetSafety(.F.)
Emit(h,"missing screen",FileScreen("MISSING.BIN"))
f:=FCreate("SHORT.BIN")
FWrite(f,"Z"+Chr(77)+"Y")
FClose(f)
Emit(h,"partial screen read",FileScreen("SHORT.BIN"))
Cells(h,"after partial screen read",0,0,4)
Emit(h,"rewrite and trim",ScreenFile("SCREEN.BIN",.T.,0,.T.))
Emit(h,"after trim file size",FileSize("SCREEN.BIN"))
Emit(h,"write past end of screen file",ScreenFile("SCREEN.BIN",.T.,5000))
Emit(h,"size after offset",FileSize("SCREEN.BIN"))
SETMODE(50,80)
Emit(h,"lines after setmode",MaxRow()+1)
@ 49,0 SAY "END" COLOR "W/B"
Emit(h,"save 50-line page",ScreenFile("VGA50.BIN"))
Emit(h,"50-line file size",FileSize("VGA50.BIN"))
@ 49,0 SAY "XXX" COLOR "R/W"
Emit(h,"restore 50-line page",FileScreen("VGA50.BIN"))
Cells(h,"row 49 after restore",49,0,3)
SETMODE(25,80)
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Cells(h,cLabel,row,col,count)
LOCAL c := ScreenStr(row,col,count), i, out := ""
FOR i:=1 TO Len(c)
 out += LTrim(Str(Asc(SubStr(c,i,1)),5,0)) + "/"
NEXT
Emit(h,cLabel,out)
RETURN
PROCEDURE Emit(h,cLabel,x)
IF ValType(x)=="N"
 x:=LTrim(Str(x,12,0))
ENDIF
FWrite(h,cLabel+"="+x+Chr(13)+Chr(10))
RETURN
