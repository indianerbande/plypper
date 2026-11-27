PROCEDURE Main
   LOCAL lEnabled := .F., lChoice := .T., dDate := CToD( "" ), cCode := Space( 5 )
   LOCAL nOut := FCreate( "RESULT.TXT" )
   SET DATE AMERICAN
   SET CENTURY ON
   SET CONFIRM OFF
   SET ESCAPE ON
   CLS
   @ 1, 1 SAY "Flag" GET lEnabled
   @ 2, 1 SAY "Choice" GET lChoice PICTURE "Y"
   @ 3, 1 SAY "Date" GET dDate
   @ 4, 1 SAY "Code" GET cCode PICTURE "99-99"
   WriteLine( nOut, "initial flag=[" + ScreenText( 1, 6, 10 ) + "]" )
   WriteLine( nOut, "initial choice=[" + ScreenText( 2, 8, 12 ) + "]" )
   WriteLine( nOut, "initial date=[" + ScreenText( 3, 6, 15 ) + "]" )
   WriteLine( nOut, "initial code=[" + ScreenText( 4, 6, 12 ) + "]" )
   READ
   WriteLine( nOut, "values=" + IIF( lEnabled, "T", "F" ) + "/" + IIF( lChoice, "T", "F" ) + "/[" + DToS( dDate ) + "]/[" + cCode + "]" )
   WriteLine( nOut, "flag=[" + ScreenText( 1, 6, 10 ) + "]" )
   WriteLine( nOut, "choice=[" + ScreenText( 2, 8, 12 ) + "]" )
   WriteLine( nOut, "date=[" + ScreenText( 3, 6, 15 ) + "]" )
   WriteLine( nOut, "code=[" + ScreenText( 4, 6, 12 ) + "]" )
   WriteLine( nOut, "read=" + IIF( Updated(), "Y", "N" ) + "/" + LTrim( Str( LastKey() ) ) )
   FClose( nOut )
   RETURN

FUNCTION ScreenText( nRow, nLeft, nRight )
   LOCAL cCells := SaveScreen( nRow, nLeft, nRow, nRight )
   LOCAL cText := "", n
   FOR n := 1 TO Len( cCells ) STEP 2
      cText := cText + SubStr( cCells, n, 1 )
   NEXT
   RETURN cText

PROCEDURE WriteLine( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
