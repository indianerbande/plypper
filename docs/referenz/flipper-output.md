# Flipper 5.0 graphics for printers and plotters

[Deutsch](flipper-output.de.md) · [Flipper reference](flipper.md)

## Vector files

Use `PS_OPEN("FILE")` for PostScript or `HP_OPEN("FILE")` for HP-GL. Call `FSCREEN()` to select the output surface, draw with the normal graphics functions and close the device. `PS_EJECT()` completes a page. An additional drawing after an eject starts the next page. `PS_CLOSE()` also writes a pending last page. `RET_HP()` returns 2 for file output, 1 for a redirected device and 0 for the screen.

```clipper
FLIP_INIT(6000)
SET PRINTER TO "chart.ps"
PS_OPEN("FILE")
FSCREEN()
PS_LNWIDTH(15, 15)
FLINE(10, 20, 30, 40, 15)
PS_EJECT()
PS_CLOSE()
SET PRINTER TO
```

With the default printer target, `FILE` uses the ordinary text GET for the filename in interactive sessions. Enter accepts `PS_TEST.0` or `HP_TEST.0` in the default orientation. Programs can also pass a pathname directly. The original screen and view become active again on close. A standalone PostScript file contains drawing paths for lines, arcs and polygons. Raster operations, patterned fills and bitmap text are represented by horizontal strokes. The PostScript pen prints black and accepts widths in tenths of a point. `PS_ROTATE(90)` selects landscape.

`HP_SETUP()`, `HP_ROTATE()` and `HP_UNITS()` configure the HP-GL coordinate system. Pass an eight-element array to read or change the horizontal and vertical resolution, the two corners of the plotter area and the origin offsets. A NIL element retains its value. `HP_LTPAT()` sets the pattern number and length, `HP_VS()` sets the pen velocity, and `HP_LNWIDTH()` sets the LaserJet pen width in hundredths of a millimeter. `HP_OPEN("LJIII_FILE")` wraps HP-GL in LaserJet mode switches. `PLOTTER`, `LPT1` and `LJIII` spool to a local file with the program name and the suffix `.hpgl`. Pen selection and movement can be checked in that file. `HPGL_SEND()` writes additional HP-GL to the current file, and `LJ3_EJECT()` emits the LaserJet page transition. Physical serial-port handshaking and parallel-port status require DOS hardware. The older `LINE_WIDTH()` keeps its own width table.

## Raster printing

`PRT_AREA()` and `PRT_SCREEN()` write PostScript raster output. Without a driver selection or print options they retain the screen palette. To select a historical printer profile, place your `PRX_TBL.BIN` in the current directory. `PRT_LIST()` returns the number of records. A second call with an array fills in the formatted printer IDs and names. Use the ID in the list for `PRT_LOAD(id, destination)`. Success returns that ID. A missing table returns NIL from `PRT_LIST()`, and a missing ID returns zero from `PRT_LOAD()`.

`PRT_HEADER()` fills up to 17 array elements with the device number, name, resolution and options. `PRT_SCALE()` and `PRT_ASPECT()` set print units and proportions. Use `PRT_OPTS()` for orientation, shading, inversion, page eject and reset flags. With eject disabled, successive captures share a page. Each capture has its own graphics state. Use `PRT_COLORS()` for monochrome ink switches, `COLR_TABLE()` for indexed color translation and `SHAD_TABLE()` for eight-row monochrome patterns or PaintJet color triples. `SHAD_TABLE(@index, array)` reads back a pattern. Raster output uses the profile's resolution and generates a PostScript spool file, including for a destination ending in `.PRN`. The output is printable through the host print system. `PRT_CHECK()` reports whether the spool destination is writable. `PRT_ESCAPE(1)` cancels the next raster capture. The model-specific escape streams and electrical interfaces of the original printers are outside the host profile.

## Background print surfaces

`MPRT_OPEN(width, height)` takes hundredths of an inch and returns a swath count. Each swath covers whole printhead passes. Select each with `MPRT_SWATH(index)`, draw the complete scene in logical page coordinates, then call `MPRT_SCRN(100, 100, left, top)`. The driver collects the selected bands and emits one page when it has received them all. `MPRT_CLOSE()` restores the original screen. The host supports up to 16,777,216 logical pixels per page.

The original examples `C_EXAM07.PRG`, `C_EXAM7A.PRG` and `C_EXAM7B.PRG` produced a raster page, a PostScript chart and a LaserJet HP-GL file through their print menus. Ghostscript rendered both PostScript files.

The DOS comparison checks the PostScript and HP-GL endpoints, pen number, rotation, current output route, printer description read from a synthetic table, shading pattern round-trip and swath dimensions. The host tests also cover multipage output, LaserJet wrapping, band assembly and Ghostscript rendering when installed. [Case 133](../../referenz/dos/fall133/README.md) · [Host tests](../../tests/test_flipper_output.py)
