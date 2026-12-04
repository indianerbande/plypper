#include "CTSCAN.CH"
#include "CTKBD.CH"
PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), a:="a"+Chr(30), b:="b"+Chr(48), tab, i
MEMVAR calls, trapArgs, seenMode
PUBLIC calls:=0, trapArgs:="", seenMode:=0
Emit(h,"keyboard type",KbdType())
Emit(h,"header packed uppercase A",Bytes(KS_A))
Emit(h,"header flags",KST_LEFTSHIFT+KST_CTRL+KST_INSERT)
Emit(h,"extended initial",DSetKBios(.F.))
Emit(h,"extended disabled",DSetKBios())
DSetKBios(.T.)
Emit(h,"external window switch",DSetWindow(.T.))
Emit(h,"external window query",DSetWindow())
Emit(h,"linefeed before setting",DSetNoLine(.T.))
Emit(h,"linefeed before reset",DSetNoLine(.F.))
Emit(h,"quit file before setting",DSetQFile(.T.))
Emit(h,"quit file enabled",DSetQFile())
Emit(h,"quit filename",SetQName("KEYS.Q"))
Emit(h,"initial history",Bytes(KeyRead()))
Emit(h,"caps",KSetCaps(.T.))
Emit(h,"num",KSetNum(.T.))
Emit(h,"ins",KSetIns(.T.))
Emit(h,"lock bits",KbdStat())
KSetCaps(.F.)
KSetNum(.F.)
KSetIns(.F.)
Emit(h,"set mapping",SetKXLat(a,b))
Emit(h,"set lockout",SetKXLat(100,-1))
Emit(h,"get lockout",GetKXLat(100))
tab:=GetKXTab()
Emit(h,"serialized",Bytes(tab))
SetKXLat()
Emit(h,"reset table",Len(GetKXTab()))
SetKXTab(tab+"x")
Emit(h,"restored",GetKXLat(a))
Emit(h,"keyboard disable",KbdDisable(.F.))
Emit(h,"keyboard enable",KbdDisable(.T.))
Emit(h,"speed",KbdSpeed(2,8))
Emit(h,"bell",SetBell(440,8))
Emit(h,"bios enqueue",KbdEmulate(a+a))
Emit(h,"untranslated scan",ScanKey())
Emit(h,"translated input",Inkey())
Emit(h,"bios history",Bytes(KeyRead()))
Emit(h,"send virtual",KeySend(a))
Emit(h,"virtual input",InkeyTrap(0))
Emit(h,"after virtual input",Bytes(KeyRead()))
KeySend(Chr(77)+Chr(1))
Emit(h,"legacy extended key",Inkey())
KbdEmulate(I2Bin(100))
Emit(h,"ignored input",Inkey())
Emit(h,"remove mapping",SetKXLat(a))
Emit(h,"remaining table",Bytes(GetKXTab()))
SetKXTab(I2Bin(65)+I2Bin(66)+I2Bin(65)+I2Bin(67))
Emit(h,"first duplicate",GetKXLat(65))
SetKXLat(65,68)
Emit(h,"replace first duplicate",Bytes(GetKXTab()))
SetKXLat()
Emit(h,"overflow",KbdEmulate(Replicate(a,17)))
FOR i:=1 TO 15
   Inkey()
NEXT
Emit(h,"start history",LastKFunc()+"/"+LastKProc()+"/"+Str(LastKLine(),1))
Emit(h,"invalid timer",KeySec(65,0))
Emit(h,"short timer",KeySec(68,-1))
Emit(h,"timer input",InkeyTrap(1))
Emit(h,"timer history",LastKFunc()+"/"+LastKProc()+"/"+Str(LastKLine(),1))
Emit(h,"remove timer",KeySec())
Emit(h,"three timer ticks",KeySec(81,-1,3))
MilliSec(350)
Emit(h,"timer during delay",LastKFunc()+"/"+LastKProc())
Emit(h,"first elapsed tick",Inkey())
Emit(h,"second elapsed tick",Inkey())
Emit(h,"third elapsed tick",Inkey())
Emit(h,"after elapsed ticks",Inkey())
Emit(h,"invalid clock",KeyTime(65,"24:00:00"))
Emit(h,"valid clock",KeyTime(65,"03:02:01"))
Emit(h,"wildcard clock",KeyTime(65,"99:00:00"))
Emit(h,"per second alarm",KeyTime(82,"99:99:99"))
Emit(h,"remove clock",KeyTime())
Emit(h,"input mode",InputMode(.T.))
Emit(h,"missing trap",TrapAnyKey("NoSuch"))
Emit(h,"install any",TrapAnyKey("Handler"))
KbdEmulate(a)
Emit(h,"trapped key",Inkey())
Emit(h,"trap argument",trapArgs)
Emit(h,"remove any",TrapAnyKey())
Emit(h,"install input",TrapInput("Handler",.T.))
Emit(h,"input poll",Inkey())
Emit(h,"input arguments",trapArgs)
Emit(h,"remove input",TrapInput())
Emit(h,"install shift",TrapShift("Handler",64))
KSetCaps(.T.)
Emit(h,"shift poll",Inkey())
Emit(h,"shift arguments",trapArgs)
Emit(h,"remove shift",TrapShift())
Emit(h,"show caps",ShowKey("C",1,1,"CAP","off"))
MilliSec(250)
Emit(h,"show on",Bytes(ScreenStr(1,1,3)))
KSetCaps(.F.)
MilliSec(250)
Emit(h,"show off",Bytes(ScreenStr(1,1,3)))
ShowKey()
Emit(h,"callback count",calls)
TrapInput("Handler",.T.)
KeySend(I2Bin(13))
Emit(h,"get input",GetInput("ab",3,4,.F.))
Emit(h,"get mode",seenMode)
Emit(h,"after get",InputMode())
TrapInput()
Emit(h,"start second timer",KeySec(13,-1))
Emit(h,"timed get",GetInput("cd",3,4,.F.))
Emit(h,"completed timer",LastKFunc())
KeySec()
SetKey(65,{|| NIL})
Emit(h,"binding name",CSetKey(65))
KeySend(I2Bin(65)+I2Bin(66))
Emit(h,"bound trap poll",InkeyTrap())
Emit(h,"bound queue",Inkey())
SetKey(65,NIL)
KbdEmulate(b)
Emit(h,"final input",Inkey())
Emit(h,"quit bytes",Bytes(KeyRead()))
FClose(h)
ErrorLevel(7)
RETURN

PROCEDURE Handler(x,y,z)
MEMVAR calls, trapArgs, seenMode
calls++
seenMode:=InputMode(.T.)
IF ValType(x)=="N"
   trapArgs:=LTrim(Str(x))
ELSEIF ValType(x)=="C"
   trapArgs:=x+"/"+LTrim(Str(y))+"/"+z
ELSE
   trapArgs:="none"
ENDIF
RETURN
STATIC FUNCTION Bytes(s)
LOCAL i,c:=""
FOR i:=1 TO Len(s)
   c+=LTrim(Str(Asc(SubStr(s,i,1))))+"/"
NEXT
RETURN c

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
