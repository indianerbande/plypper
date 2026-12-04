#include "set.ch"

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), c, m, p, s, t, i, v, e
MEMVAR oSystem
LOCAL old := ErrorBlock({|err| Break(err)})
BEGIN SEQUENCE
   IsSupervisor()
RECOVER USING e
   LogIt(h,"missing system",e:SubSystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation)
END SEQUENCE
FOR i := 1 TO 8
   v := {NIL,"","W","W/B","B+/W*","/R/G","B//R","b/r,w/n"}[i]
   LogIt(h,"swap",SwapColors(v))
   LogIt(h,"blink",BlinkColors(v))
   LogIt(h,"edge",KantenFarbe(v))
NEXT
LogIt(h,"rgb",Hex3(RGB2String(-1,256,12.9)))
LogIt(h,"rgb defaults",Hex3(RGB2String()))
LogIt(h,"swap default",SwapColors(@v))
v := NIL
LogIt(h,"blink reference",BlinkColors(@v))
LogIt(h,"blink argument",v)
v := NIL
LogIt(h,"default RGB reference",Hex3(RGB2String(@v)))
LogIt(h,"RGB argument",v)
v := NIL
i := NIL
SetColReg(@v,@i)
LogIt(h,"default index",v)
LogIt(h,"default register",Hex3(i))
BEGIN SEQUENCE
   RGB2String("bad")
RECOVER USING e
   LogIt(h,"bad rgb",e:SubSystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation)
END SEQUENCE
TryIt(h,"bad palette index",{|| SetColReg("red","rgb")})
TryIt(h,"bad palette bytes",{|| SetColReg(1,17)})
TryIt(h,"missing edge",{|| Kante()})
TryIt(h,"edge argument type",{|| Kante(1,1,3,7,"N/B",7)})
TryIt(h,"missing channels",{|| Palette():SetRegister()})
TryIt(h,"unconfigured palette",{|| Palette():SetPalette()})
TryIt(h,"unconfigured system",{|| System():SetSystem()})
TryIt(h,"unconfigured settings",{|| SystemSet():RefreshSets()})
TryIt(h,"new system settings default",{|| SystemSet():Default()})
LogIt(h,"invalid register",SetColReg(16,"bad"))
c := Colors()
LogIt(h,"colors class",c:ClassName())
LogIt(h,"fresh",c:ColorSpec)
c:NewColor()
LogIt(h,"no parameter",c:Standard)
c:Default()
LogIt(h,"default",c:ColorSpec)
c:NewColor("B/W,,R/G,N/W,GR+/B")
LogIt(h,"before invert",c:Standard+"|"+c:Enhanced+"|"+c:Border+"|"+c:Background+"|"+c:Unselected)
c:Invert()
LogIt(h,"inverted",c:ColorSpec)
LogIt(h,"after invert",c:Standard+"|"+c:Enhanced+"|"+c:Border+"|"+c:Background+"|"+c:Unselected)
c:Default()
c:Save()
LogIt(h,"saved",c:PriorColor)
c:Set()
LogIt(h,"set",SetColor())
c:Restore()
LogIt(h,"restored",SetColor())
m := MenuColors():Default()
LogIt(h,"menu",m:Highlight+","+m:LowLight+","+m:Inactive+","+m:HotKeyHigh+","+m:HotKeyLow+","+m:Messages+","+m:Alerts+","+m:Background+","+m:Shadows)
FOR i := 1 TO 3
   v := {m:Alerts,"GB/BR","BR/GB"}[i]
   LogIt(h,"color number "+v,ColorToN(v))
   ColorWin(2,2,2,2,v)
   LogIt(h,"window attribute",ScreenAttr(2,2))
   @ 2,2 SAY "X" COLOR v
   LogIt(h,"SAY attribute",ScreenAttr(2,2))
NEXT
m:NewMenuColors("a,,b,c")
LogIt(h,"partial menu",m:Highlight+"|"+m:LowLight+"|"+m:Inactive+"|"+m:Shadows)
p := Palette():NewPalette()
FOR i := 1 TO Len(p:Register)
   LogIt(h,"palette",Hex3(p:Register[i]))
NEXT
p:SetRegister(9,8,7,6)
LogIt(h,"changed register",Hex3(p:Register[10]))
p:SetPalette()
LogIt(h,"VGA",Hex3(RGB2String(GetVgaPal(9,"R"),GetVgaPal(9,"G"),GetVgaPal(9,"B"))))
SetColReg(9,RGB2String(1,2,3))
LogIt(h,"VGA again",Hex3(RGB2String(GetVgaPal(9,"R"),GetVgaPal(9,"G"),GetVgaPal(9,"B"))))
s := System()
LogIt(h,"fresh system",s:Supervisor)
t := SystemSet():NewSet()
LogIt(h,"refresh return",t:RefreshSets():ClassName())
LogIt(h,"readonly settings",t:SaveField := "protected")
LogIt(h,"settings count",Len(t:SetField))
FOR i := 1 TO Len(t:SetField)
   LogIt(h,"option "+LTrim(Str(i)),Show(t:SetField[i])+"|"+Show(t:SaveField[i]))
