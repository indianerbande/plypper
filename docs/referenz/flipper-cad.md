# Flipper 5.0 CAD

[Deutsch](flipper-cad.de.md) · [Flipper reference](flipper.md)

Flipper keeps drawings in numbered layers. Each object has a type, colour, fill, pattern or font handle, a description and a coordinate array. Coordinates use the current viewport's world scale. Layer 0 is the clipboard. Opening a layer makes it current. A foreground colour of `-1` follows the layer colour.

```clipper
Flip_Init(6000)
FScreen()
Layer_Open(11)
Cad_Setup(17,0)
Obj_Add(3,-1,0,0,{10,9,2,20,19,1},"Diagonal",0)
Objs_Map()
Objs_Save("DRAWING.CAD")
TextMode()
```

The example creates a two-point line. The first triple contains the starting coordinates and vertex count. Each additional triple contains coordinates and a drawing instruction. Boxes, polylines, lines, circles, ovals, arcs, sectors and text use the original object type numbers. `OBJ_ARRSIZ()` gives the size of the selected object's description and coordinates. Pass a preallocated array of that size to `OBJ_ARRPNT(a)`. For a group the same sequence of fields repeats for each component.

| Operation | Calls |
| --- | --- |
| Open, select, show, inspect or close a layer | `LAYER_OPEN`, `LAYER_CURR`, `LAYER_ON`, `LAYER_NUM`, `LAYER_CNT`, `LAYER_INFO`, `LAYER_CLOS` |
| Create, select, edit, copy or delete objects | `OBJ_ADD`, `OBJ_FIND`, `OBJ_EDIT`, `OBJ_COPY`, `OBJ_DELETE`, `OBJ_TO_BUF`, `OBJ_FR_BUF` |
| Inspect the object at the pointer | `HOT_VIEW`, `OBJ_HOT`, `OBJ_HOTPNT`, `HOT_LAYER`, `HOT_NUMBER`, `HOT_SEQ`, `HOT_X`, `HOT_Y`, `HOT_MARKED`, `HOT_COLOR` |
| Draw and edit with the mouse | `CAD_SETUP`, `MS_OBJECT`, `OBJ_MOVE`, `OBJ_MOVPNT`, `MOV_TO_PNT`, `ENTER_FLAG`, `GRID_SET`, `GRID_PNT` |
| Query the last drawing | `RET_STR_X`, `RET_STR_Y`, `RET_END_X`, `RET_END_Y`, `RET_RADIUS` |
| Select and transform groups | `MARK_WIND`, `MARK_SNAP`, `MARK_COMB`, `MARK_BREAK` |
| Redraw, append a drawing or save the current drawing | `OBJS_MAP`, `OBJS_READ`, `OBJS_SAVE` |

`HOT_VIEW(n)` enables object hits in viewport `n`. The selection exposes coordinates in world units. CAD uses the mouse and keyboard events from the graphics panel. A Clipper program can define `ENTER_PNT()` to acquire exact coordinates and call `MOV_TO_PNT(x,y)` and `ENTER_FLAG(n)` from that routine. For a text object, type the label and press Enter to store it or Escape to cancel.

**DOS details.** The shipped Clipper 5 library searches layer 1 for `OBJ_FIND(n)`, including when the optional layer argument is supplied. Mouse hit numbering advances across searchable layers. A marked object reports the highlight colour. `OBJ_EDIT` applies the preceding numeric argument for the colour, fill and pattern fields in the Clipper 5 binding. A logical false leaves that field unchanged.

**Drawing files.** `OBJS_READ()` appends the stored groups to their respective layers and clears the mark on each imported group. Existing objects survive a failed read. Both save and read take the supplied filename and return 1 for success or 0 for failure. DOS writes real-mode pointers into the records. Plypper recreates the links when reading and writes their presence when saving.

Reference case 131 reads the same synthetic grouped drawing saved separately by DOS and by Plypper. Both implementations recover its curve, text, polyline, descriptions and coordinates. The host tests also cover point dragging, grid and object snapping, cancellation and truncated files. Curves, text bounds and interactive drawing on the host use the Plypper rasterizer. [Reference case 131](../../referenz/dos/fall131/README.md)
