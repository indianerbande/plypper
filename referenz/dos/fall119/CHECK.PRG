#include "CLASS(Y).CH"
PROCEDURE Main
   LOCAL h := FCreate("RESULT.TXT"), o := Both():New(), left, right
   ErrorBlock({|err| Fail(h,err)})
   left := o:LSide
   right := o:RSide
   left:nVal := 11
   right:nVal := 22
   FWrite(h,"winner="+o:Tag()+Chr(13)+Chr(10))
   FWrite(h,"alias="+o:LeftTag()+Chr(13)+Chr(10))
   FClose(h)
   ErrorLevel(7)
RETURN
STATIC PROCEDURE Fail(h,err)
   FWrite(h,err:subsystem+"/"+LTrim(Str(err:subCode))+"/"+err:operation+Chr(13)+Chr(10))
   FClose(h)
   ErrorLevel(7)
   QUIT
RETURN
CREATE CLASS LSide
EXPORT:
   VAR nVal
   MESSAGE Tag METHOD LeftTag
END CLASS
METHOD LeftTag
RETURN "left"
CREATE CLASS RSide
EXPORT:
   VAR nVal
   MESSAGE Tag METHOD RightTag
END CLASS
METHOD RightTag
RETURN "right"
