#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), klass, item, other, x := 10
   ErrorBlock({|err| Fail(h,err)})
   Emit(h,"object-h",Object():BasicNew():ClassH)
   Emit(h,"scalar-base-h",ScalarObject():BasicNew():ClassH)
   Emit(h,"symbol-h",Symbol():New("one"):ClassH)
   klass := ErrBox()
   item := klass:New()
   item:description := "failure"
   item:tag := "tag"
   Emit(h,"error",item:description+"/"+item:tag)
   Emit(h,"error-class",item:ClassName)
   item := TBColumn():New("Number",{|| 1})
   Emit(h,"column-heading",item:heading)
   item := TBrowse():New(1,2,14,30)
   Emit(h,"browse-top",item:nTop)
   item := Get():New(1,2,{|v| IIf(v==NIL,x,x:=v)},"X","99")
   Emit(h,"get-name",item:name)
   Emit(h,"get-value",item:VarGet())
   item:VarPut(16)
   Emit(h,"get-set",x)
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Emit(h,label,value)
   IF ValType(value) == "N"
      value := LTrim(Str(value))
   ENDIF
   FWrite(h,label+"="+value+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE Fail(h,err)
   Emit(h,"error",err:subsystem+"/"+LTrim(Str(err:subCode))+"/"+err:operation+"/"+err:description)
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN
CREATE CLASS ErrBox FROM Error
EXPORT:
   VAR tag
END CLASS
