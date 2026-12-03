# Flipper 5.0

[Deutsch](flipper.de.md)

Plypper displays Flipper graphics in the IDE output window. Automated runs can use `--text-panel`. Coordinates begin at the top left at `(0, 0)). X increases to the right and Y increases downwards. [VGA how-to](../howtos/flipper-vga.md) · [Text panel protocol](../textbildschirm.md#flipper-graphics)

## Initialization and graphics modes

`FLIP_INIT([nNumericBuffer [, nCharacterBuffer]])` returns `4` on first initialization and `-2` on repeated calls. Chart buffers default to 6000 and 1000 bytes. `FREE_BUF()` releases the buffers. `GRAPHMODE(nMode)` selects the next graphics mode and returns its BIOS value. Unknown modes return `-1`.

| Mode | BIOS value | Surface | Colors |
| --- | ---: | --- | ---: |
| 1 | 13 | 320 × 200 | 16 |
| 2 | 14 | 640 × 200 | 16 |
| 3 | 16 | 640 × 350 | 16 |
| 4 | 18 | 640 × 480 | 16 |
| 9 | 15 | 640 × 350 | 2 |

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

## Images and charts

`PIC_GET()` copies a rectangular area to memory. `PIC_PUT(x,y,nAction)` places it. Action 1 replaces pixels, 2 inverts the source, and 3–5 combine it with the destination using AND, OR, or XOR. `PIC_FREE()` releases the image. `PCX_HEADER(cFile,aHeader)` reads twelve header fields. `FPCX_PUT(x,y,cAction,cFile)` displays indexed PCX images with up to 16 colors. The actions are P, R, A, O, and X in the same order as `PIC_PUT()`.

`INITDATA(nColumns)` configures the buffer, including the X column, and returns `NIL` as observed in the DOS reference. `STORE_DATA()` appends a row and returns its one-based number. `STORE_VAL(nRow,nColumn [, nValue])` reads or changes a value. Column 0 is the X column. `RET_COUNT()`, `RET_MIN()`, `RET_MAX()`, and `RET_TOTAL()` provide buffer statistics. `AUTO_SCALE()` calculates the bounds read by `RET_XLOW()`, `RET_XUP()`, `RET_YLOW()`, and `RET_YUP()`. In the tested DOS build, `RET_MIN()` and `RET_MAX()` returned the column total. Plypper returns the minimum and maximum described in the reference guide.

`SET_TYPE()`, `SET_COLOR()`, and `PLOT()` support line and point charts with automatic scaling. The host rasterizes the axes and series. Axis labels, bar charts, and pie charts are pending.

## Input and printing

`KEY_PRESS()` returns 2 for keyboard input and 4 for a pointer event. `KP_ASCII()`, `KP_SCAN()`, `KP_ABS_X()`, `KP_ABS_Y()`, and `KP_BUTTON()` read the last event. `MS_RESET()` enables the pointer, centers it, and returns 3. `MS_SETXY()`, `MS_WINDOW()`, `MS_CURR_X()`, `MS_CURR_Y()`, and `MS_BUTTON()` configure or read the pointer position and buttons. `CUR_DEFINE()` takes two arrays of 16 mask rows each. `MS_CURSOR(9)`, `MS_CURON()`, `MS_CUROFF()`, and `MS_HALT()` control the custom cursor. `REGN_INIT(1)` accepts the initialization used by Macapi.

`PRT_AREA()` and `PRT_SCREEN()` write color raster pages to a PostScript file for the host print workflow. The default destination uses the program's name with a `.ps` suffix. Use `SET PRINTER TO "graphic.ps"` to select a destination. `PRT_SCALE()` selects centimeters, inches, or absolute scaling. Sizes and margins use hundredths of the selected unit. `PRT_STAT()` and `RET_PRTDN()` report the file export status and progress. The resulting PostScript document can be printed through the host print system.

## Compatibility status

Case 125 compares modes, selected pixel values, all standard patterns, viewports, image operations, and chart data with DOS. Host tests also cover PCX display, chart rasterization, pointer events, and PostScript files. Circle and oval outlines can differ at individual pixels. Flipper fonts, graphical forms, menus, CAD, PIC files, and the specialized printer, PostScript, and plotter drivers are pending. [DOS case 125](../../referenz/dos/fall125/README.md) · [Host tests](../../tests/test_flipper.py) · [Registered calls](../../plypper/flipper.py)
