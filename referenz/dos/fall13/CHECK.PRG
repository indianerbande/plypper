PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   DbCreate( "PEOPLE.DBF", { { "CODE", "C", 8, 0 }, { "GROUPID", "C", 8, 0 } } )
   USE PEOPLE
   Add( "C", "X" )
   Add( "A", "Z" )
   Add( "B", "Y" )
   INDEX ON CODE TO CODES
   INDEX ON GROUPID TO GROUPS
   Info( nOut, "created" )
   SET INDEX TO CODES, GROUPS
   GO TOP
   Info( nOut, "codes top" )
   SET ORDER TO 2
   Info( nOut, "changed order" )
   GO TOP
   Info( nOut, "groups top" )
   REPLACE CODE WITH "D"
   Info( nOut, "secondary rekey" )
   SET ORDER TO 1
   SEEK "D"
   Info( nOut, "find new code" )
   SET ORDER TO 0
   Info( nOut, "physical order" )
   APPEND BLANK
   REPLACE CODE WITH "C", GROUPID WITH "W"
   Info( nOut, "append in physical order" )
   SET ORDER TO 2
   SEEK "W"
   Info( nOut, "new group" )
   SET ORDER TO 1
   SEEK "C"
   Info( nOut, "new code" )
   COMMIT
   USE
   USE PEOPLE INDEX CODES, GROUPS
   Info( nOut, "opened both" )
   SET ORDER TO 2
   GO TOP
   Info( nOut, "reopen groups" )
   SET INDEX TO
   Info( nOut, "detached" )
   DbSetIndex( "CODES" )
   DbSetIndex( "GROUPS" )
   Info( nOut, "function attach" )
   DbSetOrder( 2 )
   Info( nOut, "function order" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cCode, cGroup )
   APPEND BLANK
   REPLACE CODE WITH cCode, GROUPID WITH cGroup
   RETURN

PROCEDURE Info( nOut, cLabel )
   LOCAL cState := LTrim( Str( IndexOrd() ) ) + "/" + IndexKey( 1 ) + "/" + IndexKey( 2 )
   cState := cState + "/" + LTrim( Str( RecNo() ) ) + "/" + RTrim( FieldGet( 1 ) ) + "/" + RTrim( FieldGet( 2 ) )
   FWrite( nOut, cLabel + "=[" + cState + "]" + Chr( 13 ) + Chr( 10 ) )
   RETURN
