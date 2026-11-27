PROCEDURE ReadIndexes
   LOCAL nOut := FCreate( "RESULT.TXT" ), nOrder
   USE PEOPLE INDEX CODES, GROUPS READONLY
   FOR nOrder := 1 TO 2
      SET ORDER TO nOrder
      GO TOP
      DO WHILE ! Eof()
         FWrite( nOut, IndexKey( nOrder ) + "=" + RTrim( FieldGet( 1 ) ) + "/" + RTrim( FieldGet( 2 ) ) + Chr( 13 ) + Chr( 10 ) )
         SKIP
      ENDDO
   NEXT
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN
