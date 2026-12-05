# Case 229 · CLIPPER.LIB · Explicit RDD registration

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The DOS runner extracts `SDFDYN` and `DELIMDYN` from the local `CLIPPER.LIB` and links those provider objects into the test program. This makes their implementations available for manual registration before either driver has been added to the registry.

The test checks the default driver with `ANNOUNCE RDDSYS`, registration with a lowercase name and trailing space, the `NIL` return, and the exclusion of hidden drivers. It also records the original's behavior when the driver name is empty.

Run `python3 referenz/programm.py fall229` to compare with the recording. Add `--dos` to build and run the original.
