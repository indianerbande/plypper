PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), n, ch, lower := "", upper := ""
LOCAL memo := "a"+Chr(13)+Chr(10)+"b"+Chr(141)+Chr(10)+"c"+Chr(13)+"d"+Chr(141)+"e"
SET DATE AMERICAN
SET CENTURY OFF
SET DECIMALS TO 2
ErrorBlock({|err| Break(err)})
Probe(out,"AMPM midnight",{||AMPM("00:05:08")})
Probe(out,"AMPM morning",{||AMPM("09:05:08")})
Probe(out,"AMPM noon",{||AMPM("12:05:08")})
Probe(out,"AMPM afternoon",{||AMPM("13:05:08")})
Probe(out,"AMPM end of day",{||AMPM("24:05:08")})
Probe(out,"DAYS signed",{||{Days(-86399),Days(86400),Days(172802)}})
Probe(out,"SECS",{||{Secs("12:34:56"),Secs("2"),Secs("00:01.5:02")}})
Probe(out,"TSTRING",{||{TString(-1),TString(3661.9),TString(86400+62)}})
Probe(out,"ELAPTIME",{||{ElapTime("23:59:58","00:00:02"),ElapTime("09:00:00","10:01:02")}})
Probe(out,"LENNUM",{||{LenNum(-173),LenNum(1.25),LenNum(10000000000)}})
Probe(out,"FK",{||{FKMax(),FKLabel(0),FKLabel(1),FKLabel(16),FKLabel(40),FKLabel(41)}})
Probe(out,"MOD",{||{Mod(-7,3),Mod(7,-3),Mod(-7,-3),Mod(7.5,2)}})
Probe(out,"MOD zero",{||Mod(7,0)})
Probe(out,"RAT",{||{RAt("aba","ababa"),RAt("","any"),RAt("A","abc"),RAt(Chr(0),"x"+Chr(0)+Chr(0))}})
Probe(out,"PAD strings",{||{Pad("abc",5),PadL("abc",5,"xy"),PadC("abc",6,"."),PadR("abcdef",3,"X"),PadL("abc",2)}})
Probe(out,"PAD types",{||{PadL(-42,6,"0"),PadR(1.25,8,"."),PadR(CToD("01/02/97"),10,"."),PadR(.T.,4),PadR(NIL,5,"x")}})
Probe(out,"PAD edges",{||{PadC("abc",0),PadR("ab",3,""),PadC("abc",6,Chr(0)),PadR("ab",-2)}})
Probe(out,"SOUNDEX",{||{SoundEx("Smith"),SoundEx("Smythe"),SoundEx("Pfister"),SoundEx("Ashcraft"),SoundEx("B-A-B"),SoundEx("123"),SoundEx(Chr(142)+"rger")}})
Probe(out,"HARDCR",{||HardCR(memo)})
Probe(out,"MEMOTRAN defaults",{||MemoTran(memo)})
Probe(out,"MEMOTRAN custom",{||MemoTran(memo,"<>","--")})
Probe(out,"MEMOTRAN empty",{||MemoTran(memo,"","")})
Probe(out,"MEMOLINE hard",{||{MemoLine(memo,20,1),MemoLine(memo,20,2),MemoLine(memo,20,3),MemoLine(memo,20,4)}})
Probe(out,"MEMOLINE wrap",{||{MemoLine("abc def gh",5,1),MemoLine("abc def gh",5,2),MemoLine("abc def gh",5,3),MemoLine("abc def gh",5,2,4,.F.)}})
Probe(out,"MEMOLINE tabs",{||{MemoLine("a"+Chr(9)+"b",8,1,4),MemoLine("a"+Chr(9)+"b",3,2,4),MemoLine("",8,1)}})
Probe(out,"MEMOLINE boundaries",{||{MemoLine("abc",3,1),MemoLine("abc",3,2),MemoLine("abc",3,3),MemoLine("ab",3,2),MemoLine("ab",3,3),MemoLine("",3,2)}})
Probe(out,"MEMOLINE widths",{||{Len(MemoLine("x",255)),Len(MemoLine("x",0)),Len(MemoLine("x",-1)),Len(MemoLine("x",1)),Len(MemoLine("x",NIL,NIL,NIL,NIL))}})
Probe(out,"MEMOLINE line zero",{||Len(MemoLine("x",5,0))})
Probe(out,"MEMOLINE tab edge",{||{MemoLine("x"+Chr(9)+"y",4,1,4),MemoLine("x"+Chr(9)+"y",4,1,0)}})
Probe(out,"GETE absent",{||GetE("PLYPPER_MISSING_ENVIRONMENT_TEST")})
KEYBOARD Chr(13)+Chr(27)+Chr(1)
Inkey()
Probe(out,"READKEY Enter",{||ReadKey()})
Inkey()
Probe(out,"READKEY Esc",{||ReadKey()})
Inkey()
Probe(out,"READKEY Ctrl+A",{||ReadKey()})
FOR n := 0 TO 255
   ch := Chr(n)
   lower += IIf(IsLower(ch),"1","0")
   upper += IIf(IsUpper(ch),"1","0")
NEXT
WriteLine(out,"ISLOWER",lower)
WriteLine(out,"ISUPPER",upper)
Probe(out,"IS first byte",{||{IsLower("az"),IsLower("aZ"),IsUpper("Aa"),IsLower(""),IsUpper("")}})
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Probe(out,label,block)
LOCAL err, value
BEGIN SEQUENCE
   value := Eval(block)
   WriteLine(out,label,Describe(value))
RECOVER USING err
   WriteLine(out,label,"ERROR/"+err:Subsystem+"/"+LTrim(Str(err:SubCode))+"/"+err:Operation)
END SEQUENCE
RETURN
STATIC FUNCTION Describe(value)
LOCAL kind:=ValType(value), text:="", i, b
DO CASE
CASE kind == "C"
   FOR i:=1 TO Len(value)
      b := Asc(SubStr(value,i,1))
      text += Chr(65+Int(b/16))+Chr(65+(b%16))
   NEXT
CASE kind == "N"
   text := LTrim(Str(value,20,3))
CASE kind == "L"
   text := IIf(value,"T","F")
CASE kind == "A"
   FOR i:=1 TO Len(value)
      text += "{"+Describe(value[i])+"}"
   NEXT
ENDCASE
RETURN kind+"/"+text
STATIC PROCEDURE WriteLine(out,label,text)
FWrite(out,label+"|"+text+Chr(13)+Chr(10))
RETURN
