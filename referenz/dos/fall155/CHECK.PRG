PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), old := ErrorBlock({|e| Break(e)})
LOCAL fi, fv, st, tbl, ix, il, rec, info, tr, a, delay, shared, newarea, ro
LOCAL dbr, dbf, clauses, missing
FIELD cod, qty
MEMVAR _RCS_Language, shown, nTries
PUBLIC _RCS_Language, shown
Probe(h,"factory FieldInfo",{|| FieldInfo()})
Probe(h,"factory FieldValue",{|| FieldValue()})
Probe(h,"factory Structure",{|| Structure()})
Probe(h,"factory Table",{|| Table()})
Probe(h,"factory Index",{|| Index()})
Probe(h,"factory IndexList",{|| IndexList()})
Probe(h,"factory Record",{|| Record()})
Probe(h,"factory DBInfo",{|| DBInfo()})
Probe(h,"extra factories",{|| {OpenClauses(),IndexClauses(),DBTranslation(),Translation(),DBRecord(),DBField()}})
Probe(h,"module entries",{|| {_DBINDEX(),_DBFLD_I(),_DBFLD_V(),_DBSTRUC(),_DBREC(),_DBTABLE(),_DBCLAUS(),_DBVIEW(),_DBIND_L(),_DBINFO(),_DBTRANS(),_DBFLDA(),_DBRECA()}})
Probe(h,"unconfigured open",{|| Table():Open()})
Probe(h,"unconfigured close",{|| Table():Close()})
Probe(h,"unconfigured append",{|| Table():Append()})
Probe(h,"unconfigured lock",{|| Table():Lock()})
Probe(h,"unconfigured check",{|| Table():Check()})
Probe(h,"unconfigured index check",{|| Index():Check()})
Probe(h,"unconfigured index set",{|| Index():Set()})
Probe(h,"unconfigured structure position",{|| Structure():FieldPosition("COD")})
Probe(h,"unconfigured record position",{|| Record():FieldPosition("COD")})
Probe(h,"unconfigured index open",{|| IndexList():Open()})
Probe(h,"unconfigured index close",{|| IndexList():Close()})
Probe(h,"unconfigured index rebuild",{|| IndexList():ReIndex()})
clauses := OpenClauses()
Probe(h,"empty flags",{|| {clauses:Retries,clauses:OpenReadOnly}})
Probe(h,"default clauses",{|| clauses:Set(@a,@delay,@shared,@newarea,@ro)})
Probe(h,"default references",{|| {a,delay,shared,newarea,ro}})
Probe(h,"default values",{|| {clauses:Retries,clauses:RetryDelay,clauses:OpenShared,clauses:OpenNewArea,clauses:OpenReadOnly}})
Probe(h,"custom clauses",{|| clauses:Set(3,0,.F.,.T.,.T.):Retries})
Probe(h,"index clauses",{|| IndexClauses():Set("COD",{|| cod},.T.):IsUnique})
Probe(h,"set fi",{|| FieldInfo():Set("COD","C",4,0)})
Probe(h,"set fv",{|| FieldValue():Set("QTY",2)})
fi := FieldInfo():Set("COD","C",4,0)
fv := FieldValue():Set("QTY",2)
Probe(h,"field definition",{|| {fi:FieldName,fi:FieldType,fi:FieldLength,fi:FieldDecimals}})
Probe(h,"field value",{|| {fv:FieldName,fv:Value,fv:ValueType}})
st := Structure():New()
Probe(h,"empty structure",{|| st:Create("EMPTY")})
st:AddField(fi):AddField(fi):AddField(FieldInfo():Set("QTY","N",4,0)):AddField(NIL)
Probe(h,"defined fields",{|| {Len(st:Fields),st:FieldPosition(" COD "),st:FieldPosition("cod")}})
st:AddField(FieldInfo():Set("DROP","L",1,0)):DeleteField(" DROP ")
Probe(h,"deleted field",{|| {Len(st:Fields),st:FieldPosition("DROP")}})
tbl := Table():New("stock table","STOCK","GOODS")
Probe(h,"initial table",{|| {tbl:TableName,tbl:FileName,tbl:AliasName,tbl:Driver,tbl:Opened,tbl:WorkArea,tbl:Existing,tbl:Locked}})
Probe(h,"missing table",{|| tbl:Check():Existing})
tbl:CreationBlock := {|| st:Create("STOCK")}
Probe(h,"create when missing",{|| tbl:Check(.T.):Existing})
tbl:OpenClauses:OpenShared := .F.
Probe(h,"open",{|| tbl:Open()})
Probe(h,"current area",{|| {tbl:Opened,tbl:AliasName,tbl:WorkArea==Select(),Alias()}})
Probe(h,"open again",{|| tbl:Open()})
Probe(h,"current dbf structure",{|| DBStruct()})
Probe(h,"structure read",{|| Structure():New():Read():Fields})
Probe(h,"append with undefined nTries",{|| tbl:Append()})
Probe(h,"lock with undefined nTries",{|| tbl:Lock()})
APPEND BLANK
REPLACE cod WITH "Z", qty WITH 20
APPEND BLANK
REPLACE cod WITH "A", qty WITH 10
rec := Record():Get()
Probe(h,"loaded record",{|| {rec:RecNo,Len(rec:FieldValues),rec:FieldPosition(" COD "),rec:GetField("COD"),rec:GetField("cod")}})
Probe(h,"lock record",{|| rec:Lock()})
Probe(h,"wrong field type",{|| rec:PutField("QTY","12")})
Probe(h,"set quantity",{|| rec:PutField("QTY",12)})
Probe(h,"missing put field",{|| rec:PutField("MISSING",2)})
Probe(h,"write record",{|| rec:Put()})
Probe(h,"changed record",{|| FieldGet(2)})
ix := Index():New("BYCOD.TMP")
Probe(h,"index init",{|| {ix:FileName,ix:Extension,ix:lOpen,ix:lExists}})
Probe(h,"index condition",{|| ix:SetCondition({|| cod},"COD",.F.):ConditionText})
Probe(h,"condition members",{|| {ValType(ix:ConditionBlock),ix:ConditionText,ix[5],ix[6]}})
ix:ConditionBlock := "from block setter"
Probe(h,"external block setter",{|| {ix:ConditionBlock,ix:ConditionText}})
ix:ConditionText := "COD"
Probe(h,"external text setter",{|| {ix:ConditionBlock,ix:ConditionText}})
Probe(h,"create without block",{|| ix:Create()})
ix[5] := {|| cod}
Probe(h,"direct block",{|| {ValType(ix:ConditionBlock),ix:ConditionText}})
Probe(h,"index create",{|| ix:Create()})
Probe(h,"file after create",{|| File("BYCOD.NTX")})
Probe(h,"index check",{|| ix:Check():lExists})
DbClearIndex()
Probe(h,"index attach",{|| ix:Set()})
Probe(h,"see index",{|| {DbSeek("A"),RecNo(),qty,DbSeek("Z"),RecNo(),qty}})
il := IndexList():New()
Probe(h,"empty index list",{|| {il:AllOpen,il:ActiveOrder,il:Indexes}})
Probe(h,"empty list open",{|| il:Open():AllOpen})
Probe(h,"numeric order",{|| il:SetOrder(0):ActiveOrder})
Probe(h,"add ignored value",{|| il:AddIndex("x"):Indexes})
Probe(h,"add index",{|| il:AddIndex(ix):Indexes})
Probe(h,"list open diagnostic",{|| il:Open()})
Probe(h,"list order diagnostic",{|| il:SetOrder("BYCOD")})
Probe(h,"list close",{|| il:Close()})
Probe(h,"list reindex",{|| il:Reindex()})
info := DBInfo():Get()
Probe(h,"table stats",{|| {info:AliasName,info:RecordCount,info:RecordPointer,info:RecordSize,info:HeaderSize,info:FieldCount,info:DBSize,info:HasMemo,ValType(info:LastAccess)}})
tr := DBTranslation():New():Add(Translation():Translate(1,"first")):Add(Translation():Translate(1,"last"))
info:LastAccess := CToD("12/27/96")
_RCS_Language := "GER"
Probe(h,"German DBInfo dialog",{|| info:Show()})
Probe(h,"German DBInfo text",{|| shown})
_RCS_Language := "ENG"
Probe(h,"English DBInfo dialog",{|| info:Show()})
Probe(h,"English DBInfo text",{|| shown})
Probe(h,"translation",{|| {tr:Translate(1),tr:Translate(2),Len(tr:List)}})
dbf := DBField()
Probe(h,"empty dbfield",{|| {dbf:Name,dbf:Value}})
dbr := DBRecord():Read("GOODS")
Probe(h,"ALT record",{|| {dbr:Area,Len(dbr:Record),dbr:Get("COD"),dbr:Index("qty")}})
dbr:Record[2]:Value := 21
Probe(h,"ALT write",{|| dbr:Write()})
Probe(h,"ALT stored",{|| FieldGet(2)})
Probe(h,"ALT put",{|| dbr:Put("QTY",11):Record[2]})
Probe(h,"ALT write invalid entry",{|| dbr:Write()})
PRIVATE nTries := -1
Probe(h,"negative lock counter",{|| tbl:Lock()})
Probe(h,"negative append counter",{|| tbl:Append()})
nTries := 0
ix:Set()
Probe(h,"provided append counter",{|| tbl:Append()})
Probe(h,"new record count",{|| RecCount()})
Probe(h,"table close",{|| tbl:Close()})
Probe(h,"closed state",{|| {tbl:Opened,tbl:WorkArea,Used()}})
Probe(h,"close again",{|| tbl:Close()})
Probe(h,"no-area record",{|| Record():Get():FieldValues})
Probe(h,"no-area save",{|| Record():Put()})
Probe(h,"closed append",{|| tbl:Append()})
Probe(h,"closed lock",{|| tbl:Lock()})
Probe(h,"stats without table",{|| DBInfo():Get():RecordCount})
tbl := Table():New("shared stock","STOCK","SHAREDST")
tbl:Check():Open()
dbr := DBRecord():Read("SHAREDST")
Probe(h,"write without shared lock",{|| dbr:Write()})
Probe(h,"shared record lock",{|| Record():Get():Lock()})
Probe(h,"write after lock",{|| dbr:Write()})
Probe(h,"close shared",{|| tbl:Close()})
tbl := Table():New("readonly stock","STOCK","READST")
tbl:OpenClauses:OpenReadOnly := .T.
tbl:Check():Open()
Probe(h,"readonly record write",{|| Record():Get():Put()})
Probe(h,"lock readonly record",{|| Record():Get():Lock()})
Probe(h,"write locked readonly record",{|| Record():Get():Put()})
DBCreate("OTHER",{{"LABEL","C",5,0}})
USE OTHER NEW
APPEND BLANK
REPLACE label WITH "other"
dbr := DBRecord():Read("READST")
Probe(h,"ALT reads current work area",{|| {Alias(),dbr:Area,dbr:Record[1]:Name,dbr:Record[1]:Value}})
SELECT OTHER
Probe(h,"close with another area selected",{|| {tbl:Close(),Used(),Select("READST")>0}})
DbCloseAll()
missing := Table():New("missing","UNKNOWN.DBF")
Probe(h,"missing open",{|| {missing:Open(),missing:AliasName,missing:WorkArea}})
Probe(h,"factory View",{|| View()})
ErrorBlock(old)
FClose(h)
ErrorLevel(7)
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


FUNCTION ReitComSysInit()
RETURN NIL

FUNCTION Nachfrage(title, message, choices)
MEMVAR shown
shown := {title,message,choices}
RETURN 1
