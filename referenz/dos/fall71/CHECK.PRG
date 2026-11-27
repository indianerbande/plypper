PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), i,a:={1}, b:={|| 1}, s:="X", d:=Date()
Emit(h,"no area dbf size",DbfSize())
Emit(h,"no area disk size",DbfDskSize())
Emit(h,"no area field",FieldNum("N"))
Emit(h,"character type",DataType(s))
Emit(h,"numeric type",DataType(1))
Emit(h,"logical type",DataType(.T.))
Emit(h,"date type",DataType(d))
Emit(h,"nil type",DataType(NIL))
Emit(h,"array type",DataType(a))
Emit(h,"block type",DataType(b))
Emit(h,"reference type",DataType(@s))
Emit(h,"array reference type",DataType(@a))
DbCreate("META",{{"NAME","C",12,0},{"AMOUNT","N",8,2},{"READY","L",1,0},{"DUE","D",8,0},{"NOTE","M",10,0}})
USE META
Emit(h,"empty memory",DbfSize())
Emit(h,"empty disk",DbfDskSize())
Emit(h,"field number lowercase",FieldNum("amount"))
Emit(h,"field number trailing",FieldNum("AMOUNT "))
Emit(h,"field number unknown",FieldNum("missing"))
Emit(h,"field number bad",FieldNum(3))
FOR i:=0 TO 5
   Emit(h,"field type "+LTrim(Str(i)),FieldType(i))
   Emit(h,"field size "+LTrim(Str(i)),FieldSize(i))
   Emit(h,"field decimals "+LTrim(Str(i)),FieldDeci(i))
NEXT
APPEND BLANK
REPLACE NAME WITH "ALPHA", NOTE WITH "Text memo"
Emit(h,"memo type",DataType(META->NOTE))
Emit(h,"memo stored as character",DataType("Text memo"))
Emit(h,"appended memory",DbfSize())
Emit(h,"appended disk",DbfDskSize())
APPEND BLANK
Emit(h,"two record memory",DbfSize())
Emit(h,"two record disk",DbfDskSize())
COMMIT
Emit(h,"committed disk",DbfDskSize())
Emit(h,"committed memory",DbfSize())
USE
FClose(h)
ErrorLevel(7)
RETURN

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
