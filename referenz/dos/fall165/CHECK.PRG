PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), q, r, p, n, i
FOR i := 1 TO 6
   q := {"190001010000","190003010000","190402292359","199912312359","200002290000","209912312359"}[i]
   r := QToR(q)
   n := QToN(q)
   Put(out, q, {r,RToQ(r),IsR(r),DToS(QToD(q)),n,NToQ(n),AddQ(q,1),DiffQ(q,AddQ(q,-IIf(n==0,0,1)))})
NEXT
FOR i := 1 TO 5
   p := NToP({0,59,1440,1439999,1440000}[i])
   Put(out, "duration", {p,IsP(p),PToN(p)})
NEXT
Put(out,"invalid",{IsR("29.02.00 00:00"),IsR("31.04.01 00:00"),IsR("01.01.01 24:00"),IsP("002D24:00"),IsP("002D00:60")})
Put(out,"runtime",{CheckMonitorType(),GetVers(),DIOComp(),LeadZero(-2,4),AddSpace("  text  ",8),ZeroTrim("5.1000")})
FOR i := 1 TO 12
   Put(out,"locale",{NationMsg(i)})
NEXT
Put(out,"descending",{Asc(Descend("A")),Asc(Descend(Chr(0))),Descend(3),Descend(.T.)})
Colors(out)
FClose(out)
ErrorLevel(7)
RETURN

STATIC PROCEDURE Colors(out)
MEMVAR DN_BCKGND, DN_WINTEX
PRIVATE DN_BCKGND := "W/B", DN_WINTEX := "N/W"
SAVE TO DEFCVGA ALL LIKE DN_*
InitColors("CVGA")
Put(out,"default colors",{BackgroundColor(),WinTextColor(),WinTitleColor()})
PRIVATE DN_WINTEX := "GR+/N"
SAVE TO USERCVGA ALL LIKE DN_*
InitColors()
Put(out,"user colors",{WinTextColor(),WINTEXTCOL(),Set(32)})
Put(out,"say/get",{SayGetColor("W/R","B/G","N/W"),SayGetColor()})
Put(out,"browse",{BrowseColor("R/N","W/B","G/N"),SayGetColor()})
Put(out,"choice",{AChoiceColor("N/W","G/B"),AChoiceColor()})
RETURN

STATIC PROCEDURE Put(out,label,items)
LOCAL i, v, s
FOR i := 1 TO Len(items)
   v := items[i]
   DO CASE
   CASE ValType(v)=="N"
      s := AllTrim(Str(v))
   CASE ValType(v)=="L"
      s := IIf(v,"T","F")
   OTHERWISE
      s := v
   ENDCASE
   FWrite(out,label+"="+ValType(v)+":"+s+Chr(13)+Chr(10))
NEXT
RETURN

FUNCTION SwitchColor(c)
RETURN Token(c,"/",2)+"/"+Token(c,"/",1)
FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
