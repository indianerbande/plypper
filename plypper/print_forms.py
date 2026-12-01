"""Read dBASE report/label definitions used by CA-Clipper."""

from dataclasses import dataclass
from struct import unpack_from
from textwrap import wrap

from .numeric import NUMERIC_TYPES, number_text


@dataclass(frozen=True)
class LabelLayout:
    height: int
    width: int
    margin: int
    spacing: int
    gap: int
    across: int
    expressions: tuple[str, ...]

    @classmethod
    def load(cls, data):
        if len(data) != 1034:
            raise ValueError("Invalid LBL file size")
        height, width, margin, spacing, gap, across = unpack_from("<6H", data, 61)
        if not 1 <= height <= 16 or not 1 <= width <= 1024 or not 1 <= across <= 64:
            raise ValueError("Invalid LBL dimensions")
        expressions = tuple(data[start:start + 60].strip(b" \0").decode("cp437")
                            for start in range(73, 73 + height * 60, 60))
        return cls(height, width, margin, spacing, gap, across, expressions)

    def band(self, labels, *, full):
        lines = []
        for row in range(self.height):
            text = " " * self.margin + "".join(label[row].ljust(self.width) + " " * self.gap for label in labels)
            lines.append(text.rstrip() if full else text)
        if full:
            lines.extend([""] * self.spacing)
        return lines


@dataclass(frozen=True)
class ReportColumn:
    width: int
    decimals: int
    total: bool
    expression: str
    headings: tuple[str, ...]

    def format_value(self, value, display):
        if type(value) in NUMERIC_TYPES:
            return number_text(value, self.width, self.decimals)
        return display(value)


@dataclass(frozen=True)
class ReportLayout:
    width: int
    page_lines: int
    left: int
    right: int
    double_space: bool
    summary: bool
    options: int
    headings: tuple[str, ...]
    groups: tuple[tuple[str, str], ...]
    columns: tuple[ReportColumn, ...]

    @classmethod
    def load(cls, data):
        if len(data) != 1990 or data[:2] != b"\x02\0" or data[-2:] != b"\x02\0":
            raise ValueError("Invalid FRM file")
        page_title, group, subgroup, group_label, sub_label, width, lines, left, right, count = unpack_from("<10H", data, 1964)
        if not 1 <= count <= 24 or not width or not lines:
            raise ValueError("Invalid FRM dimensions")

        def expression(pointer):
            if pointer == 65535:
                return ""
            if pointer >= 55:
                raise ValueError("Invalid FRM text pointer")
            length, = unpack_from("<H", data, 4 + 2 * pointer)
            start, = unpack_from("<H", data, 114 + 2 * pointer)
            stop = start + length
            if start >= 1440 or stop > 1440:
                raise ValueError("Invalid FRM text range")
            return data[224 + start:224 + max(start, stop - 1)].partition(b"\0")[0].decode("cp437")

        columns = []
        for start in range(1676, 1676 + count * 12, 12):
            size, = unpack_from("<H", data, start)
            decimals, content, title = unpack_from("<3H", data, start + 6)
            if not 1 <= size <= 1024 or decimals >= size:
                raise ValueError("Invalid FRM column width")
            columns.append(ReportColumn(size, decimals, data[start + 5] in b"YyTt", expression(content),
                                        tuple(expression(title).split(";"))))
        groups = tuple((text, expression(title)) for key, title in ((group, group_label), (subgroup, sub_label))
                       if (text := expression(key)))
        return cls(width, lines, left, right, data[1984] in b"YyTt", data[1985] in b"YyTt", data[1987],
                   tuple(title for title in expression(page_title).split(";") if title), groups, tuple(columns))

    def header(self, page, date, heading, plain):
        width = max(1, self.width - self.left - self.right)
        lines = []
        if not plain:
            label = f"Page No.{page:6d}"
            lines.extend([label + (" " + heading.center(max(1, width - 15)) if heading else ""), date])
        lines.extend(title.center(width).rstrip() for title in self.headings)
        lines.append("")
        for n in range(max(len(column.headings) for column in self.columns)):
            lines.append(" ".join((column.headings[n] if n < len(column.headings) else "")[:column.width].ljust(column.width)
                                  for column in self.columns))
        return [" " * self.left + line for line in [*lines, "", ""]]

    def row(self, values, display):
        rows = [wrap(column.format_value(value, display).rstrip(" "), column.width, replace_whitespace=False,
                     drop_whitespace=type(value) not in NUMERIC_TYPES) or [""]
                for column, value in zip(self.columns, values)]
        for page_row in range(max(map(len, rows))):
            yield " " * self.left + " ".join((parts[page_row] if page_row < len(parts) else "").ljust(column.width)
                                              for column, parts in zip(self.columns, rows))
        if self.double_space:
            yield " " * self.left
