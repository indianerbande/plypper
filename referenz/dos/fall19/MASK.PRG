PROCEDURE Main
   LOCAL GetList := {}, cMode := "N", cOptional := "A", cEnd := "0"
   LOCAL cTrace := "", nOut := FCreate( "RESULT.TXT" )
   SET CONFIRM ON
   SET ESCAPE ON
   CLS
   @ 1, 1 SAY "Edit" GET cMode PICTURE "@!"
   @ 2, 1 SAY "Data" GET cOptional WHEN Gate( cMode, @cTrace )
   @ 3, 1 SAY "Done" GET cEnd
   READ SAVE
   Record( nOut, "first", cMode, cOptional, cEnd, cTrace, Len( GetList ) )
   cTrace := ""
   READ
   Record( nOut, "second", cMode, cOptional, cEnd, cTrace, Len( GetList ) )
   FClose( nOut )
   RETURN

FUNCTION Gate( cMode, cTrace )
   cTrace := cTrace + cMode
   RETURN cMode == "Y"

PROCEDURE Record( nOut, cStage, cMode, cOptional, cEnd, cTrace, nGets )
   LOCAL cLine
   cLine := cStage + "=" + cMode + "/" + cOptional + "/" + cEnd + "/" + cTrace
   cLine := cLine + "/" + LTrim( Str( nGets ) ) + "/" + IIF( Updated(), "Y", "N" )
   cLine := cLine + "/" + LTrim( Str( LastKey() ) )
   FWrite( nOut, cLine + Chr( 13 ) + Chr( 10 ) )
   RETURN
