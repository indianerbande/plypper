PROCEDURE Main
LOCAL h:=FCreate("RESULT.TXT"), b, text, block, i
MEMVAR Checked, CRC_Str, CRC_Ber, Chk_Str, Chk_Ber
FIELD NOM,QTY,FLAG
LOCAL labels:={"One","Second"}, defaults:={"  cfg ","value"}
LOCAL crlf:=Chr(13)+Chr(10)
PRIVATE Checked, CRC_Str, CRC_Ber, Chk_Str, Chk_Ber
Emit(h,"module Files",ValType(Files()))
Emit(h,"module Netzwerk",ValType(Netzwerk()))
Emit(h,"module Rsc",ValType(Rsc()))
Emit(h,"module Rsc2",ValType(Rsc2()))
Emit(h,"module Saa",ValType(Saa()))
Emit(h,"module TabEdit",ValType(TabEdit()))
Emit(h,"module Tools",ValType(Tools()))
Emit(h,"module Tabelle",ValType(Tabelle()))
Emit(h,"module Get",ValType(Get()))
Emit(h,"module Profile",ValType(Profile()))
Emit(h,"module SerFunc",ValType(SerFunc()))
Emit(h,"module DfuTool",ValType(DfuTool()))
Emit(h,"module Security",ValType(Security()))
Emit(h,"module DosErrn",ValType(DosErrn()))
Emit(h,"module BigLettr",ValType(BigLettr()))
Emit(h,"module DbTool",ValType(DbTool()))

Emit(h,"uppercase",UpRight("hELLO"))
Emit(h,"empty upper",UpRight())
Emit(h,"first extension",Extension("C:\A.B\F.C"))
Emit(h,"no extension",Extension("NAME"))
Emit(h,"strip extension",DelExt("C:\A.B\F.C"))
Emit(h,"default filename",DelExt())
Emit(h,"printer",ValType(CheckPrn(1)))
FOR i:=0 TO 3
 Keyboard "x"
 CheckPrn(i)
 Emit(h,"printer queued key",Inkey())
NEXT
FOR i:=-1 TO 100
 Emit(h,"error "+LTrim(Str(i)),DosErrName(i))
NEXT
block := JMB_Crt("mSge-extra",20,"biN file",7,Chr(0)+Chr(255)+"ABC")
Emit(h,"packet",HexDump(block))
Emit(h,"valid size",Is_Jmb(block))
Emit(h,"invalid end",Is_Jmb(Left(block,Len(block)-1)))
Emit(h,"header",HexDump(JMB_Head(block)))
Emit(h,"data",HexDump(JMB_Data(block)))
Emit(h,"type",JMB_Type(block))
Emit(h,"name",JMB_Info(block))
Emit(h,"original size",JMB_OrgSiz(block))
Emit(h,"data length",JMB_DatSiz(block))
Emit(h,"number",JMB_BlkNum(block))
Emit(h,"count",JMB_XPect(block))
Emit(h,"fraction",JMB_XPect(JMB_Crt("a",7,"",1,"abc")))
Emit(h,"empty count",JMB_XPect(JMB_Crt("a",5,"",1,"")))
Emit(h,"checksum",JMB_Chk(block))
Emit(h,"crc",JMB_CRC(block))
Emit(h,"verify both",JMB_Check(block,3))
b := Left(block,29)+"Z"+SubStr(block,31)
Emit(h,"corrupt data",JMB_Check(b))
Emit(h,"corrupt checksum",JMB_Check(b,2))
Emit(h,"corrupt both",JMB_Check(b,3))
Emit(h,"computed checksum differs",Chk_Str != Chk_Ber)
Emit(h,"computed crc differs",CRC_Str != CRC_Ber)
Emit(h,"caller check status",Checked)
Emit(h,"empty packet",Is_Jmb(""))
Emit(h,"partial header",JMB_OrgSiz("a"))
b := JMB_Crt("FILE",-1,"",256,Replicate("a",128))
Emit(h,"long packet checksum",JMB_Chk(b))
Emit(h,"long packet crc",JMB_CRC(b))
Emit(h,"long packet verified",JMB_Check(b,3))
Emit(h,"long packet status",Checked)
Emit(h,"long packet stored checksum",Chk_Str)
Emit(h,"long packet computed checksum",Chk_Ber)
Emit(h,"one byte crc",JMB_CRC("a"))
Emit(h,"one byte checksum",JMB_Chk("a"))
Emit(h,"four byte crc",JMB_CRC("ABCD"))
Emit(h,"four byte checksum",JMB_Chk("ABCD"))
FOR i:=0 TO 10
 b := Left("ABCDEFGHIJ",i)
 Emit(h,"short fields",HexDump(L2Bin(JMB_Chk(b))+L2Bin(JMB_CRC(b))))
