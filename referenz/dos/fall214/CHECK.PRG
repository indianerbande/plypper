REQUEST DBFMEMO
REQUEST DBFNTX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), bytes := FCreate("MEMOS.BIN")
LOCAL text := "Head"+Chr(0)+Chr(26)+Chr(132)+Replicate("012345",185)+"Tail"
FIELD CODE, NOTE
ErrorBlock({|err| Fail(out,err)})
MemoSetSuper("DBFNTX")
SET MFILEEXT TO ".FPT"
USE ITEMS SHARED VIA "DBFMEMO" INDEX BYCODE
IF ! DbSeek("LONG") .OR. ! RLock()
   Report(out,"could not lock LONG","")
   ErrorLevel(1)
   QUIT
ENDIF
REPLACE CODE WITH "LATER", NOTE WITH text
DbUnlock()
IF ! DbSeek("SHORT") .OR. ! RLock()
   Report(out,"could not lock SHORT","")
   ErrorLevel(1)
   QUIT
ENDIF
REPLACE NOTE WITH ""
DbUnlock()
IF ! DbSeek("EMPTY") .OR. ! RLock()
   Report(out,"could not lock EMPTY","")
   ErrorLevel(1)
   QUIT
ENDIF
REPLACE NOTE WITH "Filled after creation"
DbUnlock()
Probe(out,"LONG",.F.)
Probe(out,"LATER",.F.)
CLOSE DATABASES

USE ITEMS SHARED VIA "DBFMEMO" INDEX BYCODE
Probe(out,"LATER",.F.)
Probe(out,"LA",.F.)
Probe(out,"MISSING",.T.)
GO TOP
DO WHILE ! Eof()
   text := NOTE
   Report(out,RTrim(CODE),LTrim(Str(Len(text))))
   FWrite(bytes,text)
   SKIP
ENDDO
CLOSE DATABASES
FClose(bytes)
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(out,key,soft)
FIELD CODE, NOTE
LOCAL hit := DbSeek(key,soft), text := NOTE
Report(out,key,IIf(hit,"T","F")+"|"+IIf(Found(),"T","F")+"|"+IIf(Eof(),"T","F")+;
   "|"+LTrim(Str(RecNo()))+"|"+RTrim(CODE)+"|"+LTrim(Str(Len(text))))
RETURN

STATIC PROCEDURE Report(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE Fail(out,err)
Report(out,"ERROR",err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+err:Description)
FClose(out)
ErrorLevel(1)
QUIT
RETURN
