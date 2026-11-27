PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), oFirst, oSecond, oChild, oEmpty, nShared, oProbe
oFirst := Counter():New(4)
oSecond := Counter():New(20)
Emit(h,"class object is object",ValType(Counter()))
Emit(h,"instance is object",ValType(oFirst))
Emit(h,"class factory identity",Counter()==Counter())
Emit(h,"instance identity",oFirst==oFirst)
Emit(h,"different instances",oFirst==oSecond)
Emit(h,"first add",oFirst:Step(3))
Emit(h,"second stays separate",oSecond:Value())
Emit(h,"nested private method",oFirst:Double())
oFirst:cLabel := "first"
Emit(h,"exported write",oFirst:cLabel)
Emit(h,"exported field on second",ValType(oSecond:cLabel))
oChild := Boosted():New(10)
Emit(h,"inherited init",oChild:Value())
Emit(h,"overridden method",oChild:Step(3))
Emit(h,"base field mutated",oChild:Value())
Emit(h,"protected method",oChild:ProtectedValue())
nShared := 1
Emit(h,"method by reference",oChild:Bump(@nShared))
Emit(h,"reference after method",nShared)
oEmpty := Counter():BasicNew()
Emit(h,"basic new skips init",ValType(oEmpty:Value()))
Emit(h,"alias observes same object",oFirst:Link():Step(1))
Emit(h,"original alias updated",oFirst:Value())
oProbe := Boosted():New(5)
Emit(h,"instance name",oProbe:ClassName())
Emit(h,"class name",Boosted():ClassName())
Emit(h,"instance class",oProbe:Class()==Boosted())
Emit(h,"class class name",Boosted():Class():ClassName())
Emit(h,"kind of parent",oProbe:IsKindOf(Counter()))
Emit(h,"kind of self",oProbe:IsKindOf(Boosted()))
Emit(h,"parent not child",Counter():New(1):IsKindOf(Boosted()))
Emit(h,"outside super",oProbe:Super:Step(2))
Emit(h,"after super",oProbe:Value())
Emit(h,"perform",oProbe:Perform("Step", 2))
Emit(h,"perform case insensitive",oProbe:Perform("vALue"))
Emit(h,"default property no parentheses",oProbe:Value)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="N"
 c:=LTrim(Str(x,12,0))
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
