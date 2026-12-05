# Case 223 · EXTEND.LIB · Directories and drives

[Deutsch](README.de.md) · [CA-Clipper library coverage](../../../docs/referenz/ca-clipper.md)

The test exercises mixed-case and nested DOS paths, working directory changes, `CurDir()`, directory error codes and drive queries. `DiskSpace()` reports exactly 1,457,664 free bytes for the generated FAT12 image. The original uses the low byte of the drive number and reports `BASE/2018` for an invalid or unreadable drive. `IsDisk()` checks whether the drive exists. It can return true for a drive without media.

Set `PLYPPER_LIBRARY_PROFILE=extend` to select the original CA-Clipper `EXTEND.LIB` behavior for `DirChange()`, `DirRemove()` and `DiskChange()`. With the profile unset, those three names use the Clipper Tools conventions. The remaining functions are available directly.

`DiskChange()` switches drives using the host's drive letters. On hosts without drive letters, `DiskName()` returns an empty string. `PLYPPER_FAT_A` and equivalent mappings for other letters allow `IsDisk()` and `DiskSpace()` to query FAT images. The comparison verifies working directory changes on the test host. Switching between actual Windows drives remains untested in Plypper.

`python3 referenz/programm.py fall223` compares against the recorded results. Add `--dos` to repeat the comparison against the original.
