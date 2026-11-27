PROCEDURE ReadIndexes
   LOCAL nOut := FCreate( "RESULT.TXT" ), nOrder
   USE DATA INDEX BYNUM, BYDATE READONLY
   FOR nOrder := 1 TO 2
      SET ORDER TO nOrder
      GO TOP
      DO WHILE ! Eof()
         FWrite( nOut, IndexKey( nOrder ) + "=" + RTrim( FieldGet( 1 ) ) + "/" + LTrim( Str( FieldGet( 2 ), 8, 2 ) ) + "/[" + DToS( FieldGet( 3 ) ) + "]" + Chr( 13 ) + Chr( 10 ) )
         SKIP
      ENDDO
   NEXT
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN
