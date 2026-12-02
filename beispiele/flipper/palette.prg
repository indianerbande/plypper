PROCEDURE Main()
   LOCAL nFarbe

   FLIP_INIT()
   GRAPHMODE(4)
   FSCREEN()
   SET_VGAPAL(3, 0, 50, 63)
   PAT_EDFILL(2, {170, 85, 170, 85, 170, 85, 170, 85}, 3, 1)
   PAT_SETFIL(2)
   FBOX(40, 30, 240, 150, 15)
   FPSET(48, 36, 12)
   nFarbe := FPOINT(48, 36)

   DO WHILE .T.
      IF KEY_PRESS() == 2 .AND. KP_ASCII() == 27
         EXIT
      ENDIF
   ENDDO
   TEXTMODE()
   ? "Farbindex: " + LTrim(Str(nFarbe))
RETURN
