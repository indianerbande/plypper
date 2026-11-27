PROCEDURE Main
   LOCAL nOut := FCreate( "RESULT.TXT" ), n := 2, nA := 0, nB := 0, nResult
   LOCAL aData := { 10, 20 }, nPos := 0, nSum := 0
   nResult := n++
   Line( nOut, "post=" + Num( nResult ) + "/" + Num( n ) )
   nResult := ++n
   Line( nOut, "pre=" + Num( nResult ) + "/" + Num( n ) )
   n--
   Line( nOut, "decrement=" + Num( n ) )
   nResult := n += 5
   Line( nOut, "compound=" + Num( nResult ) + "/" + Num( n ) )
   nResult := nA := nB := 9
   Line( nOut, "chain=" + Num( nResult ) + "/" + Num( nA ) + "/" + Num( nB ) )
   nResult := ( aData[ Step( @nPos ) ] += 4 )
   Line( nOut, "subscript=" + Num( nResult ) + "/" + Num( nPos ) + "/" + Num( aData[1] ) + "/" + Num( aData[2] ) )
   aData := { 10, 20, 30, 40 }
   nPos := 0
   nResult := aData[ Step( @nPos ) ] += nPos * 10
   Line( nOut, "compound order=" + Num( nResult ) + "/" + Num( nPos ) + "/" + Num( aData[1] ) + "/" + Num( aData[2] ) )
   nPos := 0
   nResult := aData[ Step( @nPos ) ] := nPos * 10
   Line( nOut, "assign order=" + Num( nResult ) + "/" + Num( nPos ) + "/" + Num( aData[1] ) )
   nPos := 0
   nResult := aData[ Step( @nPos ) ]++
   Line( nOut, "post index=" + Num( nResult ) + "/" + Num( nPos ) + "/" + Num( aData[1] ) + "/" + Num( aData[2] ) )
   nPos := 0
   nResult := ++aData[ Step( @nPos ) ]
   Line( nOut, "pre index=" + Num( nResult ) + "/" + Num( nPos ) + "/" + Num( aData[1] ) + "/" + Num( aData[2] ) )
   aData[2] *= 2
   Line( nOut, "array statement=" + Num( aData[2] ) )
   nResult := Eval( {|x| nSum += x, nSum + 1 }, 3 )
   Line( nOut, "block=" + Num( nResult ) + "/" + Num( nSum ) )
   AEval( aData, {|x| nSum += x, NIL } )
   Line( nOut, "array block=" + Num( nSum ) )
   nResult := ( nA -= 2, nB += 3, nA + nB )
   Line( nOut, "list=" + Num( nResult ) )
   DbCreate( "DATA.DBF", { { "VAL", "N", 4, 0 } } )
   USE DATA
   APPEND BLANK
   FIELD->VAL := 3
   FIELD->VAL += 5
   Line( nOut, "field=" + Num( FIELD->VAL ) )
   USE
   FClose( nOut )
   ErrorLevel( 7 )
   RETURN

FUNCTION Step( n )
   n := n + 1
   RETURN n

FUNCTION Num( n )
   RETURN LTrim( Str( n ) )

PROCEDURE Line( nOut, cText )
   FWrite( nOut, cText + Chr( 13 ) + Chr( 10 ) )
   RETURN
