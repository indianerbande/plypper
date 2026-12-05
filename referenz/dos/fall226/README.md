# Case 226 · CLIPPER.LIB · Relations and target work areas

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test creates one unindexed and one indexed child relation. `DbRelation()` returns the stored expression. `DbRSelect()` returns the target work area number. The test checks additive relations, calls through an alias, closing a child area, clearing relations, and the spelling of the stored expression with and without spaces.

`python3 referenz/programm.py fall226` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
