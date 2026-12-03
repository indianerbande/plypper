# Flipper 5.0

[Deutsch](flipper.de.md)

Plypper displays Flipper graphics in the IDE output window. Automated runs can use `--text-panel`. Coordinates begin at the top left at `(0, 0)`. X increases to the right and Y increases downwards. [VGA how-to](../howtos/flipper-vga.md) · [Text panel protocol](../textbildschirm.md#flipper-graphics)

## Initialization and graphics modes

`FLIP_INIT([nNumericBuffer [, nCharacterBuffer]])` returns `4` on first initialization and `-2` on repeated calls. Chart buffers default to 6000 and 1000 bytes. `FREE_BUF()` releases the buffers. `GRAPHMODE(nMode)` selects the next graphics mode and returns its BIOS value. Unknown modes return `-1`.

| Mode | BIOS value | Surface | Colors |
| --- | ---: | --- | ---: |
| 1 | 13 | 320 × 200 | 16 |
| 2 | 14 | 640 × 200 | 16 |
| 3 | 16 | 640 × 350 | 16 |
| 4 | 18 | 640 × 480 | 16 |
| 9 | 15 or 17 | 640 × 350 or 640 × 480 | 2 |

`RET_CARD()` and `RET_DISPLY()` report the logical adapter and display. After `SET_DISPLY(1)`, `GRAPHMODE(1)` selects 320 × 200 four-color CGA. `FCOLOR(background,palette)` selects the visible colors. A VGA adapter initially returns BIOS mode 17 for mode 9, or 15 after selecting an EGA mode.

`FSCREEN()` activates the selected mode with a blank surface and the default palette. Calling it while the surface is active preserves the image. `TEXTMODE()` returns to the text grid. `RET_BIOS()` returns the active graphics mode or `3` in text mode. `GRMAX_X()` and `GRMAX_Y()` return the highest coordinates of the last activated surface.

`SET_PAL(nIndex [, nColor])` manages the chart color mapping. `SET_VGAPAL(nIndex, nRed, nGreen, nBlue)` sets the visible RGB color for a palette index. Each VGA component ranges from 0 to 63. `SET_VGAPAL()` is part of the Macapi compatibility profile.

## Drawing and viewports

| Calls | Behavior |
| --- | --- |
| `FPSET()`, `FPOINT()`, `CLS_SCREEN([nColor])` | Write or read a pixel and clear the active surface. `FPOINT()` returns `-1` outside the active viewport. |
| `FLINE(x1,y1,x2,y2,nColor)`, `PLINE(x,y,nLength,nAngle,nColor)` | Draw a line between two points or in a direction. `PLINE()` uses tenths of a degree, with 900 pointing up. |
| `FBOX()`, `FCIRCLE()`, `FOVAL()`, `FPOLY_LINE()` | Draw boxes, circles, ovals, and polylines. `FPOLY_LINE(x,y,aPoints,nColor)` expects a flat array of alternating relative X and Y coordinates. An active fill pattern closes the shape. |
| `FILLAREA(x,y,nColor,nBoundary [, nPattern])`, `PAINTAREA(x,y,nColor,nBoundary)` | Fill connected pixels from the seed point up to the boundary color. |
| `PAT_SETLIN(nPattern)`, `PAT_SETFIL(nPattern)`, `PAT_EDFILL()` | Select standard patterns 0–10 for lines or fills. Fill pattern 0 draws the outline and pattern 1 fills it with a solid color. Patterns 2–10 accept eight custom row bytes and optional foreground and background colors. |
| `SET_XOR([nMode])`, `PIE_ASPECT([nRatio])` | Read or set XOR drawing and the aspect ratio for `PLINE()`. |
| `VIEW_OPEN()`, `VIEW_SWAP()`, `VIEW_CLOSE()` | Open, switch, and close viewports. Viewport 0 is the full graphics surface. `VIEW_OPEN(x1,y1,x2,y2,nBackground,nSave)` aligns horizontal bounds to bytes. |
| `VIEW_CURR()`, `VIEW_WIDE()`, `VIEW_HIGH()`, `VIEW_XMIN()`, `VIEW_YMIN()`, `IN_VIEW()` | Read the viewport, its size and location, or test an absolute position. |
| `SET_WORLD()`, `WLD_*()`, `ATX()`, `ATY()` | Manage world coordinates per viewport. Coordinate conversion uses type 0 for world coordinates, 1 for chart axes, and 2 for relative screen coordinates from 0 to 100. |

`CAP_MOVE()` reads or sets the current drawing point. `FLINE()` and `FBOX()` accept `-1347` for the current point and `-2415` for relative endpoints. `FDRAW()` processes movement strings such as `BM60,50C7R10D5NL3`. `FCIRCL_ARC()` and `FOVAL_ARC()` draw open arcs. `FCIRC_CLOS()` and `FOVAL_CLOS()` close arcs with a chord. `FPIE()` joins the ends of the arc to its center. Angles use tenths of a degree. `ABS_TO_X()` and `ABS_TO_Y()` convert pixels to world, axis, or relative coordinates.

## Images and charts

`PIC_GET()` copies a rectangular area to memory. `PIC_PUT(x,y,nAction)` places it. Action 1 replaces pixels, 2 inverts the source, and 3–5 combine it with the destination using AND, OR, or XOR. `PIC_FREE()` releases the image. `PCX_HEADER(cFile,aHeader)` reads twelve header fields. `FPCX_PUT(x,y,cAction,cFile)` displays indexed PCX images with up to 16 colors. The actions are P, R, A, O, and X in the same order as `PIC_PUT()`.

`FPIC_CREAT()` and `FPIC_OPEN()` open indexed PIC files of type 1 (packed two-bit CGA), type 3 (four-plane EGA/VGA), and type 9 (single-plane monochrome). `FPIC_GET()` and `FPIC_PUT()` write and read individual pictures. Saving to index 0 chooses the next free slot. `FPIC_DEL()` removes the index. `FPIC_PACK()` compacts a closed file. `RET_FSIZE()`, `RET_PICTYP()`, and `IS_FINDEX()` read capacity, type, and slot occupancy. `PCX_TO_PIC()` and `PIC_TO_PCX()` transfer indexed images between both formats.

`VIDEO_PAGE(nVisible,nWritable)` selects separate logical pages numbered 0–7. `COPY_VPAGE()` copies a page. `INIT_VIDEO()` resets the picture stack. `PUSH_PIC()` and `POP_PIC()` save and restore up to ten rectangles in reverse order.

`INITDATA(nColumns)` configures the buffer, including the X column, and returns `NIL` as observed in the DOS reference. `STORE_DATA()` appends a row and returns its one-based number. `STORE_VAL(nRow,nColumn [, nValue])` reads or changes a value. Column 0 is the X column. `RET_COUNT()`, `RET_MIN()`, `RET_MAX()`, and `RET_TOTAL()` provide buffer statistics. `AUTO_SCALE()` calculates the bounds read by `RET_XLOW()`, `RET_XUP()`, `RET_YLOW()`, and `RET_YUP()`. In the tested DOS build, `RET_MIN()` and `RET_MAX()` returned the column total. Plypper returns the minimum and maximum described in the reference guide.

`PLOT()` supports line, area, bar, stacked bar, and point series. `SET_AREA()` defines the chart bounds as a percentage of the viewport. `BUFF_LIMIT()` selects a range of buffer rows. `SET_GRID()`, `SET_LN_PAT()`, `SET_BARPER()`, and `HISTOGRAM()` control grids, line patterns, and bar widths. `SET_YSIDE()` assigns a series to the left or right Y axis. `SET_XMAN()` and `SET_YMAN()` enable manual scaling. The `MIN`, `MAX`, and `INC` calls set the bounds and step. `G_LABEL()`, `X_LABEL()`, and `Y_LABEL()` set chart and axis titles.

`PIE()` draws a pie chart from the positive values in a column. `PIE_COLORS()`, `PIE_STYLE()`, and `PIE_EXPLOD()` select parallel columns for colors, fill patterns, and offsets. `PIE_ROTATE()` and `PIE_LABEL()` control rotation and label distance.

`REGRESS()` calculates linear regression. `RET_SLOPE()`, `RET_YINTER()`, `RET_R()`, and `RET_COEF()` return the slope, intercept, r, and r². `SCI_NOT()` returns the mantissa and `RET_EXPON()` reads the exponent.

## Graphics fonts

`FONT_OPEN()` loads bitmap (`.@`) and stroke (`.#`) fonts. Loaded fonts use handles starting at 4. Handles 1–3 provide 8×8, 8×14, and 8×16 CP437 cells. `FONT_NEW()` selects a font, `FONT_CURR()` reads the active handle, and `FONT_CLOSE()` removes a loaded font. `FONT_COLOR()`, `FONT_MAGNI()`, `FONT_SPACE()`, `FONT_ROTAT()`, `FONT_ALIGN()`, and `FONT_UNDER()` control color, size, spacing, rotation, alignment, and underlining.

`SAY_TEXT()` writes at pixel coordinates. `SAY_FIXED()` writes on a character grid. `SAY_FMT()` applies formatting changes within a string. `LINE_LEN()` measures text. The built-in fonts use free CP437 bitmaps. [Modern DOS through PC Face](https://github.com/susam/pcface#license) · [font8x8](https://github.com/dhepper/font8x8)

`GET_SAY()` uses the same pixel coordinates. `GET_GET()` edits a graphical text field with PICTURE markers `A`, `!`, `X`, and `9`. `GET_COLOR()` and `GET_CURSOR()` configure colors and the caret. `GET_COL()` and `GET_ROW()` read the current pixel position.

## Input and graphics menus

`KEY_PRESS()` returns 2 for a key, 4 for a pointer action, 8 for a region change, 16 for a timer, and 32 for a menu selection. `KP_ASCII()`, `KP_SCAN()`, `KP_TIME()`, `KP_MSTATE()`, and the coordinate queries read the last event. `REGN_INIT()` and `REGN_SET()` define rectangular mouse regions. `REGN_ON()` and `REGN_OFF()` toggle regions, and `MS_REGION()` returns the current region. `MS_CURSOR()` selects one of nine shapes. `CUR_DEFINE()` customizes shape 9. `TIME_SET()` schedules a timer in BIOS ticks. `TIME_STOP()` and `TIME_START()` pause and resume the timer.

`MENU_OPEN()` creates a menu stack. `MENU_ITEM()` and `BUTTON_ADD()` add text buttons or rectangular hotspots. `MENU_WAKE()` enables selection through `KEY_PRESS()`. `MENU_ONLY()` waits for a selection from that menu and returns its button number. `MENU_SLEEP()` restores a saved background. `KP_MENU()` and `KP_ITEM_NO()` read the last selection. `SCROLL_BAR()` and `SCROLL_HOT()` draw scrollbars and track the pointer.

## Printing

`PRT_AREA()` and `PRT_SCREEN()` write color raster pages to a PostScript file for the host print workflow. The default destination uses the program's name with a `.ps` suffix. Use `SET PRINTER TO "graphic.ps"` to select a destination. `PRT_SCALE()` selects centimeters, inches, or absolute scaling. Sizes and margins use hundredths of the selected unit. `PRT_STAT()` and `RET_PRTDN()` report the file export status and progress. The resulting PostScript document can be printed through the host print system.

## Mouse coordinates, macros and errors

`POS_SIZE()` derives the field width and decimal places from the world scale. Use `POS_SIZE(8,2)` to set them and `POS_SIZE(@width,@decimals)` to read them back. `POS_ATTR()`, `POS_COLOR()` and `POS_ONOFF()` configure the position readout for a mouse region. `POS_REFER(x,y)` sets its origin. `POS_ABS(1)` displays absolute values. `POS_HORZ()` and `POS_VERT()` return the resulting coordinates. In the viewport selected by `REGN_SNAP()`, the right mouse button can snap to geometry or the CAD grid according to `POS_SNAP()`.

`KEY_MACRO("Az")` replaces any pending macro. The next two calls to `KEY_PRESS()` each return 514 (macro plus keyboard), as in DOS. `KP_ASCII()` returns 65 and 122. The panel also accepts tablet events. `TAB_MODE()` selects absolute or relative positioning and `TAB_RESIZE()` sets the active area. [Text panel protocol](../textbildschirm.md#flipper-graphics)

`RET_ERRFUN()` returns the function number for the last recorded error and `RET_ERROR()` returns its code. In the tested DOS build, either query clears the function number. The error code remains available. Read `RET_ERRFUN()` first when both values are needed. `VW_FLOPEN("TEMP.VW")` creates a new scratch file for saved viewports. `VW_FLCLOSE()` moves any live images to memory and removes the file.

## Clipper text in graphics mode

`DRV_SETUP(25,80)` enables a character grid for ordinary `@ … SAY`, `GET` and `READ` operations. `DRV_FONT()` selects a Flipper font and `DRV_SIZE()` changes the grid bounds. `DRV_CURSOR()` sets the cursor color and height. `DRV_SCROLL()` reports scrolls since the last query. Scrolling requires both dimensions in `DRV_SETUP()`. `DRV_WRITE(cImage)` paints a text-mode `SAVESCREEN()` snapshot with its color attributes. `TEXTMODE()` restores the previous grid dimensions. Host tests exercise this Summer ’87 profile with an edited GET field, a saved screen, cursor settings and scrolling.

## CAD, charts and printer drivers

The CAD reference covers object groups, interactive editing and DOS file exchange. The chart reference covers log axes, polynomial fitting and splines. The output reference describes raster pages, PostScript, HP-GL and printer tables. [CAD](flipper-cad.md) · [Charts and analysis](flipper-charts.md) · [Printing and plotting](flipper-output.md)

## Compatibility status

Plypper registers 367 of the 375 Norton Guide calls. One more entry, `ENTER_PNT()`, is a callback into the Clipper program. The seven remaining calls are `BIOS_MODE()`, `COM_SETUP()` and the five `ICOM_*` functions.

DOS cases 125–135 cover CGA and VGA images, CAD files in both directions, input, chart values and printer settings. With the original distribution, run `python3 referenz/flipper_demo.py /path/to/extracted/distribution` to draw and save a box in the unmodified `C_DEMO.PRG`. The same run edits an ordinary Clipper GET field in graphics mode in `G_EXAM28.PRG`. Fonts, outlines and charts can rasterize differently from DOS. Direct serial hardware and vendor-specific BIOS modes are outside the host profile. [DOS reference cases](../../referenz/dos/README.md) · [Demo check](../../referenz/flipper_demo.py) · [Host tests](../../tests/test_flipper.py)
