PROCEDURE Main()
   LOCAL oKonto := Konto():Init(10)
   LOCAL oBonus := BonusKonto():Init(20)
   LOCAL oKopie

   ? "Konto: " + LTrim(Str(oKonto:Buchen(3)))
   ? "Bonus: " + LTrim(Str(oBonus:Buchen(3)))
   ? "Schreibversuch: " + (oKonto:nStand := 99)
   oKopie := OClone(oKonto)
   oKopie:Buchen(1)
   ? "Original: " + LTrim(Str(oKonto:nStand))
   ? "Kopie: " + LTrim(Str(oKopie:nStand))
RETURN

STATIC FUNCTION Konto()
   STATIC hKlasse
   IF hKlasse == NIL
      ChyClassDef("Konto")
      ChyVarType("R")
      ChyInstName("nStand")
      ChyMethod("Init", {|self, nStart| KontoInit(self, nStart)})
      ChyMethod("Buchen", {|self, nBetrag| KontoBuchen(self, nBetrag)})
      hKlasse := NewClassDef("Konto")
   ENDIF
RETURN NewObject(hKlasse)

STATIC FUNCTION KontoInit(self, nStart)
   self:nStand := nStart
RETURN self

STATIC FUNCTION KontoBuchen(self, nBetrag)
   self:nStand += nBetrag
RETURN self:nStand

STATIC FUNCTION BonusKonto()
   STATIC hKlasse
   IF hKlasse == NIL
      ChyClassDef("BonusKonto")
      ChyInherit(Konto())
      ChyMethod("Buchen", {|self, nBetrag| BonusBuchen(self, nBetrag)})
      hKlasse := NewClassDef("BonusKonto")
   ENDIF
RETURN NewObject(hKlasse)

STATIC FUNCTION BonusBuchen(self, nBetrag)
   STATIC bBasis
   IF bBasis == NIL
      SuperBlock("Konto", "Buchen", @bBasis)
   ENDIF
RETURN Eval(bBasis, self, nBetrag + 1)
