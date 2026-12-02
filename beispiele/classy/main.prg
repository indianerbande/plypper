PROCEDURE Main()
   LOCAL oNormal := Zaehler():New(10)
   LOCAL oSchnell := Schnellzaehler():New(20)
   LOCAL oLeer := Zaehler():BasicNew()
   LOCAL nKopie := 0

   ? "Normal: " + LTrim(Str(oNormal:Schritt(3)))
   ? "Schnell: " + LTrim(Str(oSchnell:Perform("schritt", 3)))
   ? "Normal bleibt: " + LTrim(Str(oNormal:nStand))
   ? "Schnell ist Zaehler:", oSchnell:IsKindOf(Zaehler())
   ? "Ohne Init: " + ValType(oLeer:nStand)
   oSchnell:Kopiere(@nKopie)
   ? "Per Referenz: " + LTrim(Str(nKopie))
RETURN
