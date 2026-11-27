PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), lLive := File("LIVE.TXT"), i
DbCreate("STOCK.DBF", {{"CODE","C",6,0},{"PRICE","N",9,2},{"ACTIVE","L",1,0}})
USE STOCK
FOR i := 1 TO 9
    APPEND BLANK
    FieldPut(1, "ab" + Str(i, 1) + "xyz")
    FieldPut(2, iif(i == 2, -1, 1) * i * 1.25)
    FieldPut(3, i % 2 == 1)
NEXT
Probe(h, "Mixed", lLive, Chr(24) + Chr(4) + Chr(13), ;
    {"@! XX-XX", "@E 9,999.99", "Y"}, {"Item;Code", "Price", "Active;"}, ;
    {"*-", "+=", "!."}, {"ignored", " | ", ":"}, {"x-", "y=", "z."}, {"Total;count", "EUR", "Y/N"})
Probe(h, "Shared", lLive, Chr(3) + Chr(27), "@!", "A;B", "+-", " | ", "+=", "C;D")
IF !lLive
    Probe(h, "Partial", .F., Chr(13), {NIL, "999.99"}, {"", "P"}, ;
        {"", "=="}, {NIL, ""}, {NIL, "."}, {"", "End"})
    Probe(h, "No labels", .F., Chr(13), NIL, "", NIL, NIL, "-", "")
    Probe(h, "Empty separators", .F., Chr(13), NIL, {"One", "Two;Two", "Three"}, "", "", "", {"", "End", ""})
    Probe(h, "Picture flags", .F., Chr(24) + Chr(13), {"@R 99-9999", "@Z 99.99", "L!"}, NIL, NIL, NIL, NIL, NIL)
    Probe(h, "Long separators", .F., Chr(13), NIL, {"One", "Two", "Three"}, ;
        "xyz=", " | ", "abc-", {"A", "B", "C"})
    Probe(h, "No heading only footing", .F., Chr(13), NIL, "", NIL, NIL, "-", "End")
    Probe(h, "Short options", .F., Chr(13), {"!!"}, {"A"}, {"*="}, {"ignored"}, {"!."}, {"Z"})
    Probe(h, "Numeric formats", .F., Chr(13), {"@X 99.99", "@C $$9.99", "@Z 99.99"}, ;
        {"Debit", "Credit", "Zero"}, NIL, NIL, NIL, NIL, ;
        {"PRICE * -1", "PRICE", "PRICE - 1.25"})
    Probe(h, "Date and logical", .F., Chr(13), {"@E", "@D", "@R Confirmed: Y"}, ;
        {"British date", "Text date", "Status"}, NIL, NIL, NIL, NIL, ;
        {"CTOD('11/25/26')", "'112526'", "ACTIVE"})
    Probe(h, "Pan formatted columns", .F., Chr(4) + Chr(4) + Chr(13), ;
        {"@! XX-XX","999.99", "Y"}, {"Code", "Price;EUR", "Active"}, {"+-", "*=", "/."}, ;
        {"", " | ", ":"}, {"x-", "y=", "z."}, {"Code", "Total", "Enabled"}, NIL, 17)
ENDIF
USE
IF !lLive
    DbCreate("NOTES.DBF", {{"TITLE","C",8,0},{"NOTE","M",10,0},{"ADDED","D",8,0}})
    USE NOTES
    APPEND BLANK
    FieldPut(1, "Long")
    FieldPut(2, "A long memo which should not push off the date" + Chr(13) + Chr(10) + "Second line")
    FieldPut(3, CToD("11/25/26"))
    APPEND BLANK
    FieldPut(1, "Empty")
    FieldPut(3, CToD("12/01/26"))
    Probe(h, "Memo fields", .F., Chr(24) + Chr(13), NIL, NIL, NIL, NIL, NIL, NIL, {"TITLE", "NOTE", "ADDED"})
    Probe(h, "Memo picture", .F., Chr(24) + Chr(13), {NIL, "@S8", NIL}, NIL, NIL, NIL, NIL, NIL, ;
        {"TITLE", "NOTE", "ADDED"})
    USE
ENDIF
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Probe(h, cName, lLive, cKeys, aPictures, aHeaders, aHead, aCols, aFoot, aFooters, aFields, nRight)
LOCAL lResult, cScreen
GO TOP
CLS
SET COLOR TO W+/N,GR+/B,,,R/N
@ 0, 0 SAY cName
IF !lLive
    KEYBOARD cKeys
ENDIF
IF nRight == NIL
    nRight := 38
ENDIF
IF aFields == NIL
    aFields := {"CODE", "PRICE", "ACTIVE"}
ENDIF
lResult := DbEdit(3, 3, 11, nRight, aFields, NIL, ;
    aPictures, aHeaders, aHead, aCols, aFoot, aFooters)
cScreen := SaveScreen(3, 3, 11, 38)
FWrite(h, cName + "|" + ValType(lResult) + "|" + Str(RecNo(),2) + "|" + Str(LastKey(),3) + "|" + ;
    Str(Row(),2) + "|" + Str(Col(),2) + "|" + cScreen + Chr(13) + Chr(10))
IF lLive
    @ 13, 3 SAY "Record " + Str(RecNo(),2) + " key " + Str(LastKey(),3)
    Inkey(0)
ENDIF
RETURN
