PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), n, f, a := {"","A","AB","BA","ABC",Chr(0),Chr(255),Chr(0)+Chr(255),Replicate("AB",2000)}
FOR n:=1 TO Len(a)
 Make("HASH.BIN",a[n])
 Emit(h,"file checksum "+LTrim(Str(n)),FileCheck("HASH.BIN"))
 Emit(h,"string checksum "+LTrim(Str(n)),CheckSum(a[n]))
NEXT
f := FCreate("BIG.BIN")
FOR n := 1 TO 140
   FWrite(f, Replicate("XZ", 256))
NEXT
FClose(f)
Emit(h,"checksum over 64 KiB",FileCheck("BIG.BIN"))
f := FCreate("BIG2.BIN")
FOR n := 1 TO 70
   FWrite(f, Replicate("XZ", 256))
NEXT
FClose(f)
Emit(h,"checksum over 32 KiB",FileCheck("BIG2.BIN"))
Emit(h,"missing checksum",FileCheck("NONE.BIN"))
Emit(h,"checksum wildcard",FileCheck("HASH.*"))
Emit(h,"copy open initially",FileCOpen())
Emit(h,"copy close initially",FileCClose())
Emit(h,"copy timestamp initial",FileCDaTi())
SET DATE AMERICAN
SET CENTURY ON
Emit(h,"historical source stamp",SetFDaTi("HASH.BIN",CToD("02/28/2010"),"10:01:02"))
Emit(h,"preserving copy",FileCopy("HASH.BIN","STAMP.BIN"))
Emit(h,"copied historical date",DToS(FileDate("STAMP.BIN")))
Emit(h,"copied historical time",FileTime("STAMP.BIN"))
Emit(h,"copy timestamp off",FileCDaTi(.F.))
Emit(h,"copy timestamp after off",FileCDaTi())
Emit(h,"copy backup mode small",FileCopy("HASH.BIN","COPY.BIN",.T.))
Emit(h,"copy uses current date",FileDate("COPY.BIN")==Date())
Emit(h,"copy contents checksum",FileCheck("COPY.BIN")==FileCheck("HASH.BIN"))
Emit(h,"copy open after complete",FileCOpen())
Emit(h,"copy continue after complete",FileCCont("MORE.BIN"))
Emit(h,"copy close after complete",FileCClose())
FClose(h)
ErrorLevel(7)
RETURN
PROCEDURE Make(cName,cValue)
LOCAL h := FCreate(cName)
FWrite(h,cValue)
FClose(h)
RETURN
PROCEDURE Emit(h,cLabel,x)
LOCAL cType := ValType(x), c
DO CASE
CASE cType=="C"
 c:=x
CASE cType=="L"
 c:=IIf(x,"T","F")
OTHERWISE
 c:=LTrim(Str(x,16,0))
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
