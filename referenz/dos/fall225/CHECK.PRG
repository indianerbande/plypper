#include "DBINFO.CH"
#include "DBSTRUCT.CH"
REQUEST DBFNTX
PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n, rec, v, old := ErrorBlock({|err| Break(err)})
LOCAL defs := {{"KEY","C",4,0},{"AMOUNT","N",8,2},{"ACTIVE","L",1,0},{"STAMP","D",8,0},{"NOTE","M",10,0}}
Probe(h,"DbInfo no work area",{||DbInfo(DBI_ISDBF)})
Probe(h,"DbFieldInfo no work area",{||DbFieldInfo(DBS_NAME,1)})
Probe(h,"DbRecordInfo no work area",{||DbRecordInfo(DBRI_DELETED)})
DbCreate("CATALOG",defs,"DBFNTX")
USE CATALOG ALIAS CAT SHARED
Probe(h,"empty area state",{||{DbInfo(DBI_BOF),DbInfo(DBI_EOF),DbInfo(DBI_VALIDBUFFER),DbRecordInfo(DBRI_RECNO)}})
APPEND BLANK
REPLACE KEY WITH "M", AMOUNT WITH 32.5, ACTIVE WITH .T., NOTE WITH "memo"
Probe(h,"updated after replace",{||{DbRecordInfo(DBRI_UPDATED),DbRecordInfo(DBRI_UPDATED,2),DbInfo(DBI_VALIDBUFFER)}})
DbCommit()
Probe(h,"updated after explicit commit",{||{DbRecordInfo(DBRI_UPDATED),DbInfo(DBI_VALIDBUFFER)}})
GO TOP
Probe(h,"buffer after goto",{||{DbInfo(DBI_VALIDBUFFER),DbRecordInfo(DBRI_DELETED),DbInfo(DBI_VALIDBUFFER)}})
v := FIELD->KEY
Probe(h,"buffer after reading field",{||{v,DbInfo(DBI_VALIDBUFFER)}})
APPEND BLANK
REPLACE KEY WITH "A", AMOUNT WITH -9, ACTIVE WITH .F.
DELETE
Probe(h,"updated after delete",{||DbRecordInfo(DBRI_UPDATED)})
UNLOCK
Probe(h,"updated after unlock",{||DbRecordInfo(DBRI_UPDATED)})
APPEND BLANK
REPLACE KEY WITH "Z"
UNLOCK
GO TOP
Probe(h,"DBF capabilities",{||{DbInfo(DBI_ISDBF),DbInfo(DBI_CANPUTREC),DbInfo(DBI_TABLEEXT)}})
Probe(h,"sizes and date",{||{DbInfo(DBI_GETHEADERSIZE),DbInfo(DBI_GETRECSIZE),DbInfo(DBI_LASTUPDATE)==LUpdate()}})
Probe(h,"file name and memo",{||{DbInfo(DBI_FULLPATH),DbInfo(DBI_MEMOEXT),DbInfo(DBI_MEMOBLOCKSIZE)}})
Probe(h,"alias and field count",{||{DbInfo(DBI_ALIAS),DbInfo(DBI_FCOUNT),DbInfo(DBI_SHARED)}})
Probe(h,"no delimiter for DBF",{||{DbInfo(DBI_GETDELIMITER),DbInfo(DBI_SETDELIMITER,"|")}})
Probe(h,"driver versions",{||{DbInfo(DBI_DB_VERSION),DbInfo(DBI_RDD_VERSION)}})
FOR n:=1 TO FCount()
   Probe(h,"field "+Str(n,1),{||{DbFieldInfo(DBS_NAME,n),DbFieldInfo(DBS_TYPE,n),DbFieldInfo(DBS_LEN,n),DbFieldInfo(DBS_DEC,n)}})
NEXT
Probe(h,"field outside structure",{||{DbFieldInfo(DBS_NAME,0),DbFieldInfo(DBS_TYPE,6)}})
Probe(h,"field invalid argument",{||DbFieldInfo(DBS_NAME,"KEY")})
Probe(h,"field setting ignored",{||DbFieldInfo(DBS_NAME,1,"OTHER")})
Probe(h,"table info invalid argument",{||DbInfo("33")})
Probe(h,"table unsupported code",{||DbInfo(DBI_USER,77)})
FOR rec:=-1 TO 5
   Probe(h,"physical record "+Str(rec,2),{||{DbRecordInfo(DBRI_DELETED,rec),DbRecordInfo(DBRI_LOCKED,rec),DbRecordInfo(DBRI_RECSIZE,rec),DbRecordInfo(DBRI_RECNO,rec),RecNo()}})
NEXT
Probe(h,"record invalid argument",{||DbRecordInfo(DBRI_RECNO,"2")})
Probe(h,"record unsupported code",{||DbRecordInfo(77,1,93)})
DbRLock(2)
Probe(h,"individual lock",{||{DbRecordInfo(DBRI_LOCKED,1),DbRecordInfo(DBRI_LOCKED,2),DbInfo(DBI_GETLOCKARRAY),DbInfo(DBI_ISFLOCK),DbInfo(DBI_LOCKCOUNT)}})
FLock()
Probe(h,"file lock",{||{DbRecordInfo(DBRI_LOCKED,1),DbRecordInfo(DBRI_LOCKED,2),DbInfo(DBI_GETLOCKARRAY),DbInfo(DBI_ISFLOCK),DbInfo(DBI_LOCKCOUNT)}})
UNLOCK
SET FILTER TO FIELD->AMOUNT >= 0
Probe(h,"filter text",{||DbInfo(DBI_DBFILTER)})
SET FILTER TO
USE
USE CATALOG ALIAS CAT EXCLUSIVE
INDEX ON FIELD->KEY TO CATIDX
GO TOP
Probe(h,"indexed ordinal and unchanged physical cursor",{||{RecNo(),DbRecordInfo(DBRI_RECNO,0),DbRecordInfo(DBRI_RECNO,1),DbRecordInfo(DBRI_RECNO,2),DbRecordInfo(DBRI_RECNO,3),RecNo()}})
DbSeek("M")
Probe(h,"found state",{||{DbInfo(DBI_FOUND),DbInfo(DBI_EOF)}})
GO 99
Probe(h,"end state",{||{DbInfo(DBI_BOF),DbInfo(DBI_EOF),DbInfo(DBI_VALIDBUFFER),DbRecordInfo(DBRI_RECNO),DbRecordInfo(DBRI_RECNO,0),DbRecordInfo(DBRI_RECNO,99)}})
USE
USE .\CATALOG ALIAS CAT EXCLUSIVE
Probe(h,"exclusive with explicit path",{||{DbInfo(DBI_SHARED),DbRecordInfo(DBRI_LOCKED,1),DbInfo(DBI_ISFLOCK),DbInfo(DBI_FULLPATH)}})
USE
USE CATALOG ALIAS CAT READONLY
Probe(h,"readonly still reports driver capability",{||{DbInfo(DBI_CANPUTREC),DbInfo(DBI_SHARED)}})
USE
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   Emit(out,label,value)
RECOVER USING err
   Emit(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation+"/"+LTrim(Str(err:GenCode))+"/"+IIf(err:CanDefault,"D","-")+IIf(err:CanRetry,"R","-")+IIf(err:CanSubstitute,"S","-"))
END SEQUENCE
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
