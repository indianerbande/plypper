# Case 80 — System and drives

[Deutsch](README.de.md)

The reference run starts in a mounted directory and creates a FAT12 image. CA-Clipper checks whether the image is writable, switches to its drive, and switches back. Plypper checks the current volume's capacity and writability. The comparison checks value ranges and return values for invalid drive arguments. A separate Windows test verified switching to a temporarily mapped drive and opening a file via a relative path.

On Windows, `DISKREADY()` and `DISKREADYW()` query the volume through Windows. On Unix, calls with no drive argument refer to the file system of the working directory. `DISKNAME()` returns an empty string there. On Windows in BIOS mode, `DISKREADY()` and `DISKREADYW()` query the device metadata for recognized floppy drives. This is also the default mode for A and B unless the drive is recognized as a hard disk or network drive. `DISKSTAT()` returns the shared status of the latest BIOS readiness check. DOS-mode queries leave that status unchanged in the verified profile. On Unix, `VOLSERIAL()` returns 0 for an accessible volume without a DOS serial number.

On Windows, `FLOPPYTYPE()` identifies the supported floppy drive type. `DISKTYPE()` describes the inserted medium. Tests simulate the Windows driver responses for a 1.44 MB drive with a 720 KB disk and for a write-protected disk. The FAT12 image in DOSBox-X exercises the original driver.

`NUMDISKF()` and `NUMDISKH()` count devices the host reports as floppy drives or physical disks, respectively. The DOSBox-X reference reports −128 for `NUMDISKH()` even with a BIOS hard disk image. The comparison therefore checks the return type. The Windows test also checked the counts against WMI. The counting paths for Linux and macOS were untested on those platforms in this comparison.

`OSVER()` returns the host's major and minor version in Clipper format. `NUMFILES()` and `FILESMAX()` report the handle limit. `FILESFREE()` estimates the remaining capacity from handles managed by Plypper. `SSETBREAK()` and `SSETVERIFY()` manage the flags per runtime. The host retains its own interrupt and write verification settings.

    python referenz/programm.py --dos fall80
