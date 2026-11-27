PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nLimit := 20
   FIELD SEQ
   DbCreate( "SAMPLE.DBF", { { "CODE", "C", 8, 0 }, { "SEQ", "N", 4, 0 } } )
   USE SAMPLE
   APPEND BLANK
   REPLACE CODE WITH "ONE", SEQ WITH 10
   APPEND BLANK
   REPLACE CODE WITH "TWO", SEQ WITH 20
   APPEND BLANK
   REPLACE CODE WITH "THREE", SEQ WITH 30
   APPEND BLANK
   REPLACE CODE WITH "FOUR", SEQ WITH 40
   APPEND BLANK
   REPLACE CODE WITH "FIVE", SEQ WITH 50
   GO 1
   SET FILTER TO SEQ >= nLimit
   Trace( nOut, "set filter" )
   GO TOP
   Trace( nOut, "top" )
   LOCATE FOR SEQ >= 30
   Trace( nOut, "locate" )
   CONTINUE
   Trace( nOut, "continue one" )
   CONTINUE
   Trace( nOut, "continue two" )
   CONTINUE
   Trace( nOut, "continue eof" )
   GO 1
   Trace( nOut, "direct hidden" )
   SKIP
   Trace( nOut, "skip hidden" )
   nLimit := 40
   GO TOP
   Trace( nOut, "captured limit" )
   INDEX ON CODE TO SAMPLE
   SEEK "F"
   Trace( nOut, "seek eligible" )
   SEEK "THREE"
   Trace( nOut, "seek filtered" )
   SET FILTER TO
   SEEK "THREE"
   Trace( nOut, "cleared" )
   LOCATE FOR SEQ < 15
   Trace( nOut, "index locate" )
   CONTINUE
   Trace( nOut, "index continue" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Trace( nOut, cLabel )
   LOCAL cLine := cLabel + "=" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) )
   cLine := cLine + "/" + IIF( Found(), "F", "-" ) + IIF( Eof(), "E", "-" )
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
