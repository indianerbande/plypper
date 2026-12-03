#include "CLASS(Y).CH"
PROCEDURE Main()
   LOCAL h := FCreate("RESULT.TXT"), o := Both():New()
   ErrorBlock({|e| Out(h,"error",e:subsystem+"/"+LTrim(Str(e:subCode))+"/"+e:operation)})
   o:LSide:nVal := 11
   o:RSide:nVal := 22
   Out(h,"base-left",o:LSide:nVal)
   Out(h,"base-right",o:RSide:nVal)
   Out(h,"qualified",o:nVal)
   Out(h,"assign",o:nVal := 33)
   Out(h,"qualified-after",o:nVal)
   Out(h,"left-after",o:LSide:nVal)
   Out(h,"right-after",o:RSide:nVal)
   Out(h,"named",o:named)
   Out(h,"named-set",o:named := 44)
   Out(h,"base-right-final",o:RSide:nVal)
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Out(h,tag,value)
   IF ValType(value) == "N"
      value := LTrim(Str(value))
   ELSEIF value == NIL
      value := "NIL"
   ENDIF
   FWrite(h,tag+"="+value+Chr(13)+Chr(10))
RETURN
CREATE CLASS LSide
EXPORT:
   VAR nVal
END CLASS
CREATE CLASS RSide
EXPORT:
   VAR nVal
END CLASS
