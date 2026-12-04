PROCEDURE Main()
LOCAL out := FCreate("RESULT.TXT"), frames := FCreate("PRINT.BIN")
LOCAL original, before, lastRow, lastCol, printed
MEMVAR P_PRINTFILE, W_NR, W_WINDOW, RDISP, CDISP, PGNUM, PGLENG, LNCOUNT
MEMVAR P_TOP, P_SINGLE, P_LEFT, P_RIGHT
PUBLIC P_PRINTFILE := "DEVICES"
WinBorderColor("W/B")
WinTextColor("N/W")
WinTitleColor("G+/B")
EditBorderColor("W/B")
EditTitleColor("G+/B")
EditTextColor("W/B")
EditSelColor("N/W")
FuncNumColor("W/B")
FuncSelColor("N/W")
FuncNonSelColor("W/B")
SayInfoColor("W/B")
SayDataColor("W/B")
GetSelColor("N/W")
GetNonSelColor("W/B")
MsgLineColor("N/W")
SetColor("W/N")
CLS
Set(32,.F.)
SET DATE TO BRITISH
SET CENTURY OFF
Emit(out,"set date",SetDate(SToD("19960229")))
OpenWin("MAIN",1,1,18,55)
before := SaveScreen(0,0,24,79)
CreatePrinters()
DbCreate("WORK",{{"DATA","C",8,0}})
USE WORK ALIAS DATA
original := Select()
SetPrc(0,0)
printed := StartPrint(8,3,"Printing fax history",.T.,.F.)
Emit(out,"started",printed)
Emit(out,"area",Select()==original)
Emit(out,"printer area",Select("PRINT"))
Emit(out,"depth",W_NR)
Emit(out,"window",W_WINDOW)
Emit(out,"device",Set(20))
Emit(out,"page length",PGLENG)
Emit(out,"top line",P_TOP)
Emit(out,"single sheet",P_SINGLE)
Emit(out,"page number",PGNUM)
Emit(out,"line count",LNCOUNT)
IF printed
   FWrite(frames,SaveScreen(0,0,24,79))
   lastRow := PRow()
   lastCol := PCol()
   SetPrint("17CPI")
   Emit(out,"pitch cursor",LTrim(Str(PRow()-lastRow))+"|"+LTrim(Str(PCol()-lastCol)))
   SetPrint("BOLD")
   S_Header("Fax History",80,.F.)
   @ PRow()+1,0 SAY "Record one"
   SetPrint("NOBOLD")
   SetPrint("20CPI")
   EJECT
   S_Header("Fax History",80)
   @ PRow()+1,0 SAY "Record two"
   Emit(out,"pages",PGNUM)
   Emit(out,"last page lines",LNCOUNT)
   Emit(out,"finished",EndPrint())
   Emit(out,"screen after print",before==SaveScreen(0,0,24,79))
   Emit(out,"window after print",W_WINDOW)
   Emit(out,"depth after print",W_NR)
   Emit(out,"device after print",Set(20))
   SET PRINTER TO
   Emit(out,"position after redirect",LTrim(Str(PRow()))+"|"+LTrim(Str(PCol())))
ENDIF

Keyboard Chr(27)
Emit(out,"cancel selection",StartPrint(8,3,"Cancelled",.F.,.F.))
Emit(out,"area after cancel",Select()==original)
Emit(out,"depth after cancel",W_NR)
Emit(out,"device after cancel",Set(20))
Emit(out,"other file after cancel",File("CHOICE.PRN"))

Keyboard Chr(24)+Chr(13)
printed := StartPrint(8,3,"Printing alternate",.F.,.F.)
Emit(out,"selected second",printed)
Emit(out,"chosen length",PGLENG)
IF printed
   @ 0,0 SAY "Other printer"
   Emit(out,"finished second",EndPrint())
   SET PRINTER TO
ENDIF
FClose(out)
FClose(frames)
ErrorLevel(7)
RETURN

STATIC PROCEDURE CreatePrinters()
LOCAL fields := {{"PAGE_LEN","N",3,0},{"TOP_LINE","N",3,0},{"SINGLE","L",1,0},{"DEFAULT","L",1,0}}
LOCAL names := {"NAME","FORMNAME","INITIAL","RESET","COND_ON","COND_OFF","UL_ON","UL_OFF", ;
                "LARGE_ON","LARGE_OFF","BOLD_ON","BOLD_OFF","NLQ","CPI_10","CPI_12","CPI_15", ;
                "DEVICE","INCH","MARGLEFT","MARGRIGHT"}
LOCAL i
FIELD NAME, FORMNAME, INITIAL, RESET, COND_ON, BOLD_ON, BOLD_OFF, NLQ, CPI_10, CPI_12
FIELD DEVICE, INCH, MARGLEFT, MARGRIGHT, PAGE_LEN, TOP_LINE, SINGLE, DEFAULT
FOR i := 1 TO Len(names)
   AAdd(fields,{names[i],"C",30,0})
NEXT
DbCreate("DEVICES",fields)
USE DEVICES EXCLUSIVE
APPEND BLANK
REPLACE NAME WITH "Other", FORMNAME WITH "Other", DEVICE WITH "CHOICE.PRN", ;
        PAGE_LEN WITH 51, TOP_LINE WITH 1, SINGLE WITH .F., DEFAULT WITH .F.
APPEND BLANK
REPLACE NAME WITH "Default", FORMNAME WITH "History", DEVICE WITH "OUTPUT.PRN", ;
        PAGE_LEN WITH 66, TOP_LINE WITH 2, SINGLE WITH .F., DEFAULT WITH .T., ;
        RESET WITH 'Chr(27)+"R"', INITIAL WITH 'Chr(27)+"I"', INCH WITH 'Chr(27)+"V"', ;
        MARGLEFT WITH 'Chr(27)+"L"', MARGRIGHT WITH 'Chr(27)+"M"', NLQ WITH 'Chr(27)+"Q"', ;
        CPI_10 WITH 'Chr(27)+"A"', CPI_12 WITH 'Chr(27)+"B"', COND_ON WITH 'Chr(15)', ;
        BOLD_ON WITH 'Chr(27)+"E"', BOLD_OFF WITH 'Chr(27)+"F"'
INDEX ON IIf(DEFAULT,"A","B") TO DEVICES
USE
RETURN

STATIC PROCEDURE Emit(out,label,value)
LOCAL s := "", t := ValType(value)
DO CASE
CASE t == "C"
   s := value
CASE t == "N"
   s := AllTrim(Str(value))
CASE t == "L"
   s := IIf(value,"T","F")
ENDCASE
FWrite(out,label+"="+t+":"+s+Chr(13)+Chr(10))
RETURN

FUNCTION SVFunc()
RETURN NIL
FUNCTION SVAlias()
RETURN NIL
