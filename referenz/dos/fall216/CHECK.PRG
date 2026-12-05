#include "BLOB.CH"
REQUEST DBFBLOB
REQUEST DBFMEMO

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), ptr, info, values, h
ErrorBlock({|err| Fail(out,err)})
SET MFILEEXT TO ""
IF ! File("RAW.DBV")
   DbCreate("RAW",{},"DBFBLOB")
   USE RAW EXCLUSIVE VIA "DBFBLOB"
   ptr := BLOBDirectImport(0,"INPUT.BIN")
   info := BLOBDirectPut(0,-123456789)
   IF ptr == 0 .OR. info == 0 .OR. ! BLOBRootLock()
      FailWrite(out)
   ENDIF
   values := {ptr,"bin",.T.,{-.75,12345,NIL},.F.,CToD("01/01/97"),info}
   IF ! BLOBRootPut(values) .OR. ! BLOBRootUnlock()
      FailWrite(out)
   ENDIF
   CLOSE DATABASES
ENDIF

USE RAW SHARED READONLY VIA "DBFBLOB"
Report(out,"driver",RddName())
values := BLOBRootGet()
ptr := values[1]
Report(out,"root",values[2]+"/"+ValType(values[3])+"/"+Flag(values[3])+"/"+Flag(values[5]))
Report(out,"nested",LTrim(Str(values[4,1],8,2))+"/"+LTrim(Str(values[4,2]))+"/"+ValType(values[4,3]))
Report(out,"date",DToS(values[6]))
Report(out,"direct value",LTrim(Str(BLOBDirectGet(values[7]),12)))
Report(out,"direct len",LTrim(Str(DbInfo(DBI_BLOB_DIRECT_LEN,ptr))))
Report(out,"direct type",DbInfo(DBI_BLOB_DIRECT_TYPE,ptr))
Report(out,"export",Flag(BLOBDirectExport(ptr,"OUTPUT.BIN",0)))
h := FCreate("SLICE.BIN")
FWrite(h,BLOBDirectGet(ptr,65000,16))
FClose(h)
CLOSE DATABASES
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION Flag(value)
RETURN IIf(value,"T","F")

STATIC PROCEDURE Report(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE FailWrite(out)
Report(out,"ERROR","standalone import or root write failed")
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
