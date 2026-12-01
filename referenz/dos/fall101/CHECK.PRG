PROCEDURE Main
   LOCAL cSaved, hOut := FCreate("RESULT.TXT")
   PRIVATE cName := "DOS"
   SET CONSOLE OFF
   SET PRINTER TO PRINTED.PRN
   SET MARGIN TO 3
   SET PRINTER ON
   ? "one"
   ?? "!"
   EJECT
   ? "two"
   SET PRINTER OFF
   SET DEVICE TO PRINTER
   @ 2,1 SAY "three"
   SET DEVICE TO SCREEN
   SET PRINTER TO
   TEXT TO FILE BLOCK.TXT
  spaced characters: {; ! ? // yes}
Name: &cName.
   ENDTEXT
   TYPE BLOCK.TXT TO FILE TYPED.TXT
   CLEAR SCREEN
   @ 2,2 TO 4,8 DOUBLE COLOR "GR+/B"
   FWrite(hOut, LTrim(Str(Row())) + "," + LTrim(Str(Col())) + Chr(13)+Chr(10))
   SAVE SCREEN TO cSaved
   @ 1,1 CLEAR TO 4,8
   RESTORE SCREEN FROM cSaved
   FWrite(hOut, SaveScreen(2,2,4,8))
   FClose(hOut)
   ErrorLevel(7)
   RETURN
