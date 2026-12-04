PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), p, s, v, a, l, u
LOCAL i, entry, name, prior, fileH
MEMVAR dbfHelp, ntxHelp, nTiefe, nMaxHelpDeep, _Supervisor
MEMVAR colHelpText, colHelpSel, colHelpBorder, colShadow, colHelpUnSel, colText, colBorder, colSelInput
PUBLIC dbfHelp := "DOCS.DBF", ntxHelp := "DOCS.NTX"
PUBLIC nTiefe := 0, nMaxHelpDeep := 3, _Supervisor := .F.
PUBLIC colHelpText := "W+/B", colHelpSel := "W+/G", colHelpBorder := "G/B"
PUBLIC colShadow := "N+/N", colHelpUnSel := "N/W", colText := "W/B"
PUBLIC colBorder := "G+/B", colSelInput := "N/W"
ClearWin(0,0,24,79,"W/N",".")
p := Profile():New("one")
PutLine(h,"profile",p:Name)
p:SetVar("First","key","123"):SetVar("First","Key",2):SetVar("Next","KEY",.F.)
PutLine(h,"count",Len(p:Section))
PutLine(h,"old section",FindSection(p,"FIRST"))
PutLine(h,"old variable",FindVariable(p:Section[1],"kEy"))
a := FindVarInSection(p,"NEXT","key")
PutLine(h,"pair",Str(a[1],1)+Str(a[2],1))
PutLine(h,"number",p:GetVar("first","KEY"))
PutLine(h,"flag",p:GetAny("Key",2))
PutLine(h,"missing",p:GetAny("Key",3))
PutLine(h,"getsysvar",GetSysVar("key",p))
v := Variable():New("unchanged",3)
PutLine(h,"first type",v:Type)
v:Put("new")
PutLine(h,"second type",v:Type)
PutLine(h,"second value",v:Get())
s := Script():New("TEST.SCR")
s:Add("SET","Key","alpha"):Add("ON","Lock","event")
PutLine(h,"before write",s:GetVar("kEy"))
s:Write()
s:SetVar("Key","beta"):Write()
PutLine(h,"backup",File("TEST.SC~"))
s:Read()
PutLine(h,"entry count",Len(s:Entries))
PutLine(h,"after read",s:GetVar("Key"))
s:Read(.T.)
PutLine(h,"additive",Len(s:Entries))
s:Get("BAD","key")
PutLine(h,"remarks",Len(s:Remarks)>0)
s:ClearLog()
PutLine(h,"clear",s:Remarks)
l := Level():New():Add(" aa "):Add("AA"):Add("edit")
PutLine(h,"levels",Len(l:Levels))
PutLine(h,"level index",l:Find(" Edit "))
PutLine(h,"roundtrip",Str2Level(Level2Str(l)):Levels[2])
u := User():New("Testing","tester","t",,l)
PutLine(h,"user",u:LongName)
PutLine(h,"password",u:Password)
PutLine(h,"authenticated",u:Authentic)
PutLine(h,"level",u:Level:Find("aa"))
PutLine(h,"id len",Len(TextID2Bin("1.2.3")))
PutLine(h,"id text",BinID2Text(TextID2Bin("1.2.3")))
PutLine(h,"id terminator",BinID2Text(Chr(100)+Chr(0)+Chr(7)))
PutLine(h,"help fallback",Help4SysDB("absent","x"))
CrtHelp()
PutLine(h,"help created",File(dbfHelp))
CrtHIndex()
PutLine(h,"help index",File(ntxHelp))
PutLine(h,"help open",OpenHelp(.T.))
PutLine(h,"help append",AddHelp())
entry := HelpEntry():Read()
entry:HelpID := "N1"
entry:P_Name := "UNIT"
entry:P_Line := 12
entry:P_Variable := "VALUE"
entry:SeeAlso := " menu , docs"
entry:HelpText := "Notes"
entry:PosTop := 2
entry:PosLeft := 4
entry:PosBottom := 11
entry:PosRight := 43
entry:Centered := .T.
entry:Write()
entry := HelpEntry():Read()
PutLine(h,"entry id",RTrim(entry:HelpID))
PutLine(h,"related",Len(entry:SeeAlsoArray))
PutLine(h,"related last",entry:SeeAlsoArray[2])
PutLine(h,"entry row",entry:PosTop)
PutLine(h,"entry col",entry:PosLeft)
prior := SaveScreen(0,0,24,79)
fileH := FCreate("WINDOWS.BIN")
ShowHelpRSC(entry)
FWrite(fileH,SaveScreen(0,0,24,79))
Look4Verweis(entry:PosTop,entry:PosLeft,entry:PosBottom,entry:PosRight,entry:SeeAlsoArray,.T.)
FWrite(fileH,SaveScreen(0,0,24,79))
RestScreen(0,0,24,79,prior)
Keyboard Chr(27)
ShowHelp()
PutLine(h,"viewer restored",SaveScreen(0,0,24,79)==prior)
nTiefe := 0
Keyboard Chr(27)
SearchReference("N1")
PutLine(h,"reference restore",RecNo())
SetKey(7,{|| FWrite(fileH,SaveScreen(0,0,24,79)) })
Keyboard Chr(7)+Chr(23)+Chr(13)
PutLine(h,"take help fields",GetHelpInfo(entry))
SetKey(7,Nil)
FWrite(fileH,SaveScreen(0,0,24,79))
PutLine(h,"help editor restored",SaveScreen(0,0,24,79)==prior)
Keyboard Chr(23)+Chr(4)+Chr(13)
EditHelp()
PutLine(h,"edit abort restored",SaveScreen(0,0,24,79)==prior)
CloseHelp()
Keyboard Chr(27)
PutLine(h,"known help",FindHelp("UNIT"+Space(16),12,"VALUE"+Space(15)))
Keyboard Chr(27)
PutLine(h,"context help",Help("UNIT",12,"VALUE"))
PutLine(h,"help closed",Select("HELP"))
s := SysTable():Initialize("","")
PutLine(h,"empty path",s:Path)
PutLine(h,"no tables",Len(s:Databases))
PutLine(h,"find empty",FindPath(""))
PutLine(h,"find new",FindPath("WHERE"))
PutLine(h,"find existing",FindPath("WHERE"))
FOR i := 1 TO 5
   name := {"USER","EVENTS","COLORS","EQUATION","PRINTER"}[i]
   SysTabCrt(name,"T"+LTrim(Str(i)))
   USE ("T"+LTrim(Str(i))) NEW
   PutLine(h,name+" fields",Len(DBStruct()))
   PutLine(h,name+" first",FieldName(1))
   USE
