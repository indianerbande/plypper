PROCEDURE Main
   LOCAL nCount, nSum1, nSum2, nMean, hLog := FCreate("RESULT.TXT"), n
   DbCreate("T", {{"KEY","C",2,0},{"QTY","N",4,0},{"VAL","N",4,0}})
   USE T
   FOR n := 1 TO 5
      APPEND BLANK
      REPLACE KEY WITH IIF(n < 4,"A","B"), QTY WITH n, VAL WITH n*10
   NEXT
   GO TOP
   DELETE NEXT 2 FOR QTY == 2
   RECALL RECORD 2
   GO TOP
   REPLACE QTY WITH QTY * 2, VAL WITH VAL + 1 NEXT 3 FOR QTY >= 2
   GO TOP
   COUNT WHILE VAL < 40 TO nCount
   GO TOP
   SUM QTY, VAL TO nSum1, nSum2 NEXT 4 FOR QTY >= 2
   GO TOP
   AVERAGE QTY TO nMean NEXT 3
   FWrite(hLog, "stats " + LTrim(Str(nCount)) + " " + LTrim(Str(nSum1)) + " " + LTrim(Str(nSum2)) + " " + LTrim(Str(nMean,10,2)) + Chr(13)+Chr(10))
   INDEX ON KEY TO K
   SEEK "A" LAST
   FWrite(hLog, "seek " + LTrim(Str(RecNo())) + Chr(13)+Chr(10))
   GO TOP
   LOCATE FOR QTY >= 4 NEXT 3
   FWrite(hLog, "locate " + LTrim(Str(RecNo())) + Chr(13)+Chr(10))
   CONTINUE
   FWrite(hLog, "continue " + LTrim(Str(RecNo())) + Chr(13)+Chr(10))
   CONTINUE
   FWrite(hLog, "end " + LTrim(Str(RecNo())) + " " + IIF(Found(),"T","F") + Chr(13)+Chr(10))
   FClose(hLog)
   ErrorLevel(7)
   RETURN
