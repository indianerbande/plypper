PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" )
   FIELD NAME, CITY, SEQ, BORN
   SET DATE AMERICAN
   SET CENTURY ON
   DbCreate( "PEOPLE", { { "NAME", "C", 8, 0 }, { "CITY", "C", 8, 0 }, { "SEQ", "N", 5, 0 }, { "BORN", "D", 8, 0 } } )
   USE PEOPLE
   Add( "Ruth", "Linz", 3, CToD( "03/01/2002" ) )
   Add( "Anna", "Wien", 1, CToD( "01/01/1999" ) )
   Add( "Adam", "Linz", 7, CToD( "03/02/2002" ) )
   Add( "Bert", "Linz", 4, CToD( "" ) )
   Add( "Ute", "Wien", -3, CToD( "01/01/2001" ) )
   INDEX ON Upper( CITY ) + Upper( NAME ) TO BYCITY
   INDEX ON SEQ * 2 + 1 TO BYSEQ
   INDEX ON BORN + 1 TO BYDATE
   SET INDEX TO BYCITY, BYSEQ, BYDATE
   Show( nOut, "created" )
   SEEK "LINZ    BE"
   Out( nOut, "exact prefix" )
   SET SOFTSEEK ON
   SEEK "SALZBURG"
   Out( nOut, "soft prefix" )
   GO 3
   REPLACE CITY WITH "Graz", SEQ WITH -8
   Add( "Karl", "Linz", 2, CToD( "03/02/2002" ) )
   COMMIT
   Show( nOut, "updated" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Add( cName, cCity, nSeq, dBorn )
   APPEND BLANK
   REPLACE NAME WITH cName, CITY WITH cCity, SEQ WITH nSeq, BORN WITH dBorn
   RETURN

PROCEDURE Show( nOut, cLabel )
   LOCAL nOrder
   FOR nOrder := 1 TO 3
      SET ORDER TO nOrder
      FWrite( nOut, cLabel + "/" + IndexKey( nOrder ) + Chr( 13 ) + Chr( 10 ) )
      GO TOP
      DO WHILE ! Eof()
         Out( nOut, "row" )
         SKIP
      ENDDO
   NEXT
   SET ORDER TO 1
   RETURN

PROCEDURE Out( nOut, cLabel )
   FWrite( nOut, cLabel + "=" + RTrim( FieldGet( 1 ) ) + "/" + RTrim( FieldGet( 2 ) ) + "/" + LTrim( Str( FieldGet( 3 ) ) ) + "/" + IIF( Found(), "F", "-" ) + Chr( 13 ) + Chr( 10 ) )
   RETURN
