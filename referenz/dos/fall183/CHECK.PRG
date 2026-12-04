PROCEDURE Main()
MEMVAR MenuFrame, M_P, M_M, M_MA, M_MF, M_HELPAV, M_CLOSING, RDISP, CDISP
MEMVAR DN_BCKGND, DN_WINTEX, DN_WINBRD, DN_WINTIT, DN_BARTEX, DN_BARSEL
MEMVAR DN_MENBRD, DN_MENTEX, DN_MENSEL, DN_MSGTEX, DN_FUNNUM, DN_FUNSEL, DN_FUNTEX
LOCAL out := FCreate("RESULT.TXT")
PRIVATE MenuFrame := FCreate("MENU.BIN")
PRIVATE DN_BCKGND := "W/N", DN_WINTEX := "W/B", DN_WINBRD := "G+/B", DN_WINTIT := "W+/B"
PRIVATE DN_BARTEX := "W/B", DN_BARSEL := "N/W", DN_MENBRD := "W/B", DN_MENTEX := "W/B"
PRIVATE DN_MENSEL := "N/W", DN_MSGTEX := "W/B", DN_FUNNUM := "G+/B", DN_FUNSEL := "N/W", DN_FUNTEX := "W/B"
SAVE TO DEFCVGA ALL LIKE DN_*
InitColors("CVGA")
FWrite(out, GetVers()+Chr(13)+Chr(10))
OpenWin("LOGO",11,13,9,50)
@ RDISP+1,CDISP+1 SAY "Fax/Telex"
FWrite(MenuFrame,SaveScreen(0,0,24,79))
FTSMLOAD()
FWrite(out, LTrim(Str(M_P[6]))+"|"+M_M[2,1]+"|"+M_MA[1,1]+"|"+M_MF[1,2]+Chr(13)+Chr(10))
FuncLine("5")
Keyboard Chr(13)+Chr(13)
ShowMenu("")
FWrite(out, IIf(M_CLOSING,"closed","open")+"|"+IIf(M_HELPAV,"help","idle")+Chr(13)+Chr(10))
FWrite(MenuFrame,SaveScreen(0,0,24,79))
CloseWin("LOGO")
FWrite(MenuFrame,SaveScreen(0,0,24,79))
FClose(MenuFrame)
FClose(out)
ErrorLevel(7)
RETURN

PROCEDURE FTS11()
MEMVAR MenuFrame
FWrite(MenuFrame,SaveScreen(0,0,24,79))
MenuQuit()
RETURN

FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
