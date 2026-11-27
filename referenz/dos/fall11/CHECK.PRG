PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), cLong := Replicate( "0123456789", 70 )
   DbCreate( "NOTES.DBF", { { "CODE", "C", 8, 0 }, { "NOTE", "M", 10, 0 } } )
   USE NOTES
   APPEND BLANK
   REPLACE CODE WITH "ONE"
   Show( nOut, "blank" )
   REPLACE NOTE WITH "First" + Chr( 13 ) + Chr( 10 ) + "Second"
   Show( nOut, "multiline" )
   APPEND BLANK
   REPLACE CODE WITH "TWO", NOTE WITH cLong
   Show( nOut, "long" )
   APPEND BLANK
   REPLACE CODE WITH "THREE", NOTE WITH "Keep"
   Show( nOut, "next block" )
   GO 1
   REPLACE NOTE WITH "Changed"
   Show( nOut, "overwrite" )
   GO 3
   REPLACE NOTE WITH ""
   Show( nOut, "clear" )
   USE
   USE NOTES READONLY
   GO TOP
   Show( nOut, "reopen one" )
   SKIP
   Show( nOut, "reopen two" )
   SKIP
   Show( nOut, "reopen three" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

PROCEDURE Show( nOut, cTitle )
   LOCAL cText := FieldGet( 2 ), cLine
   cLine := cTitle + "=" + RTrim( FieldGet( 1 ) ) + "/" + ValType( cText ) + "/" + LTrim( Str( Len( cText ) ) )
   cLine := cLine + "/" + Left( cText, 5 ) + "/" + Right( cText, 6 )
   IF "First" $ cText
      cLine := cLine + "/" + LTrim( Str( Asc( SubStr( cText, 6, 1 ) ) ) )
      cLine := cLine + "/" + LTrim( Str( Asc( SubStr( cText, 7, 1 ) ) ) )
   ENDIF
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