NEXT
SetRCSysTab("USER EVENTS","")
PutLine(h,"get user",GetSysTable("USER"))
PutLine(h,"get events",GetSysTable("EVENTS"))
PutLine(h,"get unknown",GetSysTable("XXX"))
PutLine(h,"open user",OpenSysDB("USER",.F.))
PutLine(h,"user count",RecCount())
CloseSysDB("USER")
PutLine(h,"user closed",Select("USER"))
u := User():New("Ada","ADA","AA","sample",l)
u:Save("notes")
u:Password := "BAD"
PutLine(h,"bad password",u:Check())
u:Password := " SAMPLE "
PutLine(h,"good password",u:Check())
u:Get()
PutLine(h,"saved signum",RTrim(u:Signum))
PutLine(h,"saved role",u:Level:Find("edit"))
SetKey(7,{|| FWrite(fileH,SaveScreen(0,0,24,79)) })
Keyboard "ADA"+Chr(7)+Chr(13)+"SAMPLE"+Chr(7)+Chr(13)
u := User():Login()
SetKey(7,Nil)
PutLine(h,"interactive login",u:Authentic)
PutLine(h,"logged in",RTrim(u:LongName))
PutLine(h,"help color callback",Help4SysDB("COLORS","x"))
PutLine(h,"help printer callback",Help4SysDB("PRINT","eventprinter"))
entry := Registry():New("TEST.REG")
PutLine(h,"reg name",entry:Name)
PutLine(h,"reg path",entry:SysPath)
PutLine(h,"reg first exists",entry:Exists)
PutLine(h,"reg open",entry:Open())
Go Top
PutLine(h,"root id",BinID2Text(FieldGet(1)))
PutLine(h,"root name",RegEntry():Get():Name)
entry:AddEntry()
entry:AddEntry()
Go Top
s := Family():GetFamily(BinID2Text(FieldGet(1)))
PutLine(h,"children",s:Children)
PutLine(h,"sisters",s:Sisters)
PutLine(h,"generation",s:Generation)
PutLine(h,"position",s:Position)
Skip
s:GetFamily(BinID2Text(FieldGet(1)))
PutLine(h,"next id",s:ID)
PutLine(h,"parent id",s:Mother)
PutLine(h,"next sisters",s:Sisters)
s:GotoMother()
PutLine(h,"goto parent",BinID2Text(FieldGet(1)))
PutLine(h,"find existing",entry:FindEntry(s:Mother))
Skip
entry:DeleteEntry()
PutLine(h,"after delete",LastRec())
entry:Close()
entry:Check()
PutLine(h,"reg exists",entry:Exists)
ClearWin(0,0,24,79,"W/N",".")
Keyboard Chr(27)
entry:Table()
FWrite(fileH,SaveScreen(0,0,24,79))
PutLine(h,"browser open",entry:IsOpen)
PutLine(h,"browser record",RecNo())
SetKey(7,{|| FWrite(fileH,SaveScreen(0,0,24,79)) })
Keyboard Chr(24)+Chr(13)+"NewName"+Chr(7)+Chr(13)+Chr(27)
entry:Table()
SetKey(7,Nil)
PutLine(h,"renamed child",RegEntry():Get():Name)
Keyboard Chr(22)+Chr(13)+Chr(27)
entry:Table()
PutLine(h,"inserted child",LastRec())
Keyboard Chr(24)+Chr(7)+Chr(4)+Chr(13)+Chr(4)+Chr(13)+Chr(27)
entry:Table()
PutLine(h,"deleted child",LastRec())
FOR i := 1 TO 3
   DBAppend()
   FieldPut(1,Replicate(Chr(42),85)+Chr(40-i)+Replicate(Chr(0),169))
   FieldPut(2,"long "+LTrim(Str(i)))
   DBCommit()
