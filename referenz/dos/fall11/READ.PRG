PROCEDURE ReadPair
   LOCAL nOut := FCreate( "RESULT.TXT" ), cText
   USE NOTES READONLY
   GO TOP
   DO WHILE ! Eof()
      cText := FieldGet( 2 )
      FWrite( nOut, RTrim( FieldGet( 1 ) ) + "=" + cText + Chr( 13 ) + Chr( 10 ) )
      SKIP
   ENDDO
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN
