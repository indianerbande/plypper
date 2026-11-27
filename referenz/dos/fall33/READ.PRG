PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), nOrder
   USE PEOPLE INDEX BYCITY, BYSEQ, BYDATE
   REPLACE NAME WITH "Anton"
   COMMIT
   FOR nOrder := 1 TO 3
      SET ORDER TO nOrder
      FWrite( nOut, IndexKey( nOrder ) + Chr( 13 ) + Chr( 10 ) )
      GO TOP
      DO WHILE ! Eof()
         FWrite( nOut, RTrim( FieldGet( 1 ) ) + "/" + RTrim( FieldGet( 2 ) ) + "/" + LTrim( Str( FieldGet( 3 ) ) ) + "/" + DToS( FieldGet( 4 ) ) + Chr( 13 ) + Chr( 10 ) )
         SKIP
      ENDDO
   NEXT
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN
