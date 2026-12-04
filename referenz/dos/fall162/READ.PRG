PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), i
USE CHECK.DBX INDEX CHECK.IDX NEW ALIAS CONFIG READONLY
FWrite(h,"key="+IndexKey(1)+Chr(13)+Chr(10))
FWrite(h,"records="+LTrim(Str(LastRec()))+Chr(13)+Chr(10))
GO TOP
DO WHILE !Eof()
    FWrite(h,AllTrim(FIELD->VARSECTION)+":"+AllTrim(FIELD->VARNAME)+":"+IIf(FIELD->HIDDEN,"H","P"))
    FOR i := 4 TO Len(DbStruct())
        FWrite(h,"|"+AllTrim(FieldGet(i)))
    NEXT
    FWrite(h,"|value-length="+LTrim(Str(Len(FIELD->VALUE)))+Chr(13)+Chr(10))
    SKIP
ENDDO
SEEK IndexExpression("OTHER","Label")
FWrite(h,"seek="+IIf(Found(),"T","F")+":"+AllTrim(FIELD->VALUE)+Chr(13)+Chr(10))
SEEK IndexExpression("APP","Gone")
FWrite(h,"missing="+IIf(Found(),"T","F")+Chr(13)+Chr(10))
USE DEST NEW READONLY
FWrite(h,"extended fields="+LTrim(Str(Len(DbStruct())))+Chr(13)+Chr(10))
GO TOP
DO WHILE !Eof()
    FWrite(h,"copied="+AllTrim(FieldGet(1))+"|"+LTrim(Str(FieldGet(2)))+"|"+IIf(FieldGet(3),"T","F")+Chr(13)+Chr(10))
    SKIP
ENDDO
DBCloseAll()
FClose(h)
ErrorLevel(7)
RETURN
