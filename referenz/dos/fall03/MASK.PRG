PROCEDURE EntryMask
   LOCAL GetList := {}
   LOCAL cName := Space( 6 ), nCode := 12
   LOCAL nLog := FCreate( "RESULT.TXT" )

   IF nLog < 0
      ErrorLevel( 90 )
      RETURN
   ENDIF

   SET CONFIRM ON
   SET ESCAPE ON
   CLS
   @ 1, 2 SAY "Artikelmaske"
   @ 3, 2 SAY "Name:" GET cName PICTURE "@!" VALID CheckName( nLog, cName )
   @ 4, 2 SAY "Code:" GET nCode PICTURE "99" VALID CheckCode( nLog, nCode )
   SaveMask( nLog, "start" )
   READ
   WriteLine( nLog, "end:key=" + NumText( LastKey() ) + ",updated=" + Flag( Updated() ) )
   WriteLine( nLog, "value:name=[" + cName + "],code=" + NumText( nCode ) )
   SaveMask( nLog, "end" )
   FClose( nLog )
   RETURN

FUNCTION CheckName( nLog, cName )
   LOCAL lOk := 0 < Len( RTrim( cName ) )
   WriteLine( nLog, "valid:name=[" + cName + "],ok=" + Flag( lOk ) + ",key=" + NumText( LastKey() ) )
   RETURN lOk

FUNCTION CheckCode( nLog, nCode )
   LOCAL lOk := 10 < nCode
   WriteLine( nLog, "valid:code=" + NumText( nCode ) + ",ok=" + Flag( lOk ) + ",key=" + NumText( LastKey() ) )
   RETURN lOk

PROCEDURE SaveMask( nLog, cPhase )
   WriteLine( nLog, cPhase + ":title=[" + ScreenText( 1, 13 ) + "]" )
   WriteLine( nLog, cPhase + ":name=[" + ScreenText( 3, 13 ) + "]" )
   WriteLine( nLog, cPhase + ":code=[" + ScreenText( 4, 13 ) + "]" )
   RETURN

FUNCTION ScreenText( nRow, nRight )
   LOCAL cCells := SaveScreen( nRow, 2, nRow, nRight )
   LOCAL cText := "", n := 1
   DO WHILE n < Len( cCells )
      cText := cText + SubStr( cCells, n, 1 )
      n := n + 2
   ENDDO
   RETURN cText

FUNCTION NumText( nValue )
   RETURN LTrim( Str( nValue ) )

FUNCTION Flag( lValue )
   IF lValue
      RETURN "T"
   ENDIF
   RETURN "F"

PROCEDURE WriteLine( nLog, cText )
   FWrite( nLog, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
