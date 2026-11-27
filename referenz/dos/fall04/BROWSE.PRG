PROCEDURE ItemsBrowse
   LOCAL oBrowse, nKey
   LOCAL nLog := FCreate( "RESULT.TXT" )

   IF nLog < 0
      ErrorLevel( 90 )
      RETURN
   ENDIF

   DbUseArea( .F., "DBFNTX", "ITEMS.DBF", "ITEMS", .F., .T. )
   DbSetIndex( "ITEMS.NTX" )
   DbGoTop()
   CLS
   @ 1, 2 SAY "Artikel in Indexreihenfolge"

   oBrowse := TBrowseDB( 3, 2, 9, 53 )
   oBrowse:ColSep := " | "
   oBrowse:HeadSep := "-"
   oBrowse:AddColumn( TBColumnNew( "Code", {|| FieldGet( 1 ) } ) )
   oBrowse:AddColumn( TBColumnNew( "Wert", {|| Str( FieldGet( 2 ), 5 ) } ) )
   oBrowse:ForceStable()
   SaveState( nLog, 0, oBrowse )

   DO WHILE .T.
      nKey := Inkey( 0 )
      IF nKey == 13
         WriteLine( nLog, "select=" + CurrentItem() )
         CloseBrowse( nLog )
         RETURN
      ENDIF
      IF nKey == 27
         WriteLine( nLog, "cancel" )
         CloseBrowse( nLog )
         RETURN
      ENDIF
      MoveBrowse( oBrowse, nKey )
      oBrowse:ForceStable()
      SaveState( nLog, nKey, oBrowse )
   ENDDO
   RETURN

PROCEDURE MoveBrowse( oBrowse, nKey )
   IF nKey == 5
      oBrowse:Up()
   ENDIF
   IF nKey == 24
      oBrowse:Down()
   ENDIF
   IF nKey == 18
      oBrowse:PageUp()
   ENDIF
   IF nKey == 3
      oBrowse:PageDown()
   ENDIF
   IF nKey == 1
      oBrowse:GoTop()
   ENDIF
   IF nKey == 6
      oBrowse:GoBottom()
   ENDIF
   IF nKey == 19
      oBrowse:Left()
   ENDIF
   IF nKey == 4
      oBrowse:Right()
   ENDIF
   RETURN

PROCEDURE SaveState( nLog, nKey, oBrowse )
   LOCAL nRow := Row(), nCol := Col()
   LOCAL cCell := SaveScreen( nRow, nCol, nRow, nCol )
   LOCAL nLine := 3

   WriteLine( nLog, "key=" + Num( nKey ) + ",item=" + CurrentItem() )
   WriteLine( nLog, "rowpos=" + Num( oBrowse:RowPos ) + ",colpos=" + Num( oBrowse:ColPos ) + ",top=" + Flag( oBrowse:HitTop ) + ",bottom=" + Flag( oBrowse:HitBottom ) )
   WriteLine( nLog, "row=" + Num( nRow ) + ",col=" + Num( nCol ) + ",attr=" + Num( Asc( SubStr( cCell, 2, 1 ) ) ) )
   DO WHILE nLine < 10
      WriteLine( nLog, "screen=[" + ScreenText( nLine ) + "]" )
      nLine := nLine + 1
   ENDDO
   RETURN

FUNCTION ScreenText( nRow )
   LOCAL cCells := SaveScreen( nRow, 2, nRow, 53 )
   LOCAL cText := "", n := 1
   DO WHILE n < Len( cCells )
      cText := cText + SubStr( cCells, n, 1 )
      n := n + 2
   ENDDO
   RETURN cText

FUNCTION CurrentItem()
   RETURN Num( RecNo() ) + "," + RTrim( FieldGet( 1 ) ) + "," + Num( FieldGet( 2 ) )

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

FUNCTION Flag( lValue )
   IF lValue
      RETURN "T"
   ENDIF
   RETURN "F"

PROCEDURE WriteLine( nLog, cText )
   FWrite( nLog, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN

PROCEDURE CloseBrowse( nLog )
   DbCloseArea()
   FClose( nLog )
   RETURN
