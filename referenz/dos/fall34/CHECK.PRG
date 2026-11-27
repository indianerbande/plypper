PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   DbCreate( "DATA", { { "CODE", "C", 8, 0 } } )
   USE DATA
   Emit( nOut, "exclusive empty", RLock() )
   Emit( nOut, "exclusive file", FLock() )
   Add( "ALFA" )
   Add( "BETA" )
   INDEX ON CODE TO KEYCODE
   USE
   SET EXCLUSIVE OFF
   USE DATA ALIAS FIRST INDEX KEYCODE
   Emit( nOut, "shared file", FLock() )
   UNLOCK
   GO 1
   Emit( nOut, "shared record", RLock() )
   REPLACE CODE WITH "FIRST"
   COMMIT
   UNLOCK
   GO 2
   Emit( nOut, "second record", RLock() )
   REPLACE CODE WITH "SECOND"
   UNLOCK
   USE DATA SHARED INDEX KEYCODE
   SEEK "SECOND"
   Emit( nOut, "visible after reopen", Found() .AND. RecNo() == 2 )
   GO 5
   Emit( nOut, "shared EOF", RLock() )
   Add( "THIRD" )
   Emit( nOut, "append recno", RecNo() == 3 )
   UNLOCK ALL
   SEEK "THIRD"
   Emit( nOut, "append visible", Found() .AND. RecNo() == 3 )
   CLOSE DATABASES
   SET EXCLUSIVE ON
   USE DATA
   GO 3
   Emit( nOut, "reopened", RTrim( FieldGet( 1 ) ) == "THIRD" )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cCode )
   APPEND BLANK
   REPLACE CODE WITH cCode
   RETURN

PROCEDURE Emit( nOut, cLabel, lSuccess )
   FWrite( nOut, cLabel + "=" + IIF( lSuccess, "T", "F" ) + Chr( 13 ) + Chr( 10 ) )
   RETURN
