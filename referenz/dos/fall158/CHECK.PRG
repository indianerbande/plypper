#include "REICOM.CH"
EXTERNAL _DBTABLE, _DBFLDA, _REG, _WIN, _BLIST, _HLP, _SYSTAB, _USER, _EERROR

PROCEDURE Main()
LOCAL h := FCreate("RESULT.TXT"), n := Network(), u := NetUserData(), x := ServerList()
LOCAL ev := EventError():Create("op","desc",2), padded := "ABC"
Put(h,"event",{ev:Operation,ev:Description,ev:Severity,ev:Recovered,ev:FunctionName,ev:FunctionLine})
Put(h,"header",{NTrim(8),FillRight("Q",3),FillLeft("Q",3),DelRight("1234",2),DelLeft("1234",1)})
Put(h,"byref",{Upright(@padded),padded,Logical(@padded),padded})
Put(h,"crypto",{Encrypt("aZ0"),Decrypt(Encrypt("aZ0")),Len(Encrypt(""))})
Put(h,"menu",{ColorDef(),MenuColor("W+/B,N/W,G/R,B/N,N/N")})
Put(h,"setup",{SysDBName(),SysNTXName(),IndexExpression("AB","key"),SetupVar(NIL)})
CheckSysDB()
Put(h,"sysfiles",{File(SysDBName()),File(SysNTXName()),Add2SysDB("Mode","ON","state","UI")})
Put(h,"sysdup",{Add2SysDB("Mode","OFF","different","UI"),SetupVar("mode","UI"),SetupArray()})
Put(h,"sysreorg",{SysDBReorg(),WriteAsINI(),SdbClose(),File("CHECK.INI")})
n:GetInfo()
u:Read()
x:Find()
Put(h,"net", {n:IsNetwork,n:IsNovell,n:Version,n:Info,n:Serial,n:SFTLevel})
Put(h,"user",{u:UserID,u:StationNumber,u:NetAdrLog,u:NetAdrPhys,u:DefaultServer,u:IsSupervisor})
Put(h,"servers",{Len(x:Server),Server():New("one"):Name})
Put(h,"text",{Upright("fOO"),DelExt("a.b.c"),Extension("a.b.c"),LeadingZero("32",4),Logical("ja")})
Put(h,"conversion",{ConvertX2C({}),ConvertX2C(.F.),ConvertX2C(1.25)})
HeaderCommands(h)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE HeaderCommands(h)
LOCAL seed, term, barMenu, pop, item, simple, colors := ColorSet():Default()
MEMVAR HeaderFlag
FIELD varsection, varname, hidden, info, infoger, infoeng, infofra, valuetype, value, format, formatmin, formatmax, formatdef, preblock, postblock
PUBLISH HeaderFlag AS "first"
PUBLISH HeaderFlag AS "second"
Put(h,"publish",{HeaderFlag,Type("HEADERFLAG")})
DEFAULT seed = "initial"
DEFAULT seed := "replacement"
Put(h,"default",{seed})
seed := NIL
DEFAULT seed := "second form"
Put(h,"default colon",{seed})
term := SetCursor()
COFF
Put(h,"cursor off",{SetCursor()})
CON
Put(h,"cursor on",{SetCursor()})
SetCursor(term)
VARIABLE Heading IN HeaderTests IS 12 DESCRIBE "row" PICTURE "999" RANGE 1,42 DEFAULT 7 ;
   WHEN "{||.T.}" VALID "{||.F.}" HIDDEN GERMAN "Zeile" ENGLISH "Row" FRENCH "Ligne" LANGUAGE ENG
VARIABLE NoOpts IN HeaderTests IS "plain"
VARIABLE Translated IN HeaderTests IS .T. GERMAN "erste" ENGLISH "second" FRENCH "trois" LANGUAGE FRA
USE (SysDBName()) NEW ALIAS HDRDATA READONLY
LOCATE FOR AllTrim(varname) == "Heading"
Put(h,"variable lookup",{Found()})
IF Found()
   Put(h,"variable keys",{AllTrim(varname),AllTrim(varsection),hidden})
   Put(h,"variable info",{AllTrim(info),AllTrim(infoger),AllTrim(infoeng),AllTrim(infofra)})
   Put(h,"variable values",{AllTrim(valuetype),AllTrim(HDRDATA->value),AllTrim(format),;
         AllTrim(formatmin),AllTrim(formatmax),AllTrim(formatdef),AllTrim(preblock),AllTrim(postblock)})
ENDIF
LOCATE FOR AllTrim(varname) == "Translated"
IF Found()
   Put(h,"variable language",{AllTrim(info),hidden})
ENDIF
USE
Put(h,"variable defaults",{SetupVar("NoOpts","HeaderTests")})
NEW BARMENU barMenu LINE 5 MESSAGE ON 19
NEW POPUP pop TOP 2 LEFT 3 MESSAGE ON 20
NEW PROMPT item INTO pop TOP 6 LEFT 8 CAPTION "&Start" COLOR colors CONTENT 17 ID "Key" MESSAGE "tip"
NEW PROMPT simple INTO barMenu CAPTION "Basic"
Put(h,"bar header",{barMenu:ClassName(),barMenu:Top,barMenu:MessagePos,Len(barMenu:Items)})
Put(h,"popup header",{pop:ClassName(),pop:FixPosTop,pop:FixPosLeft,pop:MessagePos,Len(pop:Items)})
Put(h,"prompt header",{item:ClassName(),item:Top,item:Left,item:Text,item:Content,item:ID,item:MessageText,;
                       item:ColorObject==colors,item:Accelerator,pop:Items[1]==item})
Put(h,"simple prompt",{simple:Text,simple:Content,simple:ID,barMenu:Items[1]==simple})
NEW BARMENU barMenu
NEW POPUP pop
Put(h,"menu defaults",{barMenu:Top,barMenu:MessagePos,pop:FixPosTop,pop:FixPosLeft,pop:MessagePos})
RETURN

STATIC PROCEDURE Put(h,label,a)
LOCAL x, v
FOR v := 1 TO Len(a)
   x := a[v]
   FWrite(h,label+"="+ValType(x)+":")
   DO CASE
   CASE ValType(x)=="C"
      FWrite(h,x)
   CASE ValType(x)=="N"
      FWrite(h,LTrim(Str(x)))
   CASE ValType(x)=="L"
      FWrite(h,IIf(x,"T","F"))
   ENDCASE
   FWrite(h,Chr(13)+Chr(10))
NEXT
RETURN


* Resolving the complete library also resolves three application hooks.
FUNCTION FindSysTab()
RETURN NIL
FUNCTION SelectColor()
RETURN NIL
FUNCTION GetPrinter()
RETURN NIL
