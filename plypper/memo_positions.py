"""Byte positions and formatted coordinates for CA-Clipper memo strings."""

from .memoedit import HARD_BREAK, SOFT_BREAK
from .numeric import NUMERIC_TYPES


def number_or(value, default):
    return int(value) if type(value) in NUMERIC_TYPES else default


def advance(column, char, tab):
    return column + (tab - column % tab if char == "\t" else 1)


def line_end(text, start, width, tab, wrap):
    offset = start
    column = 0
    word_break = None
    while offset < len(text):
        pair = text[offset:offset + 2]
        if pair == HARD_BREAK or pair == SOFT_BREAK and not wrap:
            return offset + 2
        if pair == SOFT_BREAK:
            # Retain a soft break immediately after the separator if it
            # starts within the line's raw byte window.
            if word_break == offset and offset - start < width and text[offset - 1] in " \t":
                word_break += 2
            offset += 2
            continue
        char = text[offset]
        next_column = advance(column, char, tab)
        blank = char in " \t"
        if next_column > width:
            if wrap and blank:
                end = offset + 1
                if end - start < width and text.startswith(SOFT_BREAK, end):
                    end += 2
                return end
            if wrap and word_break is not None:
                return word_break
            # A tab wider than the line must still consume one byte.
            return max(start + 1, offset)
        if wrap and blank and offset > start:
            word_break = offset + 1
        column = next_column
        offset += 1
    return offset


def line_spans(text, width, tab, wrap):
    start = 0
    while start < len(text):
        end = line_end(text, start, width, tab, wrap)
        yield start, end
        start = end


def layout_tab(tab, width):
    size = number_or(tab, 4)
    return width if size < 0 else min(width, max(2, size))


def line_position(vm, text=None, width=None, line=None, tab=None, wrap=True):
    width = number_or(width, 79)
    row = number_or(line, None)
    if not isinstance(text, str) or not text or not 1 <= width <= 254:
        return 0
    if row is None:
        return len(text)
    if row < 1:
        return 0
    for current, (start, _) in enumerate(line_spans(text, width, layout_tab(tab, width), wrap is not False), 1):
        if current == row:
            if text[start:start + 2] in (HARD_BREAK, SOFT_BREAK):
                start += 2
            return min(start + 1, len(text))
    # The original reports the final byte for the two lines past the text.
    return len(text) if row <= current + 2 else 0


def column_position(vm, text=None, width=None, line=None, column=None, tab=None, wrap=True):
    width = number_or(width, 79)
    row = number_or(line, 0)
    target = number_or(column, 0)
    if not isinstance(text, str) or not 5 <= width <= 254 or not row:
        return 1
    size = number_or(tab, 4)
    # Column lookup caps positive tabs one column before the layout limit.
    size = max(2, size % 65536) if size < 0 else min(width - 1, max(2, size))
    if row < 0:
        return len(text) + 1
    for current, (offset, _) in enumerate(line_spans(text, width, size, wrap is not False), 1):
        if row == current:
            break
    else:
        return len(text) + 1
    if text.startswith(SOFT_BREAK, offset):
        offset += 2
    # Column lookup continues past a calculated wrap but stops at a stored break.
    column = 0
    while offset < len(text):
        if text[offset:offset + 2] in (HARD_BREAK, SOFT_BREAK):
            break
        next_column = advance(column, text[offset], size)
        if 0 <= target < next_column:
            break
        column = next_column
        offset += 1
    return offset + 1


def position_coordinates(vm, text=None, width=None, position=None, tab=None, wrap=True):
    width = number_or(width, 79)
    offset = number_or(position, 0) - 1
    if not isinstance(text, str) or not 1 <= width <= 254 or not 0 <= offset <= len(text):
        return [0, 0]
    size = layout_tab(tab, width)
    row = 0
    for row, (start, end) in enumerate(line_spans(text, width, size, wrap is not False), 1):
        if offset < end:
            column = 0
            for index in range(start, offset):
                if text[index:index + 2] in (HARD_BREAK, SOFT_BREAK):
                    # Positions inside break markers include the skipped LF column.
                    column += 2
                else:
                    column = advance(column, text[index], size)
            return [row, column]
    return [row + 1, 0]
