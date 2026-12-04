"""Clipper AChoice text menus."""

from bisect import bisect_left, bisect_right

from .numeric import NUMERIC_TYPES


AC_IDLE, AC_HITTOP, AC_HITBOTTOM, AC_EXCEPT, AC_NOITEM = range(5)
AC_ABORT, AC_SELECT, AC_GOTO, AC_REDRAW = 0, 1, 3, 4
NAVIGATION_KEYS = {3, 5, 18, 23, 24, 29, 30, 31}


def letter_selection(labels, selectable, position, code):
    if not 32 <= code <= 255:
        return position
    letter = bytes((code,)).decode("cp437").casefold()
    next_item = bisect_right(selectable, position)
    candidates = selectable[next_item:] + selectable[:next_item]
    return next((index for index in candidates if labels[index][0].casefold() == letter), position)


def achoice(screen, evaluate_macro, invoke, top, left, bottom, right, items, enabled=None,
            user_function=None, initial=None, window_row=None, *, handle_bound_key=None):
    if not isinstance(items, list) or any(type(value) not in NUMERIC_TYPES for value in (top, left, bottom, right)):
        return 0
    callback = user_function.strip().upper() if isinstance(user_function, str) else ""
    top, left = max(0, int(top)), max(0, int(left))
    bottom, right = min(screen.row_count - 1, int(bottom)), min(screen.column_count - 1, int(right))
    if top > bottom or left > right:
        return 0
    height, width = bottom - top + 1, right - left + 1

    def read_items():
        labels, allowed = [], []
        for index, item in enumerate(items):
            if not isinstance(item, str) or not item:
                break
            labels.append(item[:width].ljust(width))
            flag = enabled[index] if isinstance(enabled, list) and index < len(enabled) else enabled
            if isinstance(flag, str):
                flag = evaluate_macro(flag) if flag.strip() else True
            if flag is not False:
                allowed.append(index)
        return labels, allowed, set(allowed)

    labels, selectable, selectable_set = read_items()

    def paint_row(index, first, highlighted=False):
        color = screen.standard if index in selectable_set else screen.colors[4]
        if highlighted:
            color = screen.enhanced
        screen.write(top + index - first, left, labels[index], color)

    def paint_view(first):
        for index in range(first, min(first + height, len(labels))):
            paint_row(index, first)

    def no_item():
        paint_view(0)
        if labels:
            if callback:
                invoke(callback, [AC_NOITEM, 1, 0])
        else:
            screen.cursor(top, right + 1)
        return 0

    if not selectable:
        if not callback or not labels:
            return no_item()
        cursor_style = screen.set_cursor_style(0)
        try:
            return no_item()
        finally:
            screen.set_cursor_style(cursor_style)

    first_item, last_item = selectable[0], selectable[-1]
    final_page = max(0, last_item - height + 1)
    requested = int(initial) - 1 if type(initial) in NUMERIC_TYPES else 0
    if requested in selectable_set:
        position = requested
    else:
        position = last_item if requested >= len(labels) else first_item
    requested_row = min(height - 1, max(0, int(window_row))) if type(window_row) in NUMERIC_TYPES else 0
    first = position - requested_row if position >= requested_row else position
    first = min(first, final_page if requested >= len(labels) else max(0, len(labels) - height))
    shown_first = first
    mode = None
    cursor_style = screen.set_cursor_style(0)
    try:
        paint_view(first)
        while True:
            if mode is not None:
                if shown_first != first:
                    paint_view(first)
                    shown_first = first
                screen.cursor(top + position - first, left)
                action = invoke(callback, [mode, position + 1, position - first])
                action = int(action) if type(action) in NUMERIC_TYPES else AC_ABORT
                mode = None
                if action == AC_ABORT:
                    return 0
                if action == AC_SELECT:
                    return position + 1
                if action == AC_GOTO:
                    previous = position
                    position = letter_selection(labels, selectable, position, screen.last_key)
                    first = max(0, min(first, position), position - height + 1)
                    if position != previous and not screen.injected_keys:
                        mode = AC_IDLE
                elif action == AC_REDRAW:
                    labels, selectable, selectable_set = read_items()
                    if not selectable:
                        return no_item()
                    first_item, last_item = selectable[0], selectable[-1]
                    final_page = max(0, last_item - height + 1)
                    position = selectable[min(bisect_left(selectable, position), len(selectable) - 1)]
                    first = min(first, max(0, len(labels) - height))
                    first = max(0, min(first, position), position - height + 1)
                    paint_view(first)
                    shown_first = first
                continue

            # Clipper defers the highlight and scrolling while typeahead is queued.
            highlight = not screen.injected_keys
            if highlight:
                if shown_first != first:
                    paint_view(first)
                    shown_first = first
                paint_row(position, first, highlighted=True)
            event = next(screen.events(), None)
            # Clipper executes SET KEY with the selection still highlighted.
            if event is not None and handle_bound_key and handle_bound_key(event[1], top + position - first, left):
                continue
            if highlight:
                paint_row(position, first)
            if event is None:
                return 0
            _, code = event
            if callback:
                if code not in NAVIGATION_KEYS:
                    mode = AC_EXCEPT
                    continue
            else:
                if code in (4, 19, 27):
                    return 0
                if code == 13:
                    return position + 1

            previous = position
            force_position = False
            if code == 24:
                position = selectable[min(bisect_right(selectable, position), len(selectable) - 1)]
                force_position = position == previous
            elif code == 5:
                position = selectable[max(0, bisect_left(selectable, position) - 1)]
                force_position = position == previous
            elif code in (1, 6, 30, 31):
                position, first = (first_item, 0) if code in (1, 31) else (last_item, final_page)
            elif code in (23, 29):
                if code == 23:
                    position = selectable[max(0, bisect_left(selectable, first + height) - 1)]
                else:
                    position = selectable[min(bisect_left(selectable, first), len(selectable) - 1)]
                force_position = True
            elif code in (3, 18):
                # Consecutive pages share a row and preserve the selection's vertical offset.
                distance = height - 1
                if code == 3:
                    position = selectable[min(bisect_left(selectable, position + distance), len(selectable) - 1)]
                else:
                    position = selectable[max(0, bisect_right(selectable, position - distance) - 1)]
                first = max(0, min(final_page, position - (previous - first)))
                force_position = position == previous
            elif 32 <= code <= 255:
                position = letter_selection(labels, selectable, position, code)

            first = max(0, min(first, position))
            first = max(first, position - height + 1)
            if force_position:
                if shown_first != first:
                    paint_view(first)
                    shown_first = first
                screen.cursor(top + position - first, left)
            if callback:
                if force_position and code in (5, 18):
                    mode = AC_HITTOP
                elif force_position and code in (3, 24):
                    mode = AC_HITBOTTOM
                elif not screen.injected_keys:
                    mode = AC_IDLE
    finally:
        screen.set_cursor_style(cursor_style)
