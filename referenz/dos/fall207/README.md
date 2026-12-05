# Case 207 · BASECLS · Mouse clicks and the event queue

[Deutsch](README.de.md) · [BASECLS reference](../../../docs/referenz/basecls.md)

The test replays 16 pointer steps. DOSBox-X sends them through SDL2 and the emulated DOS mouse driver to the original `BASECLS.LIB`. Plypper receives the same sequence through its text terminal pointer handler. The comparison checks the current pointer position, held buttons, the coordinates of the last event taken from the queue, and all queued event codes.

Left-button press and release produce 2 and 4. Right-button press and release produce 8 and 16. Movement and the middle button update mouse state. `MouEvent(0)` pauses queuing and `MouEvent(1)` resumes it. The original `MouStart(2)` tracks both buttons. `MouStop()` stops queuing and centers the current position.

```sh
python3 referenz/basecls_runtime.py mouse
python3 referenz/basecls_runtime.py --dos mouse
```

A fresh DOS run uses an SDL2 build of DOSBox-X, `cc`, and `sdl2-config`. The replay runs without a window. The recorded comparison requires Python and Plypper.
