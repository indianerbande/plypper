PROCEDURE Main()
   LOCAL oLadung := Gepaeck(), oFracht := Fracht(), nFrei := 15

   oLadung:nGewicht := 4
   oLadung:Abziehen(@nFrei)
   ? "Frei: " + LTrim(Str(nFrei))

   oFracht:nFrachtgewicht := 7
   oFracht:Reserve(@nFrei)
   ? "Frei nach Fracht: " + LTrim(Str(nFrei))
   ? "Frachtart: " + oFracht:Frachtart()
RETURN

STATIC FUNCTION Gepaeck()
   STATIC hKlasse
   IF hKlasse == NIL
      ChyClassDef("Gepaeck")
      ChyInstName("nGewicht")
      ChyInstName("cEtikett")
      ChyMethod("Abziehen", {|self, nRest| PlatzAbziehen(self:nGewicht, @nRest)})
      ChyMethod("Etikett", {|self| self:cEtikett})
      ChyMethod("Kategorie", {|self| "Transportgut"})
      hKlasse := NewClassDef("Gepaeck")
   ENDIF
RETURN NewObject(hKlasse)

STATIC FUNCTION Fracht()
   STATIC hKlasse
   IF hKlasse == NIL
      ChyClassDef("Fracht")
      ChyInherit(Gepaeck())
      ChyRenameInst("nGewicht", "nFrachtgewicht")
      ChyRenameMeth("Kategorie", "Frachtart")
      ChyDeleteMeth("Abziehen")
      ChyDeleteInst("cEtikett")
      ChyDeleteMeth("Etikett")
      ChyMethod("Reserve", {|self, nRest| PlatzAbziehen(self:nFrachtgewicht, @nRest)})
      hKlasse := NewClassDef("Fracht")
   ENDIF
RETURN NewObject(hKlasse)

STATIC FUNCTION PlatzAbziehen(nGewicht, nRest)
   nRest -= nGewicht
RETURN nRest
