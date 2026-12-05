#include "SET.CH"
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT")
Emit(h,"initial",{NextKey(),LastKey()})
KEYBOARD "X"+Chr(27)+Chr(132)
Emit(h,"peek first",{NextKey(),NextKey(),LastKey()})
Emit(h,"consume first",{Inkey(),LastKey(),NextKey(),LastKey()})
Emit(h,"consume esc",{NextKey(),Inkey(),LastKey(),NextKey()})
Emit(h,"consume cp437",{Inkey(),LastKey(),NextKey(),Inkey(),LastKey()})
KEYBOARD "AB"
CLEAR TYPEAHEAD
Emit(h,"clear",{NextKey(),Inkey(),LastKey()})
SET TYPEAHEAD TO 0
KEYBOARD "CD"
Emit(h,"zero capacity",{Set(_SET_TYPEAHEAD),NextKey(),LastKey(),Inkey(),NextKey(),LastKey(),Inkey(),LastKey()})
SET TYPEAHEAD TO 2
Emit(h,"small buffer",{Set(_SET_TYPEAHEAD),NextKey(),LastKey()})
SET EVENTMASK TO 0
KEYBOARD "K"
Emit(h,"zero mask",{Set(_SET_EVENTMASK),NextKey(),LastKey()})
SET EVENTMASK TO 128
Emit(h,"mask restored",{Set(_SET_EVENTMASK),NextKey(),Inkey(),LastKey()})
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(out,label,value)
FWrite(out,label+"|"+Describe(value)+Chr(13)+Chr(10))
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind := ValType(value), result := "", n
DO CASE
CASE kind == "C"
   result := value
CASE kind == "N"
   result := LTrim(Str(value,20,2))
CASE kind == "A"
   FOR n := 1 TO Len(value)
      result += "{"+Describe(value[n])+"}"
   NEXT
CASE kind == "D"
   result := DToS(value)
CASE kind == "L"
   result := IIf(value,"T","F")
ENDCASE
RETURN kind+"/"+result
