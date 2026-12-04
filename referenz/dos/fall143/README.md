# Case 143 · FAT volume labels and sector checksums

[Deutsch](README.de.md)

The runner creates a blank 1.44 MiB FAT12 image separately for DOS and Plypper. The case creates, replaces, finds and removes a label. It compares all 46 result lines and the final label bytes in the boot sector and root directory, including the volume attribute. The image contains distinctive test bytes in unallocated sectors so a checksum over a different range fails the test.

On this DOSBox-X diskette, CT53 writes the requested label and returns `.F.`. `ERRORCODE(.T.)` then returns 6. `CSETSAFETY(.T.)` still allows replacement. Use `FILESEEK("A:\*.*", 8)` to read back the name. For example, the short label `HELLO` is returned as `"HELLO   ."`. A wildcard request preserves the existing label. `VOLUME("A:")` removes it.

`DISKCHECK("A", n)` sums alternating little-endian 16-bit words in the first `n` sectors, with a separate 16-bit accumulator for each half of the result. The maximum accepted count is the size of the data area in sectors (2,847 here). Zero or an omitted count selects that maximum. The sector range starts at the boot sector. Both the last valid count and the next sector are checked against DOS. `DISKSPEED("A")` returns 0 on the reference image. A physical XT-relative drive-speed measurement is outside the image profile.

### Using a local image

Set `PLYPPER_FAT_A` to an absolute path to map image drive A for the Tools functions. Other drive letters use the corresponding variable, for example `PLYPPER_FAT_B`. Pass the mapped letter to `VOLUME()`, `DISKCHECK()`, the drive queries and label searches. Plypper accepts regular, unpartitioned FAT12 and FAT16 images with a fixed root directory. A writable image stores label changes on disk. A read-only or invalid image retains its contents. Ordinary host directories have no FAT label. This mapping serves Tools volume metadata and sector checksums. PRG files, DBFs and ordinary file I/O continue to use host paths.

```sh
python3 referenz/programm.py fall143
python3 referenz/programm.py --dos fall143
```

[Tools 3 reference](../../../docs/referenz/clipper-tools.md)
