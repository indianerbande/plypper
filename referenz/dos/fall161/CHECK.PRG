PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), frames := FCreate("SCREENS.BIN")
LOCAL title, fill, frame, text, row, col, erase, delay, colors, choice, mask
LOCAL port, saved, savedColor, savedPos, n
MEMVAR TestStatus, LastPort, Status, PriorStatus
PUBLIC TestStatus := 144, LastPort := NIL, Status := -1, PriorStatus := -1
#ifdef CHECK_RCOOP
Emit(h,"screen entry",_Screen())
Emit(h,"print entry",_Print())
#else
Emit(h,"screen entry",RcScreen())
Emit(h,"print entry",RcPrint())
#endif
Emit(h,"ColorDef",ColorDef())
SetColor("W/B,G/R,R/B,GR/G,B/W")
SetCursor(0)
CLS
SetPos(2,7)
Emit(h,"mask",MenuMask("Service",@fill))
Emit(h,"mask default fill",fill)
Emit(h,"mask cursor",Row()*100+Col())
Frame(frames)
SetColor("W/B,G/R,R/B,GR/G,B/W")
saved := SaveScreen(0,0,24,79)
Emit(h,"box",ShadowBox(3,6,8,26,@frame))
Emit(h,"box frame",frame)
Emit(h,"box cursor",Row()*100+Col())
Frame(frames)
RestScreen(0,0,24,79,saved)
savedPos := Row()*100+Col()
Emit(h,"flag",Flagge(@text,@row,@col,@erase,@delay))
Emit(h,"flag text",text)
Emit(h,"flag row",row)
Emit(h,"flag column",col)
Emit(h,"flag erase",erase)
Emit(h,"flag duration",delay)
Emit(h,"flag cursor restored",Row()*100+Col()==savedPos)
Frame(frames)
saved := SaveScreen(0,0,24,79)
Flagge("temporary",12,20,.T.,0)
Emit(h,"flag restored",saved==SaveScreen(0,0,24,79))
savedColor := SetColor()
SetKey(126,{|caller,line,field| KeySite(h,frames,caller,line,field)})
title := "Dispatch"
Keyboard "~"+Chr(13)
Emit(h,"yes",JaNein(@title,"Release order?",@choice,@colors))
Emit(h,"yes title",title)
Emit(h,"yes default",choice)
Emit(h,"yes colors",colors)
Keyboard Chr(27)
Emit(h,"yes Escape",JaNein())
Emit(h,"yes restored",saved==SaveScreen(0,0,24,79))
colors := NIL
Keyboard "~"+Chr(13)
Emit(h,"choice",Nachfrage("Service","Select|one item",{" First "," Second "},2,@colors))
Emit(h,"choice colors",colors)
Emit(h,"choice cursor",Row()*100+Col())
Keyboard Chr(27)
Emit(h,"choice Escape",Nachfrage())
colors := NIL
text := NIL
SetKey(126,{|caller,line,field| InspectGet(h,frames,caller,line,field)})
Keyboard "~ab"+Chr(13)
Emit(h,"input",Eingabe("Text","Code",@text,4,"!!!!",@colors))
Emit(h,"input initial",text)
Emit(h,"input colors",colors)
Keyboard "~"+Chr(27)
Emit(h,"input Escape",Eingabe("Cancel","Keep","Old",3,@mask))
Emit(h,"input mask",mask)
Emit(h,"input restored",saved==SaveScreen(0,0,24,79))
SetKey(126,{|caller,line,field| KeySite(h,frames,caller,line,field)})
colors := NIL
text := NIL
row := NIL
Keyboard "~z"
Emit(h,"wait",WaitForKey(@text,@colors,@row))
Emit(h,"wait message",text)
Emit(h,"wait colors",colors)
Emit(h,"wait row",row)
Keyboard "~z"
Emit(h,"taste",Taste())
Keyboard "~z"
Emit(h,"for update",CheckUpdateMain())
Keyboard "~z"
Emit(h,"show error",ShowError(17,4,22,25,"Warehouse"))
Emit(h,"error restored",saved==SaveScreen(0,0,24,79))
Emit(h,"error missing",ShowError())
Emit(h,"colors restored",savedColor==SetColor())
Emit(h,"printer ready",CheckPrn(@port))
Emit(h,"printer default",port)
Emit(h,"printer passed",LastPort)
Emit(h,"status before query",PriorStatus)
SetKey(126,{|caller,line,field| PrinterSite(h,frames,caller,line,field)})
FOR n := 1 TO 3
   TestStatus := {41,40,32}[n]
   Keyboard "~z"
   Emit(h,"printer event",CheckPrn(2))
   Emit(h,"printer event port",LastPort)
NEXT
Emit(h,"caller status",Status)
Emit(h,"printer restored",saved==SaveScreen(0,0,24,79))
SetKey(126,NIL)
FClose(frames)
FClose(h)
ErrorLevel(7)
RETURN

* The application controls the DOS status byte so all printer warning paths can run.
FUNCTION PrintStat(port)
MEMVAR LastPort, TestStatus, PriorStatus, Status
PriorStatus := Status
LastPort := port
RETURN TestStatus

STATIC FUNCTION CheckUpdateMain()
RETURN ForUpdate()

STATIC PROCEDURE PrinterSite(h,frames,caller,line,field)
MEMVAR Status
Emit(h,"driver status",Status)
KeySite(h,frames,caller,line,field)
RETURN

STATIC PROCEDURE KeySite(h,frames,caller,line,field)
Emit(h,"key caller",caller)
Emit(h,"key line",line)
Emit(h,"key field",field)
Frame(frames)
RETURN

STATIC PROCEDURE InspectGet(h,frames,caller,line,field)
MEMVAR InputObj
Emit(h,"GET caller",caller)
Emit(h,"GET line",line)
Emit(h,"GET field",field)
Emit(h,"GET name",InputObj:Name)
Emit(h,"GET picture",InputObj:Picture)
Emit(h,"GET colors",InputObj:ColorSpec)
Frame(frames)
RETURN

STATIC PROCEDURE Frame(handle)
FWrite(handle,SaveScreen(0,0,24,79))
RETURN

STATIC PROCEDURE Emit(handle,label,value)
LOCAL s := "", t := ValType(value)
DO CASE
CASE t=="C"
   s := value
CASE t=="N"
   s := LTrim(Str(value))
CASE t=="L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(handle,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
