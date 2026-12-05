"""Color-pair and default-palette helpers exported by Clipper's EXTEND.LIB."""

from functools import partial

from .numeric import NUMERIC_TYPES
from .terminal import DEFAULT_COLORS, color_text


# Widget defaults for Clipper's startup palette and for a custom system palette.
# Indices into the current system palette are zero-based here.
WIDGET_PALETTES = {
    "BUTTNDEFCOLOR": ("W/N,N/W,W+/N,W+/N", (4, 1, 0, 3)),
    "CHECKDEFCOLOR": ("W/N,W+/N,W/N,W+/N", (4, 1, 0, 3)),
    "COMBODEFCOLOR": ("W/N,W+/N,W+/N,N/W,W/N,W/N,W+/N,W/N", (4, 4, 4, 1, 2, 0, 3, 0)),
    "LISTBDEFCOLOR": ("W/N,W+/N,W+/N,N/W,W/N,W/N,W+/N", (4, 4, 4, 1, 2, 0, 3)),
    "MENUDEFCOLOR": ("N/W,W/N,W+/W,W+/N,N+/W,W/N", (4, 1, 3, 1, 0, 2)),
    "RADGRDEFCOLOR": ("W/N,W/N,W+/N", (2, 0, 3)),
    "RADITDEFCOLOR": ("W/N,W+/N,W+/N,N/W,W/N,W/N,W+/N", (4, 4, 1, 1, 0, 0, 3)),
}


def color_side(vm, text=None, *_, background):
    if not isinstance(text, str):
        vm.signal_error("AT", 1108, ["/", text])
        return ""
    fore, separator, back = text.partition("/")
    if not separator:
        return ""
    return back if background else fore


def pair_span(vm, text, index, *, position_only=False):
    if type(index) not in NUMERIC_TYPES:
        vm.signal_error(">", 1075, [2, index])
        return None
    pair = max(1, int(index))
    if position_only and pair == 1:
        return 0, 0
    if not isinstance(text, str):
        vm.signal_error("SUBSTR", 1110, [text, 1])
        return None
    start = 0
    for _ in range(pair - 1):
        comma = text.find(",", start)
        if comma < 0:
            return None
        start = comma + 1
    end = text.find(",", start)
    return start, len(text) if end < 0 else end


def color_pair(vm, text=None, index=None, *_):
    span = pair_span(vm, text, index)
    return text[span[0]:span[1]] if span is not None else ""


def pair_length(vm, text=None, index=None, *_):
    span = pair_span(vm, text, index)
    return span[1] - span[0] if span is not None else 0


def pair_position(vm, text=None, index=None, *_):
    span = pair_span(vm, text, index, position_only=True)
    return span[0] + 1 if span is not None else 0


def set_color_pair(vm, text=None, index=None, replacement=None, *_):
    span = pair_span(vm, text, index)
    if span is None or not isinstance(replacement, str):
        return ""
    return text[:span[0]] + replacement + text[span[1]:]


def array_bounds(vm):
    return vm.signal_error("array access", 1132, description="Bound error", gencode=2, substitute=False)


def apply_default(vm, *arguments):
    if not arguments:
        return ""
    text, *defaults = arguments
    for index, default in enumerate(defaults, 1):
        if index > 8:
            return array_bounds(vm)
        span = pair_span(vm, text, index)
        if type(default) in NUMERIC_TYPES:
            slot = int(default) - 1
            if not 0 <= slot < 5:
                return array_bounds(vm)
            default = color_text(vm.terminal.colors[slot])
        if span is None:
            text = ""
            continue
        start, end = span
        fore, separator, back = text[start:end].partition("/")
        if separator:
            if not isinstance(default, str):
                vm.signal_error("AT", 1108, ["/", default])
                return ""
            default_fore, separator, default_back = default.partition("/")
            if not separator:
                default_fore = ""
            default = (fore or default_fore) + "/" + (back or default_back)
        if isinstance(default, str):
            text = text[:start] + default + text[end:]
        else:
            text = ""
    return text


def widget_colors(vm, text=None, *_, widget):
    startup, slots = WIDGET_PALETTES[widget]
    if tuple(vm.terminal.colors) == DEFAULT_COLORS:
        defaults = startup.split(",")
    else:
        defaults = [color_text(vm.terminal.colors[index]) for index in slots]
    return apply_default(vm, text, *defaults)


_COLOR_FUNCTIONS = {
    "APPLYDEFAULT": apply_default,
    "GETCLRBACK": partial(color_side, background=True),
    "GETCLRFORE": partial(color_side, background=False),
    "GETCLRPAIR": color_pair,
    "GETPAIRLEN": pair_length,
    "GETPAIRPOS": pair_position,
    "SETCLRPAIR": set_color_pair,
    **{widget: partial(widget_colors, widget=widget) for widget in WIDGET_PALETTES},
}

# CA-Clipper exposes ten-character linker symbols for the longer names.
EXTEND_COLOR_FUNCTIONS = {**_COLOR_FUNCTIONS, **{name[:10]: fn for name, fn in _COLOR_FUNCTIONS.items()}}
