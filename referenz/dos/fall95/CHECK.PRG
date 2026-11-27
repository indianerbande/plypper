PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), cSubset := "CHOSEN.DBF"
LOCAL aFields := {{"CODE", "C", 6, 0}, {"PRICE", "N", 8, 2}, {"VALID", "L", 1, 0}, ;
                  {"NOTE", "M", 10, 0}}
DbCreate("SOURCE", aFields)
USE SOURCE NEW
APPEND BLANK
REPLACE CODE WITH "ABC", PRICE WITH 1.25, VALID WITH .T., NOTE WITH "original memo"
COPY STRUCTURE TO CLONE
COPY STRU FIELDS NOTE, PRICE TO (cSubset)
COPY STRUCTURE TO BASIC FIELDS VALID, CODE
COPY STRUCTURE TO EXTRA FIELDS MISSING, PRICE
Emit(h, "source open", Alias())
Emit(h, "source recno", LTrim(Str(RecNo())))
Emit(h, "source code", RTrim(FieldGet(1)))

USE CLONE NEW
EmitTable(h, "full")
APPEND BLANK
REPLACE NOTE WITH "cloned memo"
Emit(h, "clone memo", FieldGet(4))
USE
SELECT SOURCE
COPY STRUCTURE TO CLONE
USE CLONE NEW
EmitTable(h, "replacement")
USE CHOSEN NEW
EmitTable(h, "chosen")
USE BASIC NEW
EmitTable(h, "basic")
USE EXTRA NEW
EmitTable(h, "extra")

CLOSE DATABASES
Emit(h, "empty work area", LTrim(Str(Len(DbStruct()))))
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE EmitTable(h, cLabel)
LOCAL aStruct := DbStruct(), i
Emit(h, cLabel + " rows", LTrim(Str(LastRec())))
FOR i := 1 TO Len(aStruct)
    Emit(h, cLabel, aStruct[i, 1] + "/" + aStruct[i, 2] + "/" + ;
        LTrim(Str(aStruct[i, 3])) + "/" + LTrim(Str(aStruct[i, 4])))
NEXT
RETURN

STATIC PROCEDURE Emit(h, cLabel, cValue)
FWrite(h, cLabel + "=" + cValue + Chr(13) + Chr(10))
RETURN
