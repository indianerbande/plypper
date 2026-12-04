PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a, b
ErrorBlock({|err| Break(err)})
SET ALTERNATE TO OUTPUT.TXT
SET ALTERNATE ON
a := SList():Init("start"):Append("end")
Emit(out,"display single",ValType(a:Display()))
Emit(out,"display single position",a:Value())
a := DList():Init():AddAfter("A"):AddAfter("B"):AddAfter("C")
a:Skip(1)
Emit(out,"display double",ValType(a:Display()))
Emit(out,"display double position",a:Value())
a := Stack():Init("S"):Push("T")
Emit(out,"display stack",ValType(a:Display()))
a := Queue():Init("Q"):Add("R")
Emit(out,"display queue",ValType(a:Display()))
SET ALTERNATE OFF
SET ALTERNATE TO
a := Pt():Init(3,8)
a:Init(1)
Emit(out,"point second init",{a:Row,a:Col,a:Cargo})
a := DList():Init()
Emit(out,"go empty",{ValType(a:GoTop()),ValType(a:GoBottom()),Attempt({||a:_Value("empty")})})
b := ListItem():Init()
Emit(out,"item order",{b[1],b[2],b[3]})
a := Dictionary():Init(5)
Emit(out,"dict size",Len(a[1]))
a := ChildPoint():Init(7,8,"cargo")
Emit(out,"inherited point",{a:ClassName(),a:Row,ValType(a:Advance()),a:Col,a:Cargo})
Emit(out,"base class independent",{Pt():ClassName(),Pt():Col})
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION ChildPoint()
STATIC handle
IF handle==NIL
   ChyClassDef("ChildPoint")
   ChyInherit(Pt())
   ChyMethod("Advance",{|self| Eval(SuperBlock("PT","RIGHT"),self)})
   handle := NewClassDef("ChildPoint")
ENDIF
RETURN NewObject(handle)

STATIC FUNCTION Attempt(block)
LOCAL caught, result
BEGIN SEQUENCE
   result := Eval(block)
RECOVER USING caught
   result := caught:Subsystem+"/"+LTrim(Str(caught:SubCode))+"/"+caught:Operation
END SEQUENCE
RETURN result

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value), i
IF t == "A"
   FOR i := 1 TO Len(value)
      Emit(out,label,value[i])
   NEXT
   RETURN
ENDIF
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := LTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN
