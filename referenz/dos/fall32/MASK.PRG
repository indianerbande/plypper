PROCEDURE Main
   LOCAL GetList := {}, nAmount := 1.25, nOut := FCreate( "RESULT.TXT" )
   SET CONFIRM ON
   SET ESCAPE ON
   CLS
   @ 1, 1 SAY "Amount" GET nAmount PICTURE "999.99"
   Record( nOut, "initial" )
   READ
   Record( nOut, "edited" )
   FWrite( nOut, "value=" + LTrim( Str( nAmount, 8, 2 ) ) + "/" + IIF( Updated(), "Y", "N" ) + "/" + LTrim( Str( LastKey() ) ) + Chr( 13 ) + Chr( 10 ) )
   FClose( nOut )
   RETURN

PROCEDURE Record( nOut, cTitle )
   LOCAL cCells := SaveScreen( 1, 8, 1, 13 ), cValue := "", n
   FOR n := 1 TO Len( cCells ) STEP 2
      cValue := cValue + SubStr( cCells, n, 1 )
   NEXT
   FWrite( nOut, cTitle + "=[" + cValue + "]" + Chr( 13 ) + Chr( 10 ) )
   RETURN
