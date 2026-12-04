PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a, b, q, d, x
ErrorBlock({|e| Break(e)})
a := Pt()
Emit(out,"point initial",{a:ClassName(),Len(a),a:Row,a:Col,a:Cargo})
a:Init(3,8,"tag")
Emit(out,"point named",{a:ClassName(),a:Row,a:Col,a:Cargo})
Emit(out,"point steps",{ValType(a:Up()),ValType(a:Down()),ValType(a:Left()),ValType(a:Right()),a:Row,a:Col})
Emit(out,"point write row",a:Row:=22)
Emit(out,"point write cargo",a:Cargo:="new")
Emit(out,"point values",{a:Row,a:Col,a:Cargo})
b := OClone(a)
b:Right()
Emit(out,"point cloned",{a:Col,b:Col})
a := Stack()
Emit(out,"stack initial",{a:ClassName(),Len(a),Attempt({||a:Value()})})
Emit(out,"stack init",ValType(a:Init()))
Emit(out,"stack empty",{Attempt({||a:Value()}),Attempt({||a:Pull()})})
Emit(out,"stack push",{ValType(a:Push("first")),ValType(a:Push("second")),a:Value()})
Emit(out,"stack pull",{a:Pull(),a:Value(),a:Pull(),a:Value(),a:Pull()})
q := Queue():Init()
Emit(out,"queue init",{q:ClassName(),Len(q),q:Value(),q:Next()})
Emit(out,"queue add",{ValType(q:Add("one")),ValType(q:Add("two")),q:Value()})
Emit(out,"queue next",{q:Next(),q:Value(),q:Next(),q:Value(),q:Next()})
a := SList():Init()
Emit(out,"slist init",{a:ClassName(),Len(a),a:Value()})
Emit(out,"slist fill",{ValType(a:Append("A")),ValType(a:Append("B")),ValType(a:Add("C")),a:Value()})
Emit(out,"slist traverse",{ValType(a:Head()),a:Value(),ValType(a:Next()),a:Value(),ValType(a:Tail()),a:Value()})
Emit(out,"slist remove",{ValType(a:DelHead()),ValType(a:Head()),a:Value()})
a := DList():Init()
Emit(out,"dlist init",{a:ClassName(),Len(a),a:ItemCount,Attempt({||a:Value()})})
Emit(out,"dlist insert",{ValType(a:AddAfter("A")),ValType(a:AddAfter("B")),ValType(a:AddBefore("C")),a:ItemCount,a:Value()})
Emit(out,"dlist top",{ValType(a:GoTop()),a:Value(),ValType(a:Skip(1)),a:Value(),ValType(a:GoBottom()),a:Value()})
Emit(out,"dlist delete",{ValType(a:Delete()),a:ItemCount,a:Value()})
d := Dictionary():Init()
Emit(out,"dictionary",{d:ClassName(),Len(d),Attempt({||d:Eval("missing")})})
Emit(out,"dict insert",{ValType(d:Put("one",1)),Attempt({||d:Eval("one")}),ValType(d:Put("one",2)),Attempt({||d:Eval("one")})})
Emit(out,"dict case",{Attempt({||d:Eval("ONE")}),Attempt({||d:Remove("one")}),Attempt({||d:Eval("one")})})
FClose(out)
ErrorLevel(7)
RETURN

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
