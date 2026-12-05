# Case 240 · CLIPPER.LIB · Scoped CDX relations

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

`OrdSetRelation()` uses the parent key to seek in the child order and set both CDX scopes. The test visits parent records with two, one and zero related children, and visits EOF. It checks the codeblocks reported by `OrdScope()` and records that clearing the relation leaves those scope blocks attached to the child tag. The test also exercises `SET RELATION … SCOPED`.

Run `python3 referenz/programm.py fall240` against the recording. Add `--dos` to rerun the original.
