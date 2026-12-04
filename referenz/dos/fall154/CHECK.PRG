#include "OOP.CH"

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), input := KeyInput(), desk, menu, msg, before, prior, selected
LOCAL screen := FCreate("INPUT.BIN")
MEMVAR oSystem
INITIALIZE SYSTEM
DEFINE DESKTOP desk HEADER "Header" FOOTER "Footer" BACKGROUND "."
SHOW DESKTOP desk
HIDE DESKTOP desk
DEFINE MESSAGE msg HEADER "Read" MESSAGE "Enter text" TIMEOUT 1 AUTORESTORE
Emit(h,"message class",msg:ClassName())
DEFINE POPUP menu ON 3, 5 ACTIVATE 1 BOX DOUBLE
DEFINE PROMPT "Edit" FOR menu
Keyboard Chr(13)
POPUP menu TO selected
HIDE POPUP menu
Emit(h,"selection",LTrim(Str(selected)))
ClearWin(0,0,24,79,"W/B",".")
oSystem:oColors:Enhanced := "G+/N"
oSystem:oMenuColor:Messages := "B/W"
oSystem:oMenuColor:Alerts := "W+/R"
prior := ErrorBlock({|err| IIf(err:Operation=="ALLTRIM","",Break(err))})
input:NewKeyInput("","!!!!!",5,"Choose","Title")
ErrorBlock(prior)
before := SaveScreen(0,0,24,79)
input:Read()
FWrite(screen,SaveScreen(0,0,24,79))
Emit(h,"edited",input:Value)
Emit(h,"input class",input:oWindow:ClassName())
input:Hide()
Emit(h,"restored",IIf(before==SaveScreen(0,0,24,79),"yes","no"))
FWrite(screen,SaveScreen(0,0,24,79))
FClose(screen)
RESET SYSTEM
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,label,text)
FWrite(h,label+"="+text+Chr(13)+Chr(10))
RETURN
