PROCEDURE Main()
   FIELD NR, PREIS
   LOCAL aStruktur := {{"NR", "N", 4, 0}, {"NAME", "C", 16, 0}, ;
                       {"PREIS", "N", 8, 2}}
   SET DECIMALS TO 2

   DbCreate("ARTIKEL", aStruktur)
   USE ARTIKEL EXCLUSIVE NEW
   APPEND BLANK
   REPLACE NR WITH 20, NAME WITH "Joystick", PREIS WITH 19.90
   APPEND BLANK
   REPLACE NR WITH 10, NAME WITH "Diskette", PREIS WITH 2.50

   INDEX ON NR TO ARTNR
   SEEK 10
   IF Found()
      ? AllTrim(ARTIKEL->NAME) + " " + LTrim(Str(ARTIKEL->PREIS, 8, 2))
   ENDIF
   COPY TO ANGEBOT FIELDS NR, NAME, PREIS FOR PREIS < 10
   CLOSE DATABASES

   USE ANGEBOT
   ? "Exportierte Artikel: " + LTrim(Str(LastRec()))
   CLOSE DATABASES
RETURN
