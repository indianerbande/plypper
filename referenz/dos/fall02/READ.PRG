PROCEDURE ReadTable
   LOCAL nReport := FCreate( "RESULT.TXT" )
   IF nReport < 0
      ErrorLevel( 90 )
      RETURN
   ENDIF

   SET SOFTSEEK OFF
   DbUseArea( .F., "DBFNTX", "ITEMS.DBF", "ITEMS", .F., .T. )
   DbSetIndex( "ITEMS.NTX" )

   SEEK "ALFA"
   ReportResult( nReport, "exact" )
   DbSkip( 1 )
   ReportResult( nReport, "next" )

   SEEK "AL"
   ReportResult( nReport, "prefix" )
   SEEK "OMEGA"
   ReportResult( nReport, "miss" )

   DbSeek( "BETA", .T. )
   ReportResult( nReport, "soft" )

   DbGoTop()
   DO WHILE ! Eof()
      WriteLine( nReport, "row=" + RecordText() )
      DbSkip( 1 )
   ENDDO
   WriteLine( nReport, "last=" + Num( LastRec() ) + ",eof=" + Flag( Eof() ) )
   DbCloseArea()
   FClose( nReport )
   RETURN

PROCEDURE ReportResult( nReport, cTag )
   WriteLine( nReport, cTag + "=found:" + Flag( Found() ) + ",eof:" + Flag( Eof() ) + "," + RecordText() )
   RETURN

FUNCTION RecordText()
   RETURN Num( RecNo() ) + "," + RTrim( FieldGet( 1 ) ) + "," + Num( FieldGet( 2 ) )

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

FUNCTION Flag( lValue )
   IF lValue
      RETURN "T"
   ENDIF
   RETURN "F"

PROCEDURE WriteLine( nReport, cText )
   FWrite( nReport, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
