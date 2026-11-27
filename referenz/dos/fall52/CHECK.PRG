PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), old := ErrorBlock()
DbCreate("READY.DBF",{{"VAL","N",4,0}})
ErrorBlock({|e| Break(e)})
Try(h,"missing table", {|| DbUseArea(.F.,"DBFNTX","MISSING")})
Try(h,"invalid directory", {|| DbUseArea(.F.,"DBFNTX","MISSING\X")})
Try(h,"keep invalid driver out", {|| DbUseArea(.F.,"NOTRDD","MISSING")})
Try(h,"select no area alias", {|| DbSelectArea("WRONG")})
Try(h,"dbappend without table", {|| DbAppend()})
Try(h,"dbskip without table", {|| DbSkip()})
Try(h,"dbgotop without table", {|| DbGoTop()})
Try(h,"dbseek without table", {|| DbSeek(1)})
Try(h,"fieldget no area", {|| FieldGet(1)})
Try(h,"fieldpos no area", {|| FieldPos("ID")})
ErrorBlock({|e| IIf(e:CanDefault,.F.,Break(e))})
Try(h,"default missing file", {|| DbUseArea(.F.,"DBFNTX","STILL")})
Try(h,"default empty go top", {|| DbGoTop()})
ErrorBlock({|e| RecoverTable(e)})
Try(h,"retry open", {|| DbUseArea(.F.,"DBFNTX","LATER")})
Emit(h,"alias after retry",Alias())
Try(h,"go top with open table", {|| DbGoTop()})
Try(h,"append with open table", {|| DbAppend()})
Try(h,"fieldpos valid", {|| FieldPos("VAL")})
REPLACE VAL WITH 10
ErrorBlock({|e| Break(e)})
Try(h,"fieldget invalid index", {|| FieldGet(2)})
Try(h,"fieldput wrong type", {|| FieldPut(1,"X")})
Try(h,"fieldput invalid index", {|| FieldPut(2,12)})
Try(h,"missing index file", {|| DbSetIndex("MISSING")})
Emit(h,"record survives failures",LTrim(Str(FIELD->VAL)))
USE
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
RETURN

FUNCTION StrValue(e)
LOCAL cArgs := ValType(e:Args), i, v
IF cArgs=="A"
 cArgs += LTrim(Str(Len(e:Args),5,0))
 FOR i := 1 TO Len(e:Args)
  v := e:Args[i]
  cArgs += ":" + ValType(v)
  IF ValType(v)=="N"
   cArgs += LTrim(Str(v,5,0))
  ENDIF
 NEXT
ENDIF
RETURN e:Operation + "|" + e:Description + "|" + e:Subsystem + "|" + ;
 LTrim(Str(e:GenCode,5,0)) + "|" + LTrim(Str(e:SubCode,5,0)) + "|" + ;
 LTrim(Str(e:Severity,5,0)) + "|" + IIf(e:CanSubstitute,"S","-") + ;
 IIf(e:CanDefault,"D","-") + IIf(e:CanRetry,"R","-") + "|" + cArgs + "|" + e:FileName + "|" + LTrim(Str(e:OsCode))

PROCEDURE Try(h,cLabel,b)
LOCAL v
BEGIN SEQUENCE
 v := Eval(b)
 IF ValType(v)=="N"
    Emit(h,cLabel,LTrim(Str(v,10,0)))
 ELSEIF ValType(v)=="L"
    Emit(h,cLabel,IIf(v,"T","F"))
 ELSE
    Emit(h,cLabel,ValType(v))
 ENDIF
RECOVER USING v
 Emit(h,cLabel,StrValue(v))
END SEQUENCE
RETURN

PROCEDURE Emit(h,cLabel,c)
FWrite(h,cLabel+"="+c+Chr(13)+Chr(10))
RETURN

FUNCTION RecoverTable(e)
IF e:CanRetry .AND. FRename("READY.DBF","LATER.DBF")==0
 RETURN .T.
ENDIF
BREAK e
RETURN .F.
