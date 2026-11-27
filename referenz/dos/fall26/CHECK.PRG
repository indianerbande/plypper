PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), cTarget := "DETAIL"
   FIELD CODE
   DbCreate( "MASTER.DBF", { { "CODE", "C", 8, 0 }, { "POS", "N", 3, 0 } } )
   DbCreate( "DETAIL.DBF", { { "CODE", "C", 8, 0 }, { "NAME", "C", 8, 0 } } )
   USE MASTER
   APPEND BLANK
   REPLACE CODE WITH "B", POS WITH 2
   APPEND BLANK
   REPLACE CODE WITH "A", POS WITH 1
   APPEND BLANK
   REPLACE CODE WITH "X", POS WITH 4
   USE DETAIL NEW
   APPEND BLANK
   REPLACE CODE WITH "A", NAME WITH "FIRST"
   APPEND BLANK
   REPLACE CODE WITH "B", NAME WITH "SECOND"
   INDEX ON CODE TO DETAIL
   SELECT MASTER
   GO TOP
   WriteLine( nOut, "select=" + Alias() + "/" + DETAIL->( Alias() ) + "/" + Alias() )
   WriteLine( nOut, "dynamic=" + (cTarget)->( Alias() ) + "/" + RTrim( (cTarget)->NAME ) )
   SET RELATION TO CODE INTO DETAIL
   Show( nOut, "related" )
   GO 2
   Show( nOut, "second" )
   GO 3
   Show( nOut, "missing" )
   GO 1
   REPLACE CODE WITH "A"
   Show( nOut, "modified" )
   GO 4
   Show( nOut, "parent eof" )
   GO 1
   SET RELATION TO
   GO 3
   Show( nOut, "cleared" )
   DETAIL->( DbClearIndex() )
   GO 1
   DbSetRelation( "DETAIL", {|| FieldGet( 2 ) }, "POS" )
   Show( nOut, "physical" )
   GO 2
   Show( nOut, "physical second" )
   GO 3
   Show( nOut, "physical missing" )
   CLOSE DATABASES
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Show( nOut, cLabel )
   LOCAL cText := cLabel + "=" + RTrim( FieldGet( 1 ) ) + "/" + RTrim( DETAIL->NAME )
   cText := cText + "/" + LTrim( Str( DETAIL->( RecNo() ) ) ) + "/" + IIF( DETAIL->( Eof() ), "E", "-" )
   WriteLine( nOut, cText )
   RETURN

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