NEXT
LogIt(h,"set key 14 was",Set(14,10))
LogIt(h,"set key 14 now",Set(14))
FOR i := 1 TO 5
   Set(14,{0,1,50,80,9000}[i])
   LogIt(h,"typeahead",Set(14))
NEXT
t:SetField[_SET_WRAP] := .F.
t:RefreshSets()
LogIt(h,"refresh",Set(35))
LogIt(h,"fixed menu selection",SelectUp())
LogIt(h,"system date",DToC(SToD("19960131")))
KEYBOARD "x"
t:RefreshSets()
LogIt(h,"buffer after refresh",InKey())
t:SetField[_SET_WRAP] := .T.
t:RefreshSets()
LogIt(h,"wrapping menu selection",SelectUp())
t:RestoreSets()
LogIt(h,"restore",Set(35))
LogIt(h,"restored menu selection",SelectUp())
LogIt(h,"restored date",DToC(SToD("19960131")))
t:SetField[_SET_CONSOLE] := .F.
t:SetField[_SET_EXTRA] := .T.
t:SetField[_SET_EXTRAFILE] := "EXTRA.TXT"
t:RefreshSets()
@ 12,5 SAY "positioned"
?? "console"
? "newline"
t:RestoreSets()
LogIt(h,"extra output exists",File("EXTRA.TXT"))
IF File("EXTRA.TXT")
   LogIt(h,"extra file",CharRepl(Chr(13)+Chr(10),MemoRead("EXTRA.TXT"),"RN"))
ENDIF
LogIt(h,"file was closed",Set(22,"AUXCOPY"))
LogIt(h,"stored name",Set(22))
Set(21,.T.)
Set(17,.F.)
?? "first"
Set(22,"")
Set(22,"AUXCOPY",.T.)
?? "added"
Set(22,"")
t:SetField[_SET_EXTRAFILE] := "REFRESH.PRN"
t:SetField[_SET_EXTRA] := .T.
t:SetField[_SET_CONSOLE] := .F.
t:RefreshSets()
?? "before"
t:RefreshSets()
?? "after"
t:RestoreSets()
LogIt(h,"reopened output",MemoRead("REFRESH.PRN"))
Set(21,.F.)
Set(17,.T.)
LogIt(h,"extra extension",File("AUXCOPY.TXT"))
LogIt(h,"extra PRN",File("AUXCOPY.PRN"))
IF File("AUXCOPY.PRN")
   LogIt(h,"append content",MemoRead("AUXCOPY.PRN"))
ENDIF
LogIt(h,"make",MakeSystem())
LogIt(h,"public class",oSystem:ClassName())
LogIt(h,"children",oSystem:oColors:ClassName()+"/"+oSystem:oPalette:ClassName()+"/"+oSystem:oMenuColor:ClassName()+"/"+oSystem:oSets:ClassName())
LogIt(h,"password",oSystem:SVPasswort)
LogIt(h,"debug",oSystem:Debug)
SetSVPasswort("","unprivileged")
SetSupervisor("x")
LogIt(h,"wrong",IsSupervisor())
SetSupervisor("")
LogIt(h,"empty password",IsSupervisor())
SetSVPasswort("bad","ignored")
SetSVPasswort("")
SetSVPasswort("","open")
LogIt(h,"new password",oSystem:SVPasswort)
UnSetSupervisor()
SetSupervisor("")
LogIt(h,"old password",IsSupervisor())
SetSupervisor("open")
MakeSystem()
LogIt(h,"make again",IsSupervisor())
oSystem:UnSetSystem()
LogIt(h,"reset color",SetColor())
@ 3, 5 SAY "test" COLOR "N/G"
Kante(2,4,4,9,"W/B",.F.,.F.)
LogIt(h,"edge cells",HexCells(2,4,4,9))
Kante(2,4,4,9,"B/W",.T.,.T.)
LogIt(h,"swapped edge cells",HexCells(2,4,4,9))
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION HexCells(t,l,b,r)
LOCAL s := SaveScreen(t,l,b,r), i, out := ""
FOR i := 1 TO Len(s)
   out += NToC(Asc(SubStr(s,i,1)),16,2,"0")
NEXT
RETURN out

STATIC FUNCTION Hex3(s)
RETURN NToC(Asc(SubStr(s,1,1)),16,2,"0")+NToC(Asc(SubStr(s,2,1)),16,2,"0")+NToC(Asc(SubStr(s,3,1)),16,2,"0")

STATIC FUNCTION Show(v)
DO CASE
CASE ValType(v)=="C"
   RETURN "["+v+"]"
CASE ValType(v)=="N"
   RETURN LTrim(Str(v))
CASE ValType(v)=="L"
   RETURN IIf(v,"T","F")
ENDCASE
RETURN ValType(v)

STATIC PROCEDURE LogIt(h,label,v)
FWrite(h,label+"="+Show(v)+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE TryIt(h,label,action)
LOCAL e, v
BEGIN SEQUENCE
   v := Eval(action)
   LogIt(h,label,v)
RECOVER USING e
   LogIt(h,label,e:SubSystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation)
END SEQUENCE
RETURN

STATIC FUNCTION SelectUp()
LOCAL n := 1
@ 10,10 PROMPT "First"
@ 11,10 PROMPT "Last"
KEYBOARD Chr(5)+Chr(13)
MENU TO n
RETURN n
