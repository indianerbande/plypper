PROCEDURE Main
LOCAL h := FCreate("RESULT.TXT"), s, c := " aa,,bb;cc ", other := "x/y/z", l := "left", r := "longer", cFirst, cSecond, cSaved
Emit(h,"initial save length",LTrim(Str(Len(SaveToken()))))
Emit(h,"token second",Token(c," ,;",2))
Emit(h,"sep default",HexToStr(TokenSep()))
Emit(h,"sep true",HexToStr(TokenSep(.T.)))
Emit(h,"sep false",HexToStr(TokenSep(.F.)))
Emit(h,"token first no leading",Token("aa.bb",".",1))
Emit(h,"first before",HexToStr(TokenSep(.T.)))
Emit(h,"first after",HexToStr(TokenSep(.F.)))
Emit(h,"token missing",Token("a.b",".",4))
Emit(h,"absent before",HexToStr(TokenSep(.T.)))
Emit(h,"absent after",HexToStr(TokenSep(.F.)))
TokenInit(@c," ,;")
Emit(h,"first token",TokenNext())
Emit(h,"first pos",LTrim(Str(TokenAt())))
s := SaveToken()
Emit(h,"saved length",LTrim(Str(Len(s))))
Emit(h,"token snapshot unchanged",s==SaveToken())
TokenInit(@other,"/")
Emit(h,"other token",TokenNext())
Emit(h,"restore result",RestToken(s))
Emit(h,"restored position",LTrim(Str(TokenAt())))
Emit(h,"restored next",TokenNext())
Emit(h,"restored next again",TokenNext())
Emit(h,"restore same token snapshot",RestToken(s))
Emit(h,"bad snapshot ignored",RestToken(""))
Emit(h,"repeated restore next",TokenNext())
Emit(h,"swap both",StrSwap(@l,@r))
Emit(h,"swap both left",l)
Emit(h,"swap both right",r)
Emit(h,"swap first only",StrSwap(@l,"X"))
Emit(h,"swap first after",l)
Emit(h,"swap second only",StrSwap("prefix",@r))
Emit(h,"swap second after",r)
Make("AA1.DAT","a")
Make("AA2.DAT","bb")
Make("OTHER.BIN","ccc")
Make("SOLO.X","dddd")
Emit(h,"initial state bytes",Len(SaveFSeek()))
cFirst:=FileSeek("AA?.DAT")
Emit(h,"started",cFirst)
cSaved:=SaveFSeek()
Emit(h,"saved state bytes",Len(cSaved))
Emit(h,"self same snapshot",cSaved==SaveFSeek())
Emit(h,"second context",FileSeek("OTHER.BIN"))
Emit(h,"restore result",RestFSeek(cSaved))
Emit(h,"name restored",FileName())
Emit(h,"size restored",FileSize())
cSecond:=FileSeek()
Emit(h,"continues restored cursor",cSecond)
Emit(h,"last restore then next",RestFSeek(cSaved)+FileSeek())
Emit(h,"restore empty result",RestFSeek(""))
Emit(h,"name after empty restore",FileName())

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
CASE cType=="D"
   c:=DToS(x)
CASE cType=="N"
   c:=LTrim(Str(x,12,0))
CASE cType=="L"
   c:=IIf(x,"T","F")
OTHERWISE
   c:=""
ENDCASE
FWrite(h,cLabel+"="+cType+":"+c+Chr(13)+Chr(10))
RETURN
