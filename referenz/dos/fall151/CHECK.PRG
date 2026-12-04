PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), old := ErrorBlock({|e| Break(e)})
LOCAL a := {"one",45,"longer"}, pos := 2, db := DataBase(), rec := Record()
LOCAL tb := TBArray(), res := Resource(), store := ResourceFile(), missing
LOCAL fresh, original, b, j, keys, progress
LOCAL i, n, other := Select(), spec := {{"ITEM","C",8,0},{"QTY","N",3,0}}
FIELD item, qty
Probe(h,"array maximum",{|| AMax(a)})
Probe(h,"nonarray maximum",{|| AMax(7)})
Probe(h,"array trimmed",{|| ATrim(a,4)})
Probe(h,"array aliased",{|| a})
Probe(h,"trim untouched",{|| ATrim(a,"4")})
FOR i := 1 TO 5
   n := {1,8,0,-1,-10}[i]
   Probe(h,"skip",{|| SkipFunction(n,@pos,a)})
   Probe(h,"position",{|| pos})
NEXT
FOR i := 1 TO 3
   Probe(h,"marked color",{|| ColorType(.T.,{"DL","D","x"}[i])})
NEXT
Probe(h,"missing color",{|| ColorType()})
Probe(h,"missing color tag",{|| ColorType(.T.)})
Probe(h,"unmarked",{|| ColorType(.F.,NIL)})
Probe(h,"control without arguments",{|| TBControl()})
Probe(h,"control unused key",{|| TBControl(NIL,27)})
Probe(h,"control down on nil",{|| TBControl(NIL,24)})
Probe(h,"add without area",{|| AddFields({})})
Probe(h,"missing fields without area",{|| CompStruct(spec)})
Probe(h,"has without area",{|| HasField("QTY")})
Probe(h,"change fields",{|| ChangeFields({}, {})})
Probe(h,"rec class",{|| rec:ClassName()})
Probe(h,"rec fresh",{|| rec:Content})
Probe(h,"rec init",{|| rec:NewRecord()})
Probe(h,"rec empty",{|| rec:GetRecord():Origin})
Probe(h,"database class",{|| db:ClassName()})
Probe(h,"database fresh",{|| db:Status})
Probe(h,"database defaults",{|| db:NewDataBase(@missing):Status})
Probe(h,"database missing",{|| missing})
DBCreate("STOCK",spec)
USE STOCK NEW
APPEND BLANK
REPLACE item WITH "ink", qty WITH 3
fresh := Record()
Probe(h,"fresh load",{|| fresh:GetRecord(1):Content})
Probe(h,"implicit fields",{|| fresh:Fieldname})
Probe(h,"implicit length",{|| Len(fresh:Content)})
Probe(h,"implicit snapshot",{|| fresh:Origin})
Probe(h,"implicit value 1",{|| fresh:Content[4]})
Probe(h,"implicit value 2",{|| fresh:Content[5]})
Probe(h,"has exact",{|| HasField("QTY")})
Probe(h,"has lowercase",{|| HasField("qty")})
Probe(h,"compare structure",{|| CompStruct({{"MISSING","L",1,0}})})
Probe(h,"load record",{|| rec:GetRecord(1):Fieldname})
Probe(h,"record copy",{|| rec:Content})
rec:Content[2] := 7
Probe(h,"snapshot",{|| rec:Origin})
Probe(h,"save original",{|| rec:SaveRecord(1)})
Probe(h,"stored quantity",{|| qty})
Probe(h,"append record",{|| rec:SaveRecord()})
Probe(h,"appended quantity",{|| qty})
Probe(h,"records",{|| LastRec()})
Probe(h,"repeated load",{|| rec:GetRecord(1):Content})
USE
SELECT (other)
Probe(h,"database existing",{|| db:NewDataBase("STOCK.DBF",.T.,.F.,"INVT"):Status})
Probe(h,"db flags",{|| {db:Exlusive,db:ReadOnly,db:FileIsLocked,db:RecordIsLocked}})
Probe(h,"index bad",{|| db:IndexKey})
Probe(h,"missing file argument",{|| db:NewDataBase("ABSENT.DBF"):DBFile})
Probe(h,"absent open",{|| db:Open()})
db:NewDataBase("STOCK.DBF",.T.,.F.,"INVT")
SELECT (other)
Probe(h,"db timeout",{|| db:OpenTimeOut})
Probe(h,"open",{|| db:Open():IsOpen})
Probe(h,"open restored area",{|| Select()==other})
Probe(h,"activate",{|| db:Activate():AreaBefore})
Probe(h,"active alias",{|| Alias()})
Probe(h,"open index",{|| db:OpenIndex("unused","QTY"):IndexFile})
Probe(h,"order",{|| db:SetOrder(2):IndexOrder})
Probe(h,"reindex",{|| db:ReIndex():IndexOrder})
Probe(h,"index mismatch",{|| db:OpenIndex("unused",{})})
Probe(h,"index empty",{|| db:OpenIndex({},{}):IndexFile})
Probe(h,"close",{|| db:Close()})
Probe(h,"area closed",{|| Used()})
db:OpenTimeOut := 0
Probe(h,"zero timeout",{|| db:Open():Status})
Probe(h,"still flagged",{|| db:IsOpen})
Probe(h,"tb class",{|| tb:ClassName()})
Probe(h,"unconfigured display",{|| tb:Show(,.T.)})
Probe(h,"tb missing array",{|| tb:TBArrayNew(NIL):Array})
Probe(h,"tb defaults",{|| tb:TBArrayNew(a):Array})
Probe(h,"tb marks",{|| tb:Marked})
Probe(h,"tb bounds",{|| {tb:Top,tb:Left,tb:Bottom,tb:Right,tb:Width}})
Probe(h,"tb state",{|| {tb:Active,tb:LastKeyPressed,tb:ColorSpec}})
tb:TBArrayNew({"a","b","third"},3,5,4,12)
Probe(h,"tb display",{|| tb:Show(2,.T.)})
Probe(h,"tb display text",{|| CharOdd(ScreenStr(2,4,8))})
KEYBOARD Chr(24)+Chr(13)
tb:Marked[2] := .T.
Probe(h,"tb key",{|| tb:Show()})
Probe(h,"tb active",{|| {tb:Active,tb:LastKeyPressed}})
tb:Active := 3
Probe(h,"tb scrolled",{|| tb:Show(1,.T.)})
Probe(h,"scrolled text",{|| CharOdd(ScreenStr(2,4,8))+CharOdd(ScreenStr(3,4,8))})
Probe(h,"tb selected text",{|| CharOdd(ScreenStr(3,4,8))})
Probe(h,"tb colors",{|| {Asc(CharEven(ScreenStr(2,4,1))),Asc(CharEven(ScreenStr(3,4,1)))}})
tb:Active := 1
tb:Marked[3] := .T.
KEYBOARD Chr(3)+Chr(27)
Probe(h,"page down",{|| tb:Show():Active})
KEYBOARD Chr(18)+Chr(27)
Probe(h,"page up",{|| tb:Show():Active})
KEYBOARD Chr(6)+Chr(27)
Probe(h,"end",{|| tb:Show():Active})
KEYBOARD Chr(1)+Chr(27)
Probe(h,"home",{|| tb:Show():Active})
b := TBrowseNew(3,3,6,9)
keys := {24,5,4,19,9,271,1,6,3,18,31,30,26,2,29,23}
FOR j := 1 TO Len(keys)
   Probe(h,"control "+LTrim(Str(keys[j])),{|| TBControl(b,keys[j])})
