REQUEST DBFMEMO
REQUEST DBFNTX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), bytes := FCreate("MEMOS.BIN"), text
FIELD CODE, NOTE
ErrorBlock({|err| Fail(out,err)})
Report(out,"startup super",MemoSetSuper())
Report(out,"default before",RddSetDefault("DBFMEMO"))
Report(out,"super result",MemoSetSuper("DBFNTX"))
Report(out,"super query",MemoSetSuper())
Report(out,"default after",RddSetDefault())
Report(out,"extension",IndexExt())
SET MFILEEXT TO ".FPT"
IF ! File("ITEMS.DBF")
   DbCreate("ITEMS",{{"CODE","C",8,0},{"NOTE","M",10,0}})
   USE ITEMS EXCLUSIVE
   APPEND BLANK
   REPLACE CODE WITH "LONG", NOTE WITH Replicate("AB",350)+"END"
   APPEND BLANK
   REPLACE CODE WITH "EMPTY"
   APPEND BLANK
   REPLACE CODE WITH "SHORT", NOTE WITH "Tiny"
   INDEX ON CODE TO BYCODE
   CLOSE DATABASES
ENDIF
USE ITEMS SHARED VIA "DBFMEMO" INDEX BYCODE
Report(out,"driver",RddName())
Report(out,"expression",IndexKey(1))
Report(out,"fpt/dbv",IIf(File("ITEMS.FPT"),"T","F")+IIf(File("ITEMS.DBV"),"T","F"))
GO TOP
DO WHILE ! Eof()
   text := NOTE
   Report(out,RTrim(CODE),LTrim(Str(Len(text)))+"|"+Left(text,4)+"|"+Right(text,3))
   FWrite(bytes,text)
   SKIP
ENDDO
Probe(out,"LONG",.F.)
Probe(out,"LO",.F.)
Probe(out,"MISSING",.T.)
Probe(out,"TOOLONG",.T.)
CLOSE DATABASES
SET MFILEEXT TO ""
IF ! File("NOTES.DBF")
   DbCreate("NOTES",{{"NOTE","M",10,0}},"DBFMEMO")
   USE NOTES EXCLUSIVE VIA "DBFMEMO"
   APPEND BLANK
   REPLACE NOTE WITH "Default extension"
   CLOSE DATABASES
ENDIF
USE NOTES SHARED VIA "DBFMEMO"
Report(out,"dbv",IIf(File("NOTES.DBV"),"T","F")+"|"+NOTE)
SET ALTERNATE TO DISPLAY.TXT
SET ALTERNATE ON
? NOTE
SET ALTERNATE OFF
SET ALTERNATE TO
COPY TO TRANSFER
COPY STRUCTURE TO COPIED
CLOSE DATABASES
USE COPIED EXCLUSIVE VIA "DBFMEMO"
APPEND FROM TRANSFER
GO TOP
Report(out,"copy",NOTE)
RddSetDefault("DBFNTX")
COPY TO LEGACY
Report(out,"legacy dbt",IIf(File("LEGACY.DBT"),"T","F"))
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
