#include "REICOM.CH"

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), pic := FCreate("PANELS.BIN"), a, i, name, section
LOCAL old := "abcdef", idxkey
MEMVAR _RC_Language
SET DATE GERMAN
SET CENTURY ON
SetColor("W/B,N/W")
CLS
Out(h,"module sys",RCSysDB())
Out(h,"module db",RCDB())
Out(h,"dbx",SysDBName())
Out(h,"idx",SysNTXName())
Out(h,"no close",SdbClose())
Out(h,"check",CheckSysDB())
Out(h,"language",_RC_Language)
section := "A"
name := "n"
idxkey := IndexExpression(@section,@name)
Out(h,"section width",Len(section))
Out(h,"name width",Len(name))
Out(h,"index length",Len(idxkey))
Out(h,"index halves",Left(idxkey,1)+SubStr(idxkey,31,2))
Out(h,"index truncation",Left(IndexExpression(Replicate(old,8),"n"),30))
Out(h,"insert toggle",Add2SysDB("Enabled",.F.,"Switch","APP"))
VARIABLE Label IN APP IS "Blue" DESCRIBE "Name" PICTURE "@S8 XXXXXXXX" DEFAULT "Auto" ;
    WHEN "{||.T.}" VALID "{||.T.}" GERMAN "Kennung" ENGLISH "Label" FRENCH "Nom" LANGUAGE FRA
Out(h,"insert hidden",Add2SysDB("Tom",14.75,"Hidden","APP","99.99",1,99,5,,,,,,,.T.))
Out(h,"insert second",Add2SysDB("Label","Other","Elsewhere","OTHER"))
Out(h,"insert date",Add2SysDB("ZDate",CToD("02.11.1998"),"Day","APP"))
Out(h,"duplicate",Add2SysDB("Label","Replace attempt","new","APP"))
Out(h,"lookup",SetupVar(" label ","OTHER"))
Out(h,"number",SetupVar("tom"))
Out(h,"date",SetupVar("zdate"))
Out(h,"missing",SetupVar("missing"))
Out(h,"argument nil",SetupVar(NIL))
Out(h,"array",SetupArray())
Add2SysDB("Vacant","","empty","ZZZ")
Out(h,"reindex",SysDBReorg())
CheckReferences(h)
Out(h,"shared open",SDBUse(SysDBName(),"RC_SYS_DB",.F.,1))
Out(h,"opened alias",Alias())
Out(h,"fields",Len(DbStruct()))
a := DbStruct()
FOR i := 1 TO Len(a)
    Out(h,"field"+LTrim(Str(i)),a[i,1]+"|"+a[i,2]+"|"+LTrim(Str(a[i,3])))
NEXT
Out(h,"closed",SDBClose())
Out(h,"after close",Alias())
Keyboard Chr(9)+Chr(13)+Chr(27)
a := EditSysDB()
Out(h,"toggle edits",Len(a))
IF Len(a)>0
    Out(h,"key",a[1,1])
    Out(h,"value",a[1,2])
    Out(h,"was",a[1,3])
ENDIF
Out(h,"toggle lookup",SetupVar("enabled"))
Keyboard Chr(9)+Chr(24)+Chr(13)+Chr(13)+Chr(27)
a := EditSysDB()
Out(h,"accept untouched",Len(a))
Out(h,"untouched length",Len(RawValue("APP","Label")))
Keyboard Chr(9)+Chr(24)+Chr(13)+Chr(27)+Chr(27)
a := EditSysDB()
Out(h,"untouched text undo",Len(a))
Out(h,"original text padded",RawValue("APP","Label")=="Blue"+Space(246))
Keyboard Chr(9)+Chr(24)+Chr(13)+"Z"+Chr(27)+Chr(27)
a := EditSysDB()
Out(h,"discard input",Len(a))
Out(h,"discarded length",Len(RawValue("APP","Label")))
Out(h,"discarded text",SetupVar("Label"))
SetKey(126,{|caller,line,fieldName| KeySite(h,pic,"text",caller,line,fieldName)})
Keyboard Chr(9)+Chr(24)+Chr(13)+"~X"+Chr(13)+Chr(27)
a := EditSysDB()
SetKey(126,NIL)
Out(h,"text edits",Len(a))
Out(h,"edited length",Len(RawValue("APP","Label")))
Out(h,"text lookup",SetupVar("Label"))
NumberField(h,pic)
Out(h,"empty memo length",Len(RawValue("ZZZ","Vacant")))
Keyboard Chr(24)+Chr(24)+Chr(9)+Chr(13)+Chr(27)+Chr(27)
a := EditSysDB()
Out(h,"empty undo",Len(a))
IF Len(a)>0
    Out(h,"empty key",a[1,1])
    Out(h,"empty display values",a[1,2]=="" .AND. a[1,3]=="")