NEXT
Probe(h,"numeric display",{|| TBArray():TBArrayNew({7},3,5,4,12):Show(,.T.)})
Probe(h,"numeric text",{|| CharOdd(ScreenStr(2,4,8))})
Probe(h,"empty numeric row",{|| CharOdd(ScreenStr(3,4,8))})
Probe(h,"wide numeric",{|| TBArray():TBArrayNew({27},3,5,4,18):Show(,.T.)})
Probe(h,"wide numeric text",{|| CharOdd(ScreenStr(2,4,14))})
Probe(h,"logical display",{|| TBArray():TBArrayNew({.T.},3,5,4,12):Show(,.T.)})
Probe(h,"logical text",{|| CharOdd(ScreenStr(2,4,8))})
SET DATE GERMAN
Probe(h,"date display",{|| TBArray():TBArrayNew({CToD("01.02.95")},3,5,4,12):Show(,.T.)})
Probe(h,"date text",{|| CharOdd(ScreenStr(2,4,8))})
tb:TBArrayNew({"a","b","c","d","e","f","g"},4,4,7,9)
KEYBOARD Chr(3)+Chr(27)
Probe(h,"four-row page",{|| tb:Show():Active})
Probe(h,"four-row text",{|| CharOdd(ScreenStr(3,3,6))+CharOdd(ScreenStr(6,3,6))})
Probe(h,"resource class",{|| res:ClassName()})
Probe(h,"resource new",{|| res:New("sample","000001","TEXT","body")})
Probe(h,"resource fields",{|| {res:Name,res:ID,res:Type,res:Data}})
Probe(h,"resource file class",{|| store:ClassName()})
missing := NIL
Probe(h,"default filename",{|| store:Init(@missing):FileName})
Probe(h,"filename reference",{|| missing})
Probe(h,"init",{|| store:Init("folder.dat"):FileName})
Probe(h,"area",{|| store:Area})
Probe(h,"no file",{|| store:Open(.F.)})
Probe(h,"add",{|| store:Add(res)})
Probe(h,"created",{|| store:Create()})
Probe(h,"exists",{|| File("folder.dbr")})
Probe(h,"open",{|| store:Open()})
Probe(h,"resource schema",{|| DbStruct()})
Probe(h,"resource count",{|| LastRec()})
Probe(h,"close resource",{|| store:Close()})
Probe(h,"area restored",{|| Select()==other})
Probe(h,"store array visibility",{|| store:RSCArray})
Probe(h,"reserve copy",{|| store:Create()})
Probe(h,"backup",{|| File("folder.~br")})
Probe(h,"memo backup",{|| File("folder.~bt")})
Probe(h,"create when missing",{|| ResourceFile():Init("second"):Open(.T.)})
USE
DbCreate("MIGRATE",{spec[1],spec[2],{"NOTE","M",10,0}})
USE MIGRATE NEW
APPEND BLANK
REPLACE item WITH "one", qty WITH 5
FieldPut(3,"remember")
original := Alias()
MakeSystem()
KEYBOARD Chr(13)+Chr(13)
Probe(h,"add field",{|| AddFields({{"FLAG","L",1,0}},@progress)})
Probe(h,"progress default",{|| progress})
Probe(h,"new schema",{|| DbStruct()})
Probe(h,"migrated values",{|| {FieldGet(1),FieldGet(2),FieldGet(3),FieldGet(4)}})
Probe(h,"new area",{|| Alias()==original})
Probe(h,"backup created",{|| File("MIGRATE.~BF")})
Probe(h,"memo saved",{|| File("MIGRATE.~BT")})
Probe(h,"repeat migration",{|| AddFields({{"NEXT","C",4,0}},.F.)})
Probe(h,"repeat schema",{|| DbStruct()})
Probe(h,"repeat memo",{|| FieldGet(3)})
USE
ErrorLevel(7)
Probe(h,"empty display starts",{|| "entered"})
Probe(h,"empty display returns",{|| TBArray():TBArrayNew({},3,5,4,12):Show(,.T.)})
ErrorBlock(old)
FClose(h)
RETURN

STATIC PROCEDURE Probe(h,label,block)
LOCAL v,e
BEGIN SEQUENCE
   v := Eval(block)
   FWrite(h,label+"="+Show(v)+Chr(13)+Chr(10))
RECOVER USING e
   FWrite(h,label+"=!"+e:Subsystem+"/"+LTrim(Str(e:SubCode))+"/"+e:Operation+Chr(13)+Chr(10))
END SEQUENCE
RETURN

STATIC FUNCTION Show(v)
LOCAL t := ValType(v), i, s := "["
DO CASE
CASE t=="C" .OR. t=="M"
   RETURN t+"("+v+")"
CASE t=="L"
   RETURN IIf(v,"T","F")
CASE t=="N"
   RETURN LTrim(Str(v))
CASE t=="A"
   FOR i := 1 TO Len(v)
      s += Show(v[i])+";"
   NEXT
   RETURN s+"]"
CASE t=="O"
   RETURN v:ClassName()
ENDCASE
RETURN t

FUNCTION WaitForKey(text)
RETURN Len(text)
