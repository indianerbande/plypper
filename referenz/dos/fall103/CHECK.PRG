REQUEST DBFCDX

STATIC hLog
PROCEDURE Main
   hLog := FCreate("RESULT.TXT")
   DbCreate("T", {{"NAME","C",4,0},{"QTY","N",3,0}}, "DBFCDX")
   USE T VIA "DBFCDX" EXCLUSIVE
   APPEND BLANK
   REPLACE NAME WITH "AB", QTY WITH 1
   APPEND BLANK
   REPLACE NAME WITH "BA", QTY WITH 2
   APPEND BLANK
   REPLACE NAME WITH "BB", QTY WITH 3
   APPEND BLANK
   REPLACE NAME WITH "CA", QTY WITH 4
   APPEND BLANK
   REPLACE NAME WITH "DB", QTY WITH 5
   INDEX ON QTY TAG QQ
   INDEX ON NAME TAG NN
   ShowRows("all")
   SET SCOPE TO "B", "C"
   ShowRows("scope")
   GOTO 1
   LogLine("direct " + LTrim(Str(RecNo())) + IIF(Eof(), " eof", " valid"))
   SKIP
   LogLine("skip " + LTrim(Str(RecNo())) + IIF(Eof(), " eof", " valid"))
   SEEK "A" SOFTSEEK
   LogLine("soft " + LTrim(Str(RecNo())) + IIF(Found(), " found", " missing"))
   SET DESCENDING ON
   ShowRows("scoped desc")
   SET SCOPE TO
   ShowRows("desc")
   SET SCOPETOP TO "C"
   SET SCOPEBOTTOM TO "B"
   ShowRows("new desc scope")
   SET SCOPE TO
   SET DESCENDING OFF
   SET SCOPETOP TO "C"
   ShowRows("top C")
   SET ORDER TO TAG QQ
   ShowRows("other tag")
   SET ORDER TO TAG NN
   ShowRows("remembered scope")
   DELETE TAG NN
   LogLine("order " + LTrim(Str(IndexOrd())) + " " + OrdName(1))
   DELETE TAG QQ
   LogLine("file " + IIF(File("T.CDX"), "T", "F"))
   CLOSE
   FClose(hLog)
   ErrorLevel(7)
   RETURN

STATIC PROCEDURE ShowRows(cTitle)
   LOCAL cLine := cTitle + ":"
   GO TOP
   DO WHILE !Eof()
      cLine += " " + RTrim(NAME)
      SKIP
   ENDDO
   LogLine(cLine)
   RETURN

STATIC PROCEDURE LogLine(cLine)
   FWrite(hLog, cLine + Chr(13)+Chr(10))
   RETURN
