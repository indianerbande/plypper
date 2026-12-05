PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), store, extra, i, raw, entry
ErrorBlock({|err| Fail(out,err)})
IF ! File("PAGES.DBX")
   store := DBXOpen("VALUES.DBX",2)
   IF store < 0 .OR. DBX_Lock(store) != 0
      StopTest(out)
   ENDIF
   IF DBXReplace(store,KeyAt(1),{"changed",{55,.F.}}) != 0
      StopTest(out)
   ENDIF
   IF DBXDelete(store,KeyAt(2)) != 0 .OR. DBXGet(store,KeyAt(2)) != -122
      StopTest(out)
   ENDIF
   IF DBXRawAdd(store,ReadFile("CHANGE.BIN")) != KeyAt(2)
      StopTest(out)
   ENDIF
   raw := DBXRawGet(store,KeyAt(1))
   IF DBXRawAdd(store,raw) != KeyAt(4)
      StopTest(out)
   ENDIF
   DBX_Unlock(store)
   DBXClose(store)
   extra := DBXCreate("PAGES.DBX",2)
   IF extra < 0
      StopTest(out)
   ENDIF
   FOR i:=1 TO 2048
      IF DBXAdd(extra,NIL) != KeyAt(i)
         StopTest(out)
      ENDIF
   NEXT
   IF DBXRawAdd(extra,"second directory") != KeyAt(2049)
      StopTest(out)
   ENDIF
   DBXClose(extra)
ENDIF

store := DBXOpen("VALUES.DBX",0)
DBXGoTop(store)
entry := DBXGet(store)
Report(out,"top",entry[1]+"/"+LTrim(Str(entry[2,1]))+"/"+Flag(entry[2,2]))
DBXSkip(store,1)
SaveFile("NEW.BIN",DBXRawGet(store))
Report(out,"reused slot",Flag(DBXCurrent(store)==KeyAt(2)))
DBXGoBottom(store)
entry := DBXGet(store)
Report(out,"raw array copy",entry[1]+"/"+LTrim(Str(entry[2,1]))+"/"+Flag(entry[2,2]))
DBXSkip(store,1)
Report(out,"eof",Flag(DBXEOF(store)))
DBXGoTop(store)
DBXSkip(store,-1)
Report(out,"bof",Flag(DBXBOF(store)))
Report(out,"read-only write",LTrim(Str(DBXAdd(store,"blocked"))))
DBXClose(store)

extra := DBXOpen("PAGES.DBX",0)
Report(out,"pages maximum",LTrim(Str(DBXMaxNumb(extra))))
Report(out,"last in first directory",ValType(DBXGet(extra,KeyAt(2047))))
Report(out,"first in second directory",ValType(DBXGet(extra,KeyAt(2048))))
Report(out,"second directory data",DBXRawGet(extra,KeyAt(2049)))
DBXClose(extra)
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION KeyAt(n)
RETURN I2Bin(n)+I2Bin(0)

STATIC FUNCTION Flag(value)
RETURN IIf(value,"T","F")

STATIC FUNCTION ReadFile(name)
LOCAL h := FOpen(name), buffer, n
buffer := Space(10000)
n := FRead(h,@buffer,10000)
FClose(h)
RETURN Left(buffer,n)

STATIC PROCEDURE SaveFile(name,bytes)
LOCAL h := FCreate(name)
FWrite(h,bytes)
FClose(h)
RETURN

STATIC PROCEDURE Report(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE StopTest(out)
Report(out,"ERROR",LTrim(Str(DBXError())))
FClose(out)
ErrorLevel(1)
QUIT
RETURN

STATIC PROCEDURE Fail(out,err)
Report(out,"ERROR",err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+err:Description)
FClose(out)
ErrorLevel(1)
QUIT
RETURN