ENDIF
Out(h,"empty memo padded",RawValue("ZZZ","Vacant")==Space(250))
Out(h,"write",WriteAsINI())
Out(h,"dbx file",File("CHECK.DBX"))
Out(h,"idx file",File("CHECK.IDX"))
Out(h,"memo file",File("CHECK.DBT"))
DbCreate("ORIGIN",{{"CODE","C",4,0},{"QTY","N",3,0}})
USE ORIGIN NEW EXCLUSIVE
APPEND BLANK
REPLACE CODE WITH "X", QTY WITH 11
APPEND BLANK
REPLACE CODE WITH "B", QTY WITH 7
Out(h,"extend",DBAddFields("ORIGIN",{{"FLAG","L",1,0}},"DEST"))
FWrite(pic,SaveScreen(0,0,24,79))
USE
Out(h,"transfer",DBTransfer("ORIGIN","DEST"))
FWrite(pic,SaveScreen(0,0,24,79))
Out(h,"transfer area",Select())
Out(h,"transfer alias",Alias())
CheckOpen(h)
FClose(pic)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE KeySite(h,pic,kind,caller,line,fieldName)
Out(h,kind+" caller",caller)
Out(h,kind+" line",line)
Out(h,kind+" field",fieldName)
FWrite(pic,SaveScreen(0,0,24,79))
RETURN

STATIC PROCEDURE NumberField(h,pic)
LOCAL changes, numberKeys := Chr(9)+Replicate(Chr(24),3)+Chr(13)
MEMVAR _Supervisor
PRIVATE _Supervisor := .T.
SetKey(126,{|caller,line,fieldName| KeySite(h,pic,"number",caller,line,fieldName)})
Keyboard numberKeys+"~"+Chr(13)+Chr(27)
changes := EditSysDB()
SetKey(126,NIL)
Out(h,"numeric edits",Len(changes))
Out(h,"confirmed raw length",Len(RawValue("APP","Tom")))
Keyboard numberKeys+Chr(27)+Chr(27)
changes := EditSysDB()
Out(h,"numeric undo",Len(changes))
IF Len(changes)>0
    Out(h,"numeric undo key",changes[1,1])
    Out(h,"numeric undo display",changes[1,2]+"/"+changes[1,3])
ENDIF
Out(h,"numeric undo padded",RawValue("APP","Tom")=="14.75"+Space(245))
Out(h,"numeric undo original",SetupVar("Tom")==14.75)
Keyboard numberKeys+Chr(27)+Chr(27)
changes := EditSysDB()
Out(h,"padded numeric undo",Len(changes))
Keyboard numberKeys+"9"+Chr(13)+Chr(27)
changes := EditSysDB()
Out(h,"accepted number",Len(changes))
Out(h,"numeric lookup",SetupVar("Tom")==94.75)
Out(h,"accepted number padded",RawValue("APP","Tom")=="94.75"+Space(245))
RETURN

STATIC FUNCTION RawValue(sectionName,keyName)
LOCAL contents, area := Select()
USE (SysDBName()) NEW ALIAS RAWCFG READONLY
LOCATE FOR AllTrim(FIELD->VARSECTION) == sectionName .AND. AllTrim(FIELD->VARNAME) == keyName
contents := FIELD->VALUE
USE
DbSelectArea(area)
RETURN contents

STATIC PROCEDURE CheckReferences(h)
LOCAL name := " Enabled  ", section := " APP ", value := .F., desc, picture, low, high, initial
LOCAL pre, post, german := "Schalter", english := "Toggle", french := "Oui", lang := "eng extra", hidden
LOCAL lookup, unused, colors, offset, changes
Out(h,"byref duplicate",Add2SysDB(@name,@value,@desc,@section,@picture,@low,@high,@initial,;
    @pre,@post,@german,@english,@french,@lang,@hidden))
Out(h,"normalized name",name)
Out(h,"normalized section",section)
Out(h,"description",desc)
Out(h,"picture",picture)
Out(h,"min",low)
Out(h,"max",high)
Out(h,"initial",initial)
Out(h,"pre",pre)
Out(h,"post",post)
Out(h,"language arg",lang)
Out(h,"hidden",hidden)
lookup := " enabLed "
Out(h,"ref lookup",SetupVar(@lookup,@unused))
Out(h,"ref key",lookup)
Out(h,"ref section",unused)
Keyboard Chr(27)
changes := EditSysDB(@colors,@offset)
Out(h,"cancel",Len(changes))
Out(h,"editor palette",colors)
Out(h,"editor offset",offset)
RETURN

STATIC PROCEDURE CheckOpen(h)
LOCAL fileName := "ORIGIN", areaName, mode, seconds
Out(h,"default open",SDBUse(@fileName,@areaName,@mode,@seconds))
Out(h,"default alias",areaName)
Out(h,"default exclusive",mode)
Out(h,"default seconds",seconds)
DBCloseArea()
RETURN

STATIC PROCEDURE Out(h,label,v)
LOCAL t := ValType(v), value := ""
DO CASE
CASE t == "C" .OR. t == "M"
    value := v
CASE t == "N"
    value := LTrim(Str(v))
CASE t == "L"
    value := IIf(v,"T","F")
CASE t == "D"
    value := DToS(v)
ENDCASE
FWrite(h,label+"="+t+":"+value+Chr(13)+Chr(10))
RETURN
