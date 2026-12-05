PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), nKey
nKey := WaitForKey()
Emit(h,"first peek",nKey,NextKey(),LastKey())
Emit(h,"first read",Inkey(0),LastKey())
nKey := WaitForKey()
Emit(h,"second peek",nKey,NextKey(),LastKey())
Emit(h,"second read",Inkey(0),LastKey())
Emit(h,"empty",NextKey(),LastKey())
FClose(h)
ErrorLevel(7)
RETURN

STATIC FUNCTION WaitForKey()
LOCAL nKey
DO WHILE (nKey := NextKey()) == 0
ENDDO
RETURN nKey

STATIC PROCEDURE Emit(out,label,nFirst,nSecond,nThird)
LOCAL result := label+"|"+LTrim(Str(nFirst))+"|"+LTrim(Str(nSecond))
IF nThird != NIL
   result += "|"+LTrim(Str(nThird))
ENDIF
FWrite(out,result+Chr(13)+Chr(10))
RETURN
