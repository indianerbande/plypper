#include "CLASS(Y).CH"
PROCEDURE Main()
   LOCAL h := FCreate("RESULT.TXT"), parent := FieldBase(), item := FieldKid(), receiver := Receiver():New()
   ErrorBlock({|err| Fail(h,err)})
   parent:Value := 11
   item:Value := 22
   item:Target := receiver
   Out(h,"class-alias",item:Saved)
   item:Saved := 33
   Out(h,"class-alias-write",item:Value)
   Out(h,"parent-distinct",parent:Value)
   receiver:field := 44
   Out(h,"class-field-forward",item:slot)
   item:slot := 55
   Out(h,"class-field-write",receiver:field)
   Out(h,"class-method-forward",item:description())
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Out(h,tag,value)
   IF ValType(value) == "N"
      value := LTrim(Str(value))
   ENDIF
   FWrite(h,tag+"="+value+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE Fail(h,e)
   Out(h,"error",e:subsystem+"/"+LTrim(Str(e:subCode))+"/"+e:operation+"/"+e:description)
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN
CREATE CLASS FieldBase
EXPORT:
   CLASS VAR Value
END CLASS
CREATE CLASS FieldKid FROM FieldBase
EXPORT:
   CLASS VAR Target
   CLASS VAR Saved IS Value
   CLASS VAR Slot IS Field TO Target
   CLASS MESSAGE description IS label TO Target
END CLASS
CREATE CLASS Receiver
EXPORT:
   VAR Field
   METHOD Label
END CLASS
METHOD Label
RETURN "receiver"