NEXT
text:="one  "+crlf+" two"+crlf+""
Emit(h,"insert",HexDump(AddLine(text,1,"{new}")))
Emit(h,"delete",HexDump(DelLine(text,1)))
Emit(h,"change",HexDump(ChangeLine(text,2,"new  ")))
Emit(h,"beyond end",HexDump(AddLine("a",3,"x")))
Emit(h,"empty first",HexDump(AddLine("",0,"x")))
Emit(h,"remove missing",HexDump(DelLine("a",4)))
Emit(h,"insert before",HexDump(AddLine("one"+crlf+"two",0,"PRE")))
Emit(h,"wrap",HexDump(ChangeLine(Replicate("t",90),2,"Z")))
Emit(h,"word wrap",HexDump(AddLine(Replicate("a",75)+" two words",0,"x")))
Emit(h,"tab wrap",HexDump(AddLine("a"+Chr(9)+"b",0,"x")))
Emit(h,"soft break",HexDump(AddLine("a"+Chr(141)+Chr(10)+"b",0,"x")))
Emit(h,"just LF",HexDump(AddLine("a"+Chr(10)+"b",0,"x")))
Emit(h,"empty memo",HexDump(AddLine(crlf+crlf,0,"x")))
Emit(h,"negative line",HexDump(AddLine("a",-1,"x")))
Emit(h,"profile missing",LoadIni("MISSING.INI"))
MemoWrit("SETUP.INI","[abc]"+crlf+"NAME = value"+crlf)
Emit(h,"profile",HexDump(LoadIni("SETUP.INI")))
Emit(h,"get profile",ProfileGet("abc","name","SETUP.INI"))
Emit(h,"put original type",ValType(ProfilePut("abc","x","SETUP.INI")))
Emit(h,"unchanged",HexDump(LoadIni("SETUP.INI")))
MemoWrit("CHECK.INI","ok")
Emit(h,"program ini",IniFile())
Emit(h,"program override",IniFile("ZZZ"))
Keyboard Chr(13)
Emit(h,"save",SaveIni("SETUP.INI","new value"))
Emit(h,"backup",HexDump(LoadIni("SETUP.BAK")))
Emit(h,"saved",HexDump(LoadIni("SETUP.INI")))
text:="bIg"
Emit(h,"upper ref",UpRight(@text))
Emit(h,"upper argument",text)
text:="demo.dat"
Emit(h,"strip ref",DelExt(@text))
Emit(h,"strip argument",text)
MemoWrit("NEW.CFG","old config")
Keyboard Chr(27)
Emit(h,"make ini",MakeIni("NEW.CFG",labels,{"a","A"},{"One","Two"},defaults))
Emit(h,"make labels",Len(labels[1]))
Emit(h,"make defaults",Len(defaults[1]))
Emit(h,"make ini text",HexDump(LoadIni("NEW.CFG")))
Emit(h,"make backup",HexDump(LoadIni("NEW.SIK")))
Emit(h,"make mismatch",MakeIni("BAD.CFG",labels,{"a"},{},defaults))
Emit(h,"missing text",TransDB())
Emit(h,"missing record",TransDB("hello"))
Emit(h,"missing table",TransDB("hello",1))
Emit(h,"missing file",TransDB("hello",1,"MISSING.DBF"))
DbCreate("T",{{"NOM","C",8,0},{"QTY","N",4,0},{"FLAG","L",1,0}})
USE T
APPEND BLANK
REPLACE NOM WITH "North", QTY WITH 17, FLAG WITH .T.
APPEND BLANK
REPLACE NOM WITH "South"
Emit(h,"substitute",TransDB("X {Feld:NOM}/{FELD:QTY}/{Feld:FLAG}",1))
text:="{Feld:NOM}"
Emit(h,"substitution reference",TransDB(@text,2))
Emit(h,"substitution argument",text)
Emit(h,"restore record",RecNo())
Emit(h,"date",TransDB("{Datum:Punkt}",2)==DToC(Date()))
Emit(h,"date long",TransDB("{Datum:Alpha}",2)==DMY(Date(),.T.))
Emit(h,"date setting",DtoC(CToD("14.06.1995")))
Emit(h,"unknown token",TransDB("x{w} {Feld:NOPE}",2))
Emit(h,"empty braces",TransDB("a{}b",2))
Emit(h,"missing brace",TransDB("a{open",2))
Emit(h,"extra close",TransDB("a}close",2))
Emit(h,"nested braces",TransDB("a{A{B}C}d",2))
USE
Emit(h,"open by name",TransDB("{Feld:NOM}",1,"T.DBF"))
Emit(h,"closed",Used())
SetScrMode(3)
MenuMask("TPC",".")
Emit(h,"CTGR filler",CharOdd(ScreenStr(3,1,1)))
SetScrMode(7)
Emit(h,"monochrome palette",ColorDef())
MenuMask("TPC",".")
Emit(h,"monochrome title",Asc(CharEven(ScreenStr(0,39,1))))
Emit(h,"monochrome body",Asc(CharEven(ScreenStr(3,1,1))))
SetScrMode(3)
FClose(h)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Emit(h,label,v)
LOCAL t:=ValType(v)
DO CASE
CASE t=="N"
 v:=LTrim(Str(v,21,6))
CASE t=="L"
 v:=IIf(v,"T","F")
CASE t!="C"
 v:=t
ENDCASE
FWrite(h,label+"="+v+Chr(13)+Chr(10))
RETURN

STATIC FUNCTION HexDump(data)
LOCAL i, result := "", digits := "0123456789ABCDEF", n
FOR i := 1 TO Len(data)
 n := Asc(SubStr(data,i,1))
 result += SubStr(digits,Int(n/16)+1,1) + SubStr(digits,(n%16)+1,1)
NEXT
RETURN result
