PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   DbCreate( "ITEMS.DBF", { { "CODE", "C", 8, 0 }, { "SEQ", "N", 4, 0 } } )
   USE ITEMS
   Add( "BRAVO", 10 )
   Add( "DELTA", 20 )
   Add( "ALFA", 30 )
   INDEX ON CODE TO ITEMS
   Trace( nOut, "initial" )

   SEEK "BRAVO"
   REPLACE CODE WITH "ZEBRA"
   Trace( nOut, "after rekey" )
   SKIP -1
   Trace( nOut, "before new key" )
   SEEK "BRAVO"
   Trace( nOut, "old key" )
   SEEK "ZEBRA"
   Trace( nOut, "new key" )

   APPEND BLANK
   Trace( nOut, "blank append" )
   REPLACE CODE WITH "BETA", SEQ WITH 40
   Trace( nOut, "after append" )
   SKIP
   Trace( nOut, "after new key" )
   SEEK "ALFA"
   REPLACE SEQ WITH 31
   Trace( nOut, "payload" )

   COMMIT
   SET INDEX TO
   GO 3
   Trace( nOut, "without index" )
   SET INDEX TO ITEMS
   SKIP
   Trace( nOut, "reattach and skip" )
   USE
   USE ITEMS INDEX ITEMS READONLY
   GO TOP
   DO WHILE ! Eof()
      Trace( nOut, "reopen" )
      SKIP
   ENDDO
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cKey, nSeq )
   APPEND BLANK
   REPLACE CODE WITH cKey, SEQ WITH nSeq
   RETURN

PROCEDURE Trace( nOut, cLabel )
   LOCAL cLine
   cLine := cLabel + "=" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) )
   cLine := cLine + "/" + LTrim( Str( FieldGet( 2 ) ) ) + "/" + IIF( Found(), "F", "-" )
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
