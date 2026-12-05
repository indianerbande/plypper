PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), crlf := Chr(13)+Chr(10), soft := Chr(141)+Chr(10), tab := Chr(9)
Scan(out,"simple","abcd",5,4,.T.)
Scan(out,"short exact","abcde",5,4,.T.)
Scan(out,"long","abcdefghi",4,4,.T.)
Scan(out,"words","abc def gh",5,4,.T.)
Scan(out,"no wrap","abc def gh",5,4,.F.)
Scan(out,"same width separators","abcd ef  gh i",4,4,.T.)
Scan(out,"spaces","   ab  cd   ",4,4,.T.)
Scan(out,"hard","ab"+crlf+"cd"+crlf,5,4,.T.)
Scan(out,"empty hard",crlf+crlf,5,4,.T.)
Scan(out,"edge hard","abcde"+crlf+"f",5,4,.T.)
Scan(out,"soft","ab"+soft+"cd"+soft+"e",5,4,.T.)
Scan(out,"soft nowrap","ab"+soft+"cd"+soft+"e",5,4,.F.)
Scan(out,"soft edge","abcde"+soft+"f",5,4,.T.)
Scan(out,"loose controls","ab"+Chr(13)+"X"+Chr(10)+"Y"+Chr(141)+"z",6,4,.T.)
Scan(out,"tab","a"+tab+"b"+tab+"cd"+tab+"e",7,4,.T.)
Scan(out,"tab narrow","a"+tab+"b"+tab+"cd",4,4,.T.)
Scan(out,"tab at margin","abc"+tab+"xyz",4,2,.T.)
Scan(out,"tab nowrap","a"+tab+"b"+tab+"cd",4,4,.F.)
Scan(out,"empty","",4,4,.T.)
Scan(out,"OEM",Chr(142)+Chr(0)+Chr(129)+" b",3,4,.T.)
Scan(out,"one","x y",1,4,.T.)
Scan(out,"zero width","ab cd",0,4,.T.)
Scan(out,"width 255","ab cd",255,4,.T.)
Scan(out,"zero tabs","a"+tab+"b",4,0,.T.)
Scan(out,"negative tabs","a"+tab+"b",4,-2,.T.)
Scan(out,"soft after words","abc "+soft+"def gh",5,4,.T.)
Scan(out,"soft and tabs","a"+soft+tab+"bcde",8,4,.T.)
Scan(out,"double soft",soft+soft+"q",6,4,.T.)
Scan(out,"double soft at margin","aa"+tab+soft+soft+"xyz",8,8,.T.)
Scan(out,"soft then hard at margin","abcde"+soft+crlf+"xyz",5,4,.T.)
Scan(out,"soft then tab at margin","abcde"+soft+tab+"xyz",5,4,.T.)
Scan(out,"soft after tab overflow","ba"+tab+"b "+soft+tab+"a"+soft,9,8,.T.)
Scan(out,"small tabs","a"+tab+tab+"b",10,1,.T.)
Scan(out,"wide tabs","a"+tab+"b"+tab+"cd",7,8,.F.)
Scan(out,"maximum width","a b",254,4,.T.)
Stats(out)
FClose(out)
ErrorLevel(7)
RETURN
STATIC PROCEDURE Scan(out,label,value,width,tab,wrap)
LOCAL row, col, pos, aLC, s := "", w := Min(9,width)
IF Empty(value)
   w := 3
ENDIF
FOR row := 0 TO 7
   s += ","+Num(MLPos(value,width,row,tab,wrap))
NEXT
WriteLine(out,label+" start",SubStr(s,2))
s := ""
FOR row := 0 TO 7
   s += ";"
   FOR col := -1 TO w+1
      s += Num(MLCToPos(value,width,row,col,tab,wrap))+","
   NEXT
NEXT
WriteLine(out,label+" get",SubStr(s,2))
s := ""
FOR pos := -1 TO Len(value)+3
   aLC := MPosToLC(value,width,pos,tab,wrap)
   s += ","+Num(aLC[1])+":"+Num(aLC[2])
NEXT
WriteLine(out,label+" pos",SubStr(s,2))
RETURN
STATIC PROCEDURE Stats(out)
WriteLine(out,"defaults",Num(MLPos("abc"))+","+Num(MLPos("abc",5))+","+Num(MLPos(NIL,5,1))+","+Num(MLCToPos("abc"))+","+Num(MLCToPos("abc",5))+","+Num(MLCToPos("abc",5,1))+","+Num(MLCToPos(NIL,5,1,1)))
WriteLine(out,"mpos defaults",Pair(MPosToLC("abc"))+","+Pair(MPosToLC("abc",5))+","+Pair(MPosToLC(NIL,5,1)))
WriteLine(out,"nil optional",Num(MLPos("abcdefghi",4,2,NIL,NIL))+","+Num(MLCToPos("abc",5,1,NIL))+","+Pair(MPosToLC("abc",NIL,1)))
WriteLine(out,"negative rows",Num(MLPos("abc",5,-1))+","+Num(MLCToPos("abc",5,-1,1)))
RETURN
STATIC FUNCTION Pair(aLC)
RETURN Num(aLC[1])+":"+Num(aLC[2])
STATIC FUNCTION Num(n)
RETURN LTrim(Str(n,8))
STATIC PROCEDURE WriteLine(out,label,value)
FWrite(out,label+"|"+value+Chr(13)+Chr(10))
RETURN
