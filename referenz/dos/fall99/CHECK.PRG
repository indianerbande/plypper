#command ADD SC FIELDS <first> [, <extra>] => ChyInstName(#<first>)[; ChyInstName(#<extra>)]
#command INHERIT SC <parent> => ChyInherit(<parent>()); #define SC_PARENT #<parent>
#command FINISH SC TEST [<*note*>] => FClose(h); ErrorLevel(7)

PROCEDURE Main()
   LOCAL h := FCreate("RESULT.TXT"), first := ParentSc(), second := ParentSc(), child := ChildSc()
   LOCAL n := 4, change, copied, renamed, removed, block
   ErrorBlock({|err| Break(err)})
   WriteLine(h, "initial", ValType(first:locked))
   first:Init(10)
   WriteLine(h, "inside-write", Number(first:locked))
   WriteLine(h, "second", ValType(second:locked))
   change := (first:locked := 25)
   WriteLine(h, "readonly-assignment", change)
   WriteLine(h, "readonly-value", Number(first:locked))
   WriteLine(h, "protected-get", first:guarded)
   change := (first:guarded := 25)
   WriteLine(h, "protected-assignment", change)
   WriteLine(h, "protected-value", Number(first:ReadGuard()))
   second:Init(20)
   WriteLine(h, "protected-peer", Number(first:ReadOther(second)))
   WriteLine(h, "protected-parent-to-child", first:ReadOther(child))
   WriteLine(h, "protected-child-to-parent", child:ReadOther(first))
   WriteLine(h, "own-methods", first:OwnMethods())
   WriteLine(h, "peer-methods", first:PeerMethods(second))
   WriteLine(h, "inherited-own-methods", child:OwnMethods())
   WriteLine(h, "class-name", child:ClassName())
   WriteLine(h, "class-handle", Number(first:ClassH()) + "/" + Number(child:ClassH()))
   WriteLine(h, "via-super", Number(child:Init(7):locked))
   WriteLine(h, "cached-super", Number(child:Init(8):locked))
   first:Bump(@n)
   WriteLine(h, "reference", Number(n))
   WriteLine(h, "multiple-arguments", Number(first:Sum(1, 2, 3)))
   first:third := 31
   WriteLine(h, "repeated-field", Number(first:third))
   WriteLine(h, "protected-unrelated", OtherSc():Read(first))
   SuperBlock("ParentSc", "INIT", @block)
   WriteLine(h, "superblock-reference", ValType(block))
   WriteLine(h, "superblock-protected", Eval(SuperBlock("parentsc", "guard"), child))
   WriteLine(h, "superblock-private", Eval(SuperBlock("ParentSc", "SECRET"), child))
   WriteLine(h, "superblock-missing-message", ValType(SuperBlock("ParentSc", "UNKNOWN", @block)))
   WriteLine(h, "superblock-missing-class", ValType(SuperBlock("Unknown", "INIT", @block)))
   WriteLine(h, "superblock-no-fallback", ValType(SuperBlock("Unknown", "INIT")))
   WriteLine(h, "superblock-value-fallback", SuperBlock("Unknown", "INIT", "fallback"))
   WriteLine(h, "superblock-preserved-reference", ValType(block))
   first:first := {{1}}
   copied := OClone(first)
   copied:third := 32
   copied:first[1,1] := 5
   WriteLine(h, "cloned-slot", Number(first:third) + "/" + Number(copied:third))
   WriteLine(h, "shared-array", Number(first:first[1,1]))
   renamed := RenameSc()
   renamed:renamed := 17
   WriteLine(h, "renamed-field", Number(renamed:renamed))
   WriteLine(h, "renamed-method", Number(renamed:RenamedSum(2, 3, 4)))
   removed := DeletedSc()
   WriteLine(h, "removed-field", MissingMessage({|| removed:third}))
   WriteLine(h, "removed-method", MissingMessage({|| removed:Bump(@n)}))
   WriteLine(h, "inheritance-precedence", Number(CombinedSc():Priority()))
   WriteLine(h, "direct-chydone", MissingMessage({|| ChyDone()}))
   FINISH SC TEST all output has been written
RETURN

STATIC PROCEDURE WriteLine(h, label, value)
   FWrite(h, label + "=" + value + Chr(13) + Chr(10))
RETURN

STATIC FUNCTION Number(value)
RETURN LTrim(Str(value, 5))

STATIC FUNCTION MissingMessage(block)
   LOCAL err, result := "present"
   BEGIN SEQUENCE
      Eval(block)
   RECOVER USING err
      result := Number(err:subCode) + "/" + Upper(err:operation)
   END SEQUENCE
RETURN result

STATIC FUNCTION ParentSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("ParentSc")
      ChyVarType("R")
      ChyInstName("LOCKED")
      ChyVarType("P")
      ChyInstName("GUARDED")
      ChyVarType("E")
      ADD SC FIELDS FIRST, SECOND, THIRD
      ChyMethod("INIT", {|self, x| ParentInit(self, x)})
      ChyMethod("READGUARD", {|self| self:guarded})
      ChyMethod("READOTHER", {|self, peer| peer:guarded})
      ChyMethod("BUMP", {|self, x| Bump(@x)})
      ChyMethod("SUM", {|self, a, b, c| a + b + c})
      ChyMethod("PRIORITY", {|self| 1})
      ChyMethod("OWNMETHODS", {|self| self:Guard() + "/" + self:Secret()})
      ChyMethod("PEERMETHODS", {|self, peer| peer:Guard() + "/" + peer:Secret()})
      ChyMessType("P")
      ChyMethod("GUARD", {|self| "guard"})
      ChyMessType("R")
      ChyMethod("SECRET", {|self| "secret"})
      definition := NewClassDef("ParentSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION ParentInit(self, value)
   self:locked := value
   self:guarded := value + 1
RETURN self

STATIC FUNCTION Bump(value)
   value := value + 1
RETURN NIL

STATIC FUNCTION ChildSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("ChildSc")
      INHERIT SC ParentSc
      ChyMethod("INIT", {|self, x| ChildInit(self, x)})
      definition := NewClassDef("ChildSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION ChildInit(self, value)
   STATIC parentInit
   IF parentInit == NIL
      parentInit := SuperBlock(SC_PARENT, "INIT", @parentInit)
   ENDIF
RETURN Eval(parentInit, self, value + 1)


STATIC FUNCTION OtherSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("OtherSc")
      ChyInstName("DUMMY")
      ChyMethod("READ", {|self, peer| peer:guarded})
      ChyMethod("PRIORITY", {|self| 2})
      definition := NewClassDef("OtherSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION CombinedSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("CombinedSc")
      ChyInherit(ParentSc())
      ChyInherit(OtherSc())
      definition := NewClassDef("CombinedSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION RenameSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("RenameSc")
      ChyInherit(ParentSc())
      ChyRenameInst("SECOND", "RENAMED")
      ChyRenameMeth("SUM", "RENAMEDSUM")
      definition := NewClassDef("RenameSc")
   ENDIF
RETURN NewObject(definition)

STATIC FUNCTION DeletedSc()
   STATIC definition
   IF definition == NIL
      ChyClassDef("DeletedSc")
      ChyInherit(ParentSc())
      ChyDeleteInst("THIRD")
      ChyDeleteMeth("BUMP")
      definition := NewClassDef("DeletedSc")
   ENDIF
RETURN NewObject(definition)