NEXT
entry:Close()
name := Nil
a := Nil
s := Script():New(@name)
PutLine(h,"default script name",Right(name,4))
s:Read(@a)
PutLine(h,"read additive default",a)
name := "abc"
a := "dEf"
s:Find(@name,@a)
PutLine(h,"find by reference",name+"/"+a)
a := Nil
p:GetAny("key",@a)
PutLine(h,"default match",a)
name := " edIT "
l:Add(@name)
PutLine(h,"level by reference",name)
name := " ROOT "
a := "WHERE"
s := SysTable():Initialize(@name,@a)
PutLine(h,"system command",name)
PutLine(h,"system directory",a)
a := Nil
u := User():New(,,,,@a)
PutLine(h,"default user level",ValType(a))
SysTabDef("USER")
OpenSysDB("USER")
PutLine(h,"default user count",LastRec())
CloseSysDB("USER")
CheckSysDB()
Add2SysDB("Mode","ON","state","UI")
p := SDB2Object()
PutLine(h,"import profile",p:Name)
PutLine(h,"imported sections",Len(p:Section))
PutLine(h,"imported value",p:Section[1]:Variable[1]:Get())
PutLine(h,"imported stored type",p:Section[1]:Variable[1]:Type)
FClose(fileH)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE PutLine(h,label,x)
LOCAL t := ValType(x), out
DO CASE
CASE t == "C"
   out := x
CASE t == "N"
   out := LTrim(Str(x))
CASE t == "L"
   out := IIf(x,"T","F")
OTHERWISE
   out := t
ENDCASE
FWrite(h,label+"="+out+Chr(13)+Chr(10))
RETURN

FUNCTION FindSysTable()
RETURN "."

FUNCTION SelectColor()
RETURN "W/N"

FUNCTION GetPrinter()
RETURN "LPT1"
