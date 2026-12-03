# Text display and protocol

[Deutsch](textbildschirm.de.md)

Plypper runs Clipper programs in its Python runtime. The runtime represents the text screen as a grid of cells. Theia draws the grid on an HTML canvas in a separate Electron window. A standalone Tk window and the console use the same screen model.

## Screen model

`Terminal` manages the screen. Each cell contains a character and a VGA attribute byte. The terminal also tracks the cursor's zero-based row and column and its shape. `@ … SAY`, `GET`, `TBrowse`, `LISTBOX`, and other display functions use this model. When text windows overlap, the runtime combines the base screen and the window surfaces to produce the visible screen. [Screen model](../plypper/terminal.py)

| VGA attribute bits | Meaning |
| --- | --- |
| 0–3 | Foreground color from the 16-color palette, including intensity |
| 4–6 | Background color from the first eight palette entries |
| 7 | Blinking foreground character |

Dimensions are given as columns × rows. The default grid has 80 × 25 cells. Plypper supports 80 and 132 columns, each with 25, 43, or 50 rows. In PRG code, `SETMODE()` takes rows first, then columns. Switching to another valid grid clears the screen. Resizing the Tk or IDE window changes the cell size in pixels while preserving logical coordinates and screen contents.

## IDE display

The Theia backend starts `plypper run --project … --text-panel` as a child process. The JSON Lines protocol sends a complete screen state per line over `stdout`. The runtime receives keys over `stdin` as JSON strings and grid changes as objects such as `{"textMode":"132x50"}`. The output window translates browser events to names such as `down`, `enter`, and `backtab`. The runtime maps them to Clipper key codes and encodes individual displayable characters in CP437. [Theia backend](../ide/extension/src/node/plypper-toolchain-server.ts) · [Runtime protocol](../plypper/runner.py)

```mermaid
sequenceDiagram
    participant R as Python runtime
    participant B as Theia backend
    participant P as Text panel
    R->>B: Screen state as a JSON line
    B->>P: onScreen
    P->>P: Draw on canvas
    P->>B: notifyKey
    B->>R: Key as a JSON line
```

| Screen state field | Contents |
| --- | --- |
| `columns` | Number of columns |
| `lines` | One Unicode string per screen row |
| `attributes` | One attribute byte per cell in row-major order, encoded as Base64 |
| `palette` | 16 VGA colors as hexadecimal RGB values |
| `cursor` | Zero-based coordinates and a cursor shape, or `null` when the cursor is hidden |

`TextPanelTerminal` caps regular screen updates at 30 per second. It sends the current state immediately before waiting for a key and when the program exits. The final screen remains visible without the cursor. In the debugger, the same panel uses screen data from the `plypperScreen` DAP event. It sends key presses to the debug adapter as `plypperKey`. [TextPanelTerminal](../plypper/text_panel.py) · [Debug adapter](../plypper/debug_adapter.py) · [Theia debug frontend](../ide/extension/src/browser/plypper-debug-frontend.ts)

The output window draws each cell's background and character, then overlays the cursor. It uses the VGA palette and monospace fonts such as Consolas or DejaVu Sans Mono. When scaled up, each cell remains twice as tall as it is wide. The window toggles blinking characters on and off. **Text resolution** resizes the grid the next time the program waits for a key and preserves the cells that fit in both grids. The debugger sends the mode change as `plypperTextMode`. **Debug → Debug Project** opens the same output window. [Canvas rendering](../ide/extension/src/browser/clipper-text-panel.ts)

## Flipper graphics

`GRAPHMODE(4)` with `FSCREEN()` opens a 640 × 480 graphics surface with 16 palette colors in the IDE output window. Four other modes provide smaller color surfaces or a monochrome surface. `TEXTMODE()` returns to the text grid. [Flipper reference](referenz/flipper.md)

In graphics mode the screen state also contains a `graphics` object with `width`, `height`, `palette`, and `pixels`. `pixels` contains one palette index per pixel, encoded as Base64 in row-major order. The IDE window sends mouse events as `{"pointer":{"x":20,"y":24,"buttons":0}}` with logical graphics coordinates. The debugger uses `plypperPointer` for these events. Graphics mode is available in the IDE and through `--text-panel`.

A panel client can send a stylus sample with `{"tablet":{"x":200,"y":100,"maxX":1000,"maxY":500,"buttons":1}}`. Tablet coordinates start at the bottom left. `TAB_MODE(1,1)` selects absolute positioning across the full area.

## Output outside the IDE

| Startup command | Display and input |
| --- | --- |
| `plypper run main.ply` | The console uses ANSI escape sequences for colors and cursor movement. Plypper reads input from the native Windows console or the terminal input stream. |
| `plypper run --window main.ply` | The Tkinter window draws the cells on a Tk canvas and handles key events from the window. [`WindowTerminal`](../plypper/window.py) |

## Compatibility checks

DOSBox-X runs the original CA-Clipper program for comparison. `SAVESCREEN()` returns the selected region as a sequence of character and attribute bytes. Reference runs compare these bytes and record the cursor position, key codes, and program state. The display backend determines the actual font pixels.

```sh
python referenz/plattform.py
python referenz/programm.py --dos fall93
python referenz/fall93.py --dos
```

The first command checks against recorded results. The second rebuilds and runs case 93 with CA-Clipper and checks buffered LISTBOX navigation. The third checks individual keys in the DOS original, in the Plypper CLI, and through the text panel protocol. [Reference case 93](../referenz/dos/fall93/README.md) · [DOS reference environment](../referenz/dos/README.md)
