#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), parent, child, klass, n := 8
   ErrorBlock({|err| Break(err)})
   parent := ParBox():New()
   child := KidBox():New()
   klass := KidBox()
   parent:nVal := 11
   child:nVal := 33
   child:target := parent
   child:BumpIt(@n)
   Emit(h,"ref",n)
   Emit(h,"override",child:Show())
   Emit(h,"perform",child:Perform(Symbol():Show))
   Emit(h,"direct",child:BaseShow())
   Emit(h,"inherited-var",child:value)
   child:value := 44
   Emit(h,"alias-write",child:nVal)
   Emit(h,"forward-get",child:width)
   child:width := 55
   Emit(h,"forward-set",parent:nVal)
   Emit(h,"forward-method",child:display())
   Emit(h,"class-alias",klass:Info())
   Emit(h,"null",ValType(child:Empty()))
   Emit(h,"class-name",child:ClassName)
   Emit(h,"class-handle",ValType(child:ClassH))
   Emit(h,"super-name",child:Super:ClassName)
   BEGIN SEQUENCE
      child:Pending()
   RECOVER USING n
      Emit(h,"deferred",n:subsystem+"/"+LTrim(Str(n:subCode))+"/"+n:operation+"/"+n:description)
   END SEQUENCE
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Emit(h,label,value)
   IF ValType(value) == "N"
      value := LTrim(Str(value))
   ENDIF
   FWrite(h,label+"="+value+Chr(13)+Chr(10))
RETURN
