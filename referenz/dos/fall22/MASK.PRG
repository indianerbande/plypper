PROCEDURE Main
   LOCAL aData := { 0, 15 }, nOut := FCreate( "RESULT.TXT" )
   MEMVAR cWorking
   PRIVATE cWorking := "No"
   DbCreate( "ITEMS.DBF", { { "CODE", "C", 2, 0 } } )
   USE ITEMS
   APPEND BLANK
   REPLACE CODE WITH "AA"
   SET CONFIRM ON
   SET ESCAPE ON
   CLS
   @ 1, 1 SAY "DBF" GET ITEMS->CODE PICTURE "@!"
   @ 2, 1 SAY "Array" GET aData[2] PICTURE "99"
   @ 3, 1 SAY "Memo" GET cWorking PICTURE "@!"
   READ
   WriteLine( nOut, "read=[" + ITEMS->CODE + "]/" + Num( aData[2] ) + "/[" + cWorking + "]" )
   WriteLine( nOut, "status=" + IIF( Updated(), "Y", "N" ) + "/" + Num( LastKey() ) )
   USE
   USE ITEMS READONLY
   GO TOP
   WriteLine( nOut, "reopen=[" + FieldGet( 1 ) + "]" )
   USE
   FClose( nOut )
   RETURN

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
