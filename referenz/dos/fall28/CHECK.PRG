STATIC nCount := 10
STATIC aData := { 2, 4 }

PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), bClosure
   Line( nOut, "initial=" + Num( nCount ) + "/" + Num( aData[2] ) )
   Line( nOut, "read and increment=" + Num( Advance() ) + "/" + Num( nCount ) )
   Line( nOut, "array=" + Num( StoreArray() ) + "/" + Num( aData[2] ) )
   bClosure := Reader()
   Advance()
   Line( nOut, "closure=" + Num( Eval( bClosure ) ) )
   Line( nOut, "shadow=" + Num( Shadow( 90 ) ) + "/" + Num( nCount ) )
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

STATIC FUNCTION Advance
   RETURN ++nCount

FUNCTION StoreArray
   aData[2] := aData[2] + 4
   RETURN aData[2]

FUNCTION Reader
   RETURN {|| nCount }

FUNCTION Shadow( nCount )
   nCount := nCount + 1
   RETURN nCount

FUNCTION Num( nValue )
   RETURN LTrim( Str( nValue ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
