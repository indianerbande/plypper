#include "CLASS(Y).CH"
PROCEDURE Main()
   LOCAL h := FCreate("RESULT.TXT"), o := InspectMe():New()
   ErrorBlock({|err| Fail(h,err)})
   o:Name := "test object"
   Out(h,"default",o:Super:AsString())
   Out(h,"named",o:AsString())
   Out(h,"expression",o:AsExpStr())
   Out(h,"type",o:ClassName)
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Out(h,tag,value)
   FWrite(h,tag+"="+value+Chr(13)+Chr(10))
RETURN
STATIC PROCEDURE Fail(h,e)
   Out(h,"error",e:subsystem+"/"+LTrim(Str(e:subCode))+"/"+e:operation+"/"+e:description)
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN
CREATE CLASS InspectMe
   VAR secret INTERNAL
EXPORT:
   VAR name
   MESSAGE asString METHOD CsyNameStr
   METHOD title ACCESS
END CLASS
METHOD title
RETURN ::name
