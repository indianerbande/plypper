PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   DbCreate( "DATA.DBF", { { "CODE", "C", 8, 0 }, { "NOTE", "M", 10, 0 } } )
   USE DATA
   Add( "C", Replicate( "x", 700 ) )
   Add( "D", "keep D" )
   Add( "A", "remove A" )
   Add( "B", "keep B" )
   INDEX ON CODE TO DATA
   GO 1
   DELETE
   GO 3
   DELETE
   COMMIT
   State( nOut, "marked" )
   PACK
   State( nOut, "packed" )
   SKIP
   State( nOut, "packed next" )
   SEEK "C"
   State( nOut, "removed" )
   REINDEX
   State( nOut, "reindexed" )
   ZAP
   State( nOut, "zapped" )
   Add( "Z", "restart" )
   COMMIT
   SEEK "Z"
   State( nOut, "new record" )
   USE
   USE DATA INDEX DATA READONLY
   State( nOut, "reopened" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cKey, cValue )
   APPEND BLANK
   REPLACE CODE WITH cKey, NOTE WITH cValue
   RETURN

PROCEDURE State( nOut, cLabel )
   LOCAL cLine
   cLine := cLabel + "=" + LTrim( Str( LastRec() ) ) + "/" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) )
   cLine := cLine + "/" + FieldGet( 2 ) + "/" + IIF( Bof(), "B", "-" ) + IIF( Eof(), "E", "-" )
   cLine := cLine + IIF( Found(), "F", "-" ) + "/" + LTrim( Str( FileSize( "DATA.DBT" ) ) )
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
