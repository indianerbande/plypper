PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), store, entry, raw
LOCAL values := {"depot",-456,12.25,CToD("01/01/1997"),.T.,NIL,{"nested",23,.F.}}
SET DATE AMERICAN
SET CENTURY ON
ErrorBlock({|err| Fail(out,err)})
IF ! File("VALUES.DBX")
   store := DBXCreate("VALUES.DBX",2)
   IF store < 0
      StopTest(out)
   ENDIF
   IF DBXAdd(store,values) != KeyAt(1)
      StopTest(out)
   ENDIF
   IF DBXRawAdd(store,ReadFile("INPUT.BIN")) != KeyAt(2)
      StopTest(out)
   ENDIF
   IF DBXRawAdd(store,ReadFile("RLE.BIN")) != KeyAt(3)
      StopTest(out)
   ENDIF
   DBXClose(store)
ENDIF

store := DBXOpen("VALUES.DBX",0)
Report(out,"open",LTrim(Str(store)))
Report(out,"version",LTrim(Str(DBXVersion())))
Report(out,"records",LTrim(Str(DBXMaxNumb(store))))
Report(out,"top",Flag(DBXCurrent(store) == KeyAt(1)))
entry := DBXGet(store,KeyAt(1))
Report(out,"typed",entry[1]+"/"+LTrim(Str(entry[2]))+"/"+LTrim(Str(entry[3],8,2))+"/"+DToS(entry[4]))
Report(out,"nested",Flag(entry[5])+"/"+ValType(entry[6])+"/"+entry[7,1]+"/"+LTrim(Str(entry[7,2]))+"/"+Flag(entry[7,3]))
raw := DBXRawGet(store,KeyAt(1))
SaveFile("ARR.BIN",raw[1])
raw := DBXRawGet(store,KeyAt(2))
Report(out,"raw bytes",LTrim(Str(Len(raw))))
SaveFile("OUTPUT.BIN",raw)
raw := DBXRawGet(store,KeyAt(3))
Report(out,"compressed bytes",LTrim(Str(Len(raw))))
SaveFile("RLEOUT.BIN",raw)
Report(out,"close",LTrim(Str(DBXClose(store))))
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION KeyAt(n)
RETURN I2Bin(n)+I2Bin(0)

STATIC FUNCTION Flag(value)
RETURN IIf(value,"T","F")

STATIC FUNCTION ReadFile(name)
LOCAL h := FOpen(name), buffer, n
buffer := Space(12000)
n := FRead(h,@buffer,12000)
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
