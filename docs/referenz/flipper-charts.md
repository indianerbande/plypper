# Flipper chart formatting and curve fitting

[Deutsch](flipper-charts.de.md) · [Flipper reference](flipper.md)

## Data analysis

`POLY_FIT(column, degree, showLine)` fits a polynomial to up to 50 points of the active data range. Degrees 1 through 8 are supported. Pass 0 for `showLine` to calculate without opening a graphics screen. `RET_BCOEF(0)` returns the constant and `RET_BCOEF(i)` the coefficient of x to the power i. `RET_DF()` returns the selected degree. `RET_R2()` returns the coefficient of determination. A singular fit or a polynomial with more degrees than the data support yields zero coefficients and zero R².

```clipper
Flip_Init(6000)
InitData(2)
FOR n := 0 TO 6
   Store_Data(n, 2 + 3*n + 4*n*n)
NEXT
Poly_Fit(1, 2, 0)
? Ret_BCoef(0), Ret_BCoef(1), Ret_BCoef(2)   // 2, 3, 4
```

`POLY_PLOT(color, xMin, xMax, degree, b0, ..., bn)` plots supplied coefficients on the last axes. `SPLINE(column)` draws an interpolating curve through the series. `POLY_SEG(pixels)` and `SPLINE_SEG(pixels)` set the sampling distance. Host splines use four neighboring control points. The resulting raster and the last digits of a numerical fit can differ from DOS.

`SET_MVALUE(value)` selects the sentinel used by `SET_MISS(mode)`. Modes 1, 2 and 3 omit Y values equal to, below or above it. Mode 4 tests both coordinates for equality. Mode 0 includes all points. `SET_MSTYLE(1)` breaks a line at omitted values, while 0 connects its remaining points. Linear regression reproduces the original library's separate traversal of buffer slots when interpreting the missing-value mask. A missing value can therefore exclude a different row in a regression than on a plotted line. [DOS case 132](../../referenz/dos/fall132/README.md)

Date X coordinates are measured in days since 1 January 1900. Text X coordinates are zero-based row numbers, including a separate position for each repeated label. `STORE_VAL(row,0)` returns this numeric coordinate. A logarithmic numeric axis makes linear regression operate on the base-10 logarithm of that coordinate.

## Axes, symbols and legends

| Calls | Use |
| --- | --- |
| `SET_XLOG()`, `SET_YLOG()` | Enable base-10 logarithmic axes for positive numeric coordinates. The optional second argument of `SET_YLOG` chooses the left (1) or right (2) axis. |
| `SET_XSPACE()`, `SET_YSPACE()` | Reserve half a tick at each end of a linear scale. |
| `SET_XSKIP()`, `SET_YSKIP()`, `SET_OLAP()` | Set the label interval and choose staggered or skipped overlapping X labels. |
| `X_SCALE(text, x)`, `Y_SCALE(text, y)` | Draw a custom scale label at a data coordinate. |
| `ADD_YSCALE(x, side, low, high, increment, color [,oldValue,newValue])` | Draw another Y axis at a pixel position and change the mapping for that side. The optional pair aligns two scale values. |
| `SET_ZLINE()`, `HORZ_BAR()`, `VERT_BAR()` | Set the reference value for series bars or draw individual patterned bars in pixel coordinates. For the latter, a width of 0.25 occupies a quarter tick. |
| `SET_STYLE(column, style)`, `SAY_MARK(x,y,style,color)` | Set a series style or draw a symbol in pixels. Styles 1–6 include the plus, triangles, diamond, square and cross. Styles 7–10 fill the polygon symbols. |
| `MARK_SIZE(horizontal, vertical)` | Set symbol size divisors relative to the viewport dimensions. Pass variables by reference to read the current divisors. |
| `SET_G_FONT()`, `SET_L_FONT()`, `SET_S_FONT()` | Select font handles for the title, axis or slice labels, and scale or legend text. |
| `GRF_COLORS()` | Set frame, grid, scale, axis-title, title, legend-background and frame-background colors in that order. Pass initialized numeric variables by reference to read colors. |
| `LEGEND_SET(column,text)`, `LEGEND_SAY(x,y,orientation [,justify,align,frame,gap])` | Store labels of up to 20 characters and draw them horizontally (0) or vertically (1) at a screen position. An oversized replacement retains the previous label. |
| `FLP_RESET()` | Reset chart customization while retaining buffered data and polynomial results. Axis spacing, skip intervals, mark size and missing-line style retain their settings in the DOS profile. |

[Host raster tests](../../tests/test_flipper_charts.py) · [DOS reference case](../../referenz/dos/fall132/README.md)
