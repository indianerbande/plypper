# Draw a VGA pattern with Flipper

[Deutsch](flipper-vga.md)

The example draws a light border around a two-color area, sets a single pixel inside it, and displays the pixel's color index after switching back to text mode. [Source](../../beispiele/flipper/palette.prg) · [Project file](../../beispiele/flipper/plypper.project.json)

## Run it in the IDE

1. Start the [Plypper IDE](../../README.en.md#desktop-ide) and open `beispiele/flipper` as the project folder.
2. Choose **Project → Build and Run**. A 640 × 480 graphics surface with a patterned rectangle appears in **Clipper Text**. The palette assigns turquoise to index 3.
3. Click the output window and press Esc. The text grid displays `Farbindex: 12` (color index).

## Check it from the CLI

`--text-panel` streams JSON lines. The following input sends Esc when the program waits for an event. The graphics state contains the resolution, palette, and pixels. The last line describes the text display again.

```sh
python -m plypper compile --project beispiele/flipper/plypper.project.json
printf '"esc"\n' | python -m plypper run --text-panel --project beispiele/flipper/plypper.project.json
```

`FLIP_INIT()`, `GRAPHMODE(4)`, and `FSCREEN()` set up the graphics surface. `PAT_EDFILL()` defines the eight rows of a repeating 8 × 8 pattern. `PAT_SETFIL(2)` selects it for `FBOX()`. `FPSET(48, 36, 12)` sets a pixel at that position, and `FPOINT(48, 36)` reads its color index. `KEY_PRESS()` waits for an event and returns 2 for a key. `KP_ASCII()` returns code 27 for Esc.

Use `PAT_SETFIL(0)` to draw just the border and the single pixel on the next run. Programs that work directly with coordinates and colors use logical pixel coordinates independent of window size. [Flipper reference](../referenz/flipper.en.md) · [Text panel protocol](../textbildschirm.en.md#flipper-graphics)
