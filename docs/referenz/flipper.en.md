# Flipper 5.0

[Deutsch](flipper.md)

Plypper implements a VGA profile of the ProWorks Flipper Graphics Library. Calls work on a logical 640 × 480 surface with 16 colors. The IDE displays it, and `--text-panel` makes it available to automated runs. Coordinates start at `(0, 0)` in the upper left, with `x` increasing to the right and `y` down. [VGA how-to](../howtos/flipper-vga.en.md) · [Text panel protocol](../textbildschirm.en.md#flipper-graphics)

## Initialization and palette

| Call | Result and effect |
| --- | --- |
| `FLIP_INIT([nNumericBuffer [, nCharacterBuffer]])` | Initializes Flipper. Returns `4` on the first call and `-2` on subsequent calls. The optional buffer arguments have no effect on the host. |
| `GRAPHMODE(4)` | Returns VGA mode `18` for 640 × 480 with 16 colors. Open the graphics surface with `FSCREEN()`. Other values cause a runtime error. |
| `FSCREEN()` | Activates the graphics surface after `FLIP_INIT()`, starting with an empty image and the default palette. If the surface is already active, its image and palette are preserved. Returns `NIL`. |
| `TEXTMODE()` | Returns to the text grid and returns `NIL`. |
| `RET_BIOS()` | Returns `18` in graphics mode and `3` in text mode. |
| `SET_VGAPAL(nIndex, nRed, nGreen, nBlue)` | Sets the color at index 0–15. The three VGA components each range from 0 to 63. The host scales them to eight bits per RGB channel. Returns `NIL`. |

`SET_VGAPAL()` is an additional call from the Macapi compatibility profile. Clipper's `SET VIDEOMODE TO 18` provides a separate graphics mode that displays text. Use `FSCREEN()` for the Flipper profile.

## Pixels, rectangles, and patterns

| Call | Result and effect |
| --- | --- |
| `FPSET(nX, nY, nColor)` | Writes a pixel's color index using the low four bits of the color argument. Writes outside the image have no effect. Returns `NIL`. |
| `FPOINT(nX, nY)` | Reads the color index as a number. Returns `-1` outside the surface or when graphics mode is inactive. |
| `FBOX(nX1, nY1, nX2, nY2, nColor)` | Draws a rectangle with a border that includes the endpoints. Fills it with the selected pattern. Pixels outside the surface are clipped. Returns `NIL`. |
| `PAT_EDFILL(nPattern, aRows [, nForeground [, nBackground]])` | Defines pattern 2–10 with eight row bytes. Bit 7 is at the far left of each row. When omitted, the foreground uses the rectangle's drawing color and the background leaves zero bits transparent. Returns `NIL`. |
| `PAT_SETFIL(nPattern)` | Selects `0` for an unfilled outline, `1` for a solid fill, or a previously defined pattern number. Returns `NIL`. |

## Keyboard and mouse

| Call | Result and effect |
| --- | --- |
| `KEY_PRESS()` | Waits for an event. Returns `2` for a key press and `4` for a mouse event. A protocol run that ends its input while this call is waiting produces an error. |
| `KP_ASCII()` | Returns the ASCII code for the most recent key press when available, such as 27 for Esc. Returns `0` for a mouse event or a key without an ASCII code. |
| `MS_RESET()` | Enables the mouse, moves the internal pointer to the center, hides the cursor, and returns `3`. |
| `MS_HALT()` | Disables the mouse and cursor. Returns `NIL`. |
| `REGN_INIT(1)` | Accepts initialization with one region and returns `NIL`. Custom region boundaries and events are open. |
| `CUR_DEFINE(nHotX, nHotY, aScreenMask, aCursorMask)` | Defines a cursor with a hotspot and two arrays of 16 row masks. Bit 15 is on the left. Where the screen mask has a set bit, the existing pixel is preserved before applying the cursor mask. The cursor mask inverts the corresponding color indices with XOR 15. Returns `NIL`. |
| `MS_CURSOR(9)` | Accepts the custom cursor. Other cursor shapes are open. Returns `NIL`. |
| `MS_CURON()` | Shows the defined cursor while the mouse is enabled. Returns `NIL`. |

Other graphics modes, graphical text drivers, lines and circles, charts, PCX, CAD, menus, and printing or plotting are still open. [All registered Flipper calls](../../plypper/flipper.py)
