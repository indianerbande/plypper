# Case 187 · DIOCLIP5 · Printer selection and complete print job

[Deutsch](README.de.md)

The probe creates a two-record printer table with the Fax/Telex index on the default flag. It prints two pages on the default printer, cancels an interactive selection with Escape, and runs a job on the second printer. `SetPrint()` supplies initialization, pitch, bold and reset. `S_Header()` runs with and without a title. The header date is set to February 29, 1996 in both runtimes. [Probe](CHECK.PRG) · [Result](erwartet/RESULT.TXT)

The comparison checks return values, the work area, device, page counters, and print position along with 4,000 VGA screen bytes and 199 print bytes. The second print file starts with a form feed and carriage return because output moves to an earlier row after changing the print file. [Screen](erwartet/PRINT.BIN) · [Default printer](erwartet/OUTPUT.PRN) · [Second printer](erwartet/CHOICE.PRN)

A fresh DOS run extracts the original `DIOPRINT.OBJ` from `DIOCLIP5.LIB`. For CA-Clipper 5.3 it translates the 41 older `PRow()` and `PCol()` opcodes in `SetPrint()` and `S_Header()` and updates the affected OMF checksums in the temporary object copy. Blinker links this copy with the original library. The runner checks the object's SHA-256 before translating the known offsets. [Reference code](../dio_print_reference.py) · [Link script](programm.lnk)

```sh
python3 referenz/programm.py fall187
python3 referenz/programm.py --dos fall187
```

The first command compares against the recorded DOS results. Both commands use the local WCL sources to build the Plypper program. A fresh run also requires the original archive and DOS tools. [Setup](../../../docs/referenz/dioclip5.md)
