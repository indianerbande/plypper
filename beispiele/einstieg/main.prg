PROCEDURE Main()
   LOCAL nAnzahl := 3
   LOCAL nPreis := 12.50
   LOCAL nSumme

   nSumme := Bestellwert(nAnzahl, nPreis)
   ? "Bestellwert:", LTrim(Str(nSumme, 8, 2))
RETURN
