PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   DbCreate( "ITEMS.DBF", { { "CODE", "C", 8, 0 }, { "SEQ", "N", 4, 0 } } )
   USE ITEMS
   Add( "B", 10 )
   Add( "A", 20 )
   Add( "A", 30 )
   Add( "C", 40 )
   GO 2
   DELETE
   State( nOut, "deleted" )
   SET DELETED ON
   State( nOut, "toggle on" )
   GO TOP
   State( nOut, "physical top" )
   SKIP
   State( nOut, "physical skip" )
   SKIP -1
   State( nOut, "physical back" )
   SKIP -1
   State( nOut, "physical bof" )
   GO BOTTOM
   SKIP
   State( nOut, "physical eof" )
   SKIP -1
   State( nOut, "physical eof back" )
   GO 2
   State( nOut, "goto hidden" )
   SKIP 0
   State( nOut, "skip zero" )
   RECALL
   State( nOut, "recalled" )
   DELETE
   GO 4
   DELETE
   INDEX ON CODE TO ITEMS
   State( nOut, "index top" )
   SEEK "A"
   State( nOut, "seek duplicate" )
   SEEK "C"
   State( nOut, "seek hidden" )
   SET SOFTSEEK ON
   SEEK "AA"
   State( nOut, "soft seek" )
   State( nOut, "found again" )
   GO BOTTOM
   State( nOut, "index bottom" )
   GO 3
   DELETE
   SEEK "A"
   State( nOut, "soft hidden range" )
   SET DELETED OFF
   SEEK "A"
   State( nOut, "seek off" )
   SKIP
   State( nOut, "skip off" )
   SET DELETED ON
   GO 1
   DELETE
   GO TOP
   State( nOut, "all hidden top" )
   GO BOTTOM
   State( nOut, "all hidden bottom" )
   SKIP -1
   State( nOut, "all hidden back" )
   SET DELETED OFF
   GO 1
   RECALL
   GO 4
   RECALL
   CLOSE DATABASES
   USE ITEMS INDEX ITEMS
   SEEK "C"
   State( nOut, "reopen" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cKey, nSeq )
   APPEND BLANK
   REPLACE CODE WITH cKey, SEQ WITH nSeq
   RETURN

PROCEDURE State( nOut, cTitle )
   LOCAL cLine
   cLine := cTitle + "=" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) )
   cLine := cLine + "/" + IIF( Bof(), "B", "-" ) + IIF( Eof(), "E", "-" )
   cLine := cLine + IIF( Deleted(), "D", "-" ) + IIF( Found(), "F", "-" )
   cLine := cLine + "/" + LTrim( Str( LastRec() ) )
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
