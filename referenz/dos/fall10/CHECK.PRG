PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), dJan, dFeb, dEmpty
   SET DATE AMERICAN
   SET EPOCH TO 1950
   SET CENTURY OFF
   dJan := CToD( "01/31/00" )
   dFeb := CToD( "02/29/00" )
   dEmpty := CToD( "02/29/01" )
   Line( nOut, "default=" + DToC( dJan ) + "/" + DToS( dFeb ) )
   Line( nOut, "empty=[" + DToC( dEmpty ) + "]/[" + DToS( dEmpty ) + "]/" + ValType( dEmpty ) )
   Line( nOut, "epoch=" + DToS( CToD( "01/01/49" ) ) + "/" + DToS( CToD( "01/01/50" ) ) )
   Line( nOut, "math=" + DToS( dJan + 1 ) + "/" + DToS( dFeb - 1 ) + "/" + Num( dFeb - dJan ) )
   Line( nOut, "parts=" + Num( Day( dFeb ) ) + "/" + Num( Month( dFeb ) ) + "/" + Num( Year( dFeb ) ) + "/" + Num( DoW( dFeb ) ) )
   Line( nOut, "names=" + CMonth( dFeb ) + "/" + CDoW( dFeb ) )
   IF dFeb > dJan .AND. Empty( dEmpty )
      Line( nOut, "order=Y" )
   ENDIF
   SET CENTURY ON
   SET DATE TO GERMAN
   Line( nOut, "german=" + DToC( dFeb ) + "/" + DToS( CToD( "29.02.2000" ) ) )
   SET DATE FORMAT TO "yyyy-mm-dd"
   Line( nOut, "format=" + DToC( dFeb ) + "/" + DToS( CToD( "1996-02-29" ) ) )
   SET DATE AMERICAN
   Line( nOut, "addmonth=" + DToS( AddMonth( dJan, 1 ) ) + "/" + DToS( AddMonth( dJan, -1 ) ) )
   Line( nOut, "month=" + DToS( BoM( dFeb ) ) + "/" + DToS( EoM( dFeb ) ) + "/" + Num( LastDayOM( dFeb ) ) )
   Line( nOut, "quarter=" + DToS( BoQ( dFeb ) ) + "/" + DToS( EoQ( dFeb ) ) + "/" + Num( Quarter( dFeb ) ) )
   Line( nOut, "year=" + DToS( BoY( dFeb ) ) + "/" + DToS( EoY( dFeb ) ) + "/" + Num( DoY( dFeb ) ) )
   Line( nOut, "leap=" + IIF( IsLeap( dFeb ), "Y", "N" ) + "/" + IIF( IsLeap( CToD( "02/28/1900" ) ), "Y", "N" ) )
   Line( nOut, "week=" + Num( Week( dFeb ) ) + "/" + Num( WoM( dFeb ) ) + "/" + Num( Week( CToD( "01/01/2000" ) ) ) )
   Line( nOut, "month boundary=" + Num( WoM( CToD( "10/01/2000" ) ) ) + "/" + Num( WoM( CToD( "10/08/2000" ) ) ) )
   Line( nOut, "empty tools=[" + DToS( BoM( dEmpty ) ) + "]/" + Num( Quarter( dEmpty ) ) )

   DbCreate( "DATES.DBF", { { "CODE", "C", 8, 0 }, { "DUE", "D", 8, 0 } } )
   USE DATES
   APPEND BLANK
   REPLACE CODE WITH "LEAP", DUE WITH dFeb
   APPEND BLANK
   REPLACE CODE WITH "EMPTY", DUE WITH dEmpty
   USE
   USE DATES READONLY
   GO TOP
   Line( nOut, "db=" + ValType( DATES->DUE ) + "/" + DToS( DATES->DUE ) )
   GO BOTTOM
   Line( nOut, "db empty=[" + DToS( FieldGet( 2 ) ) + "]" )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Num( n )
   RETURN LTrim( Str( n ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
