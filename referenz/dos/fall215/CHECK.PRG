#include "BLOB.CH"
REQUEST DBFMEMO
REQUEST DBFNTX

PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), fieldNo, previous
FIELD CODE
ErrorBlock({|err| Fail(out,err)})
RddSetDefault("DBFMEMO")
MemoSetSuper("DBFNTX")
SET MFILEEXT TO ".FPT"

IF ! File("ITEMS.DBF")
   DbCreate("ITEMS",{{"CODE","C",8,0},{"PAYLOAD","M",10,0}})
   USE ITEMS EXCLUSIVE
   APPEND BLANK
   REPLACE CODE WITH "LARGE"
   IF ! BLOBImport(FieldPos("PAYLOAD"),"INPUT.BIN")
      FailImport(out)
   ENDIF
   APPEND BLANK
   REPLACE CODE WITH "SHORT"
   APPEND BLANK
   REPLACE CODE WITH "EMPTY"
   IF ! BLOBImport(FieldPos("PAYLOAD"),"ZERO.BIN")
      FailImport(out)
   ENDIF
   INDEX ON CODE TO BYCODE
   CLOSE DATABASES
   USE ITEMS SHARED INDEX BYCODE
   IF ! DbSeek("SHORT") .OR. ! RLock()
      FailImport(out)
   ENDIF
   IF ! DbFilePut(FieldPos("PAYLOAD"),"SHORT.BIN")
      FailImport(out)
   ENDIF
   DbUnlock()
   CLOSE DATABASES
ENDIF

USE ITEMS SHARED READONLY INDEX BYCODE
fieldNo := FieldPos("PAYLOAD")
Report(out,"driver",RddName())
Report(out,"large seek",Flag(DbSeek("LARGE")))
Report(out,"large export",Flag(BLOBExport(fieldNo,"OUTPUT.BIN",BLOB_EXPORT_OVERWRITE)))
Report(out,"append new",Flag(BLOBExport(fieldNo,"APPEND.BIN",BLOB_EXPORT_APPEND)))
Report(out,"short seek",Flag(DbSeek("SHORT")))
Report(out,"short export",Flag(DbFileGet(fieldNo,"COPY.BIN",FILEGET_OVERWRITE)))
previous := ErrorBlock({|err| AppendError(out,err)})
Report(out,"append existing",Flag(BLOBExport(fieldNo,"APPEND.BIN",BLOB_EXPORT_APPEND)))
ErrorBlock(previous)
Report(out,"empty seek",Flag(DbSeek("EMPTY")))
Report(out,"empty export",Flag(BLOBExport(fieldNo,"EMPTY.BIN",BLOB_EXPORT_OVERWRITE)))
CLOSE DATABASES
FClose(out)
ErrorLevel(7)
RETURN

STATIC FUNCTION Flag(value)
RETURN IIf(value,"T","F")

STATIC FUNCTION AppendError(out,err)
IF err:GenCode == 0 .AND. err:CanDefault
   RETURN .F.
ENDIF
Fail(out,err)
RETURN .F.

STATIC PROCEDURE Report(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN

STATIC PROCEDURE FailImport(out)
Report(out,"ERROR","creation or import failed")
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
