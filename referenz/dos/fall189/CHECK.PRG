PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), a, b, d, x, e
ErrorBlock({|err| Break(err)})
a := Pt():Init()
Emit(out,"point omitted",{a:Row,a:Col,a:Cargo,Attempt({||a:Down()})})
a := Pt():Init("A",2,"Z")
Emit(out,"point any type",{a:Row,a:Col,a:Cargo,Attempt({||a:Up()})})
a := ListItem()
Emit(out,"item initial",{a:ClassName(),Len(a),a:Value,a:Next,a:Previous})
a:Init("v","second","third")
Emit(out,"item set",{a:Value,a:Next,a:Previous})
a:Value := "new"
a:Next := "next"
a:Previous := "previous"
Emit(out,"item written",{a:Value,a:Next,a:Previous})
a := SList():Init("seed")
Emit(out,"slist seed",{a:Value(),a:Start,a:Finish,a:Current})
Emit(out,"slist edits",{ValType(a:Append("tail")),ValType(a:Insert("head")),ValType(a:Head()),a:Value()})
Emit(out,"slist edits",{ValType(a:Next()),a:Value(),ValType(a:DelNext()),ValType(a:Tail()),a:Value()})
Emit(out,"slist boundary",{ValType(a:Next()),a:Value(),ValType(a:DelHead()),ValType(a:Head()),a:Value()})
Emit(out,"slist last",{ValType(a:DelHead()),a:Value(),ValType(a:Tail()),a:Value()})
a := SList():Init()
a:Append("first")
Emit(out,"slist empty append",{a:Value(),ValType(a:Head()),a:Value(),ValType(a:Next()),a:Value()})
a := DList():Init("seed")
Emit(out,"dlist seed",{a:ItemCount,a:Value(),a:First,a:Last,a:Current})
a:AddAfter("tail")
a:AddBefore("head")
Emit(out,"dlist bounds",{a:Skip(0),a:Value(),a:Skip(-12),a:Value(),a:Skip(12),a:Value()})
Emit(out,"dlist update",{ValType(a:Value("edited")),a:Value(),Attempt({||a:Value:="property"}),a:Value()})
a:GoTop()
Emit(out,"dlist removals",{ValType(a:Delete()),a:Value(),ValType(a:Delete()),a:Value(),ValType(a:Delete()),a:Value()})
Emit(out,"dlist empty delete",{Attempt({||a:Delete()}),Attempt({||a:Skip(-1)}),Attempt({||a:Skip(1)}),Attempt({||a:Skip(0)}),Attempt({||a:Value()})})
a := Stack():Init("seed")
Emit(out,"stack seed",{a:List,Attempt({||a:Value()})})
b := Queue():Init("seed")
Emit(out,"queue seed",{b:List,Attempt({||b:Value()})})
d := Dictionary():Init()
d:Put("one",1)
d:Put("two",2)
d:Put("ONE",3)
d:Put("one",4)
Emit(out,"dictionary read",{Attempt({||d:OAt("one")}),Attempt({||d:OAt("ONE")}),Attempt({||d:OAt("missing")})})
Emit(out,"dictionary data",ValType(d:Data))
Emit(out,"dictionary eval",Attempt({||d:Eval({|key,value| Pair(out,"pair",key,value)})}))
Emit(out,"dictionary pair",Attempt({||d:PutPair({"three",3})}))
Emit(out,"dictionary remove",{ValType(d:Remove("one")),Attempt({||d:OAt("one")})})
Emit(out,"dictionary eval",Attempt({||d:Eval({|key,value| Pair(out,"pair left",key,value)})}))
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Pair(out,label,key,value)
Emit(out,label+" key type",ValType(key))
Emit(out,label+" value type",ValType(value))
Emit(out,label,key)
Emit(out,label,value)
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
