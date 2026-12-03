"""Flipper 5.0 CAD drawing records, including grouped vector objects."""

from dataclasses import dataclass, field
from decimal import Decimal
from math import isfinite
from struct import Struct


HEADER = Struct("<HH4d2h")
LAYER = Struct("<HBBH2I")
OBJECT = Struct("<4BH4I4h")
WORD = Struct("<H")
VERTEX = Struct("<hff")
CURVE = Struct("<4f2h")
TEXT = Struct("<2fh2B3hI")
MAGIC = 0xFC19
CURVES = range(10, 18)
LINES = (1, 2, 3)


def number(value):
    if not isfinite(value):
        raise ValueError("Non-finite CAD coordinate")
    return Decimal(str(value))


@dataclass
class Shape:
    kind: int
    color: int
    fill: int
    pattern: int
    description: str
    data: list

    def anchors(self):
        if self.kind in LINES:
            return list(zip(self.data[::3], self.data[1::3]))
        return [tuple(self.data[:2])]

    def move(self, dx, dy):
        for i in range(0, len(self.data) if self.kind in LINES else 2, 3):
            self.data[i] += dx
            self.data[i + 1] += dy


@dataclass(eq=False)
class Group:
    shapes: list[Shape]
    marked: bool = False


@dataclass
class Layer:
    color: int = 0
    status: int = 1
    groups: list[Group] = field(default_factory=list)


class Reader:
    def __init__(self, data):
        self.data = memoryview(data)
        self.offset = 0

    def take(self, size):
        if size > len(self.data) - self.offset:
            raise ValueError("Truncated CAD drawing")
        start = self.offset
        self.offset += size
        return self.data[start:self.offset]

    def unpack(self, layout):
        return layout.unpack(self.take(layout.size))

    def block(self):
        return self.take(self.unpack(WORD)[0])


def read_shape(reader):
    kind, color, fill, pattern, flags, _, _, _, next_part, *_ = reader.unpack(OBJECT)
    desc = bytes(reader.block()).decode("cp437")
    payload = Reader(reader.block())
    if kind in LINES:
        if len(payload.data) % VERTEX.size or not len(payload.data):
            raise ValueError("Invalid CAD vertex array")
        data = []
        while payload.offset < len(payload.data):
            instruction, x, y = payload.unpack(VERTEX)
            data.extend((number(x), number(y), instruction))
        if data[2] != len(data) // 3:
            raise ValueError("Invalid CAD vertex count")
    elif kind in CURVES:
        x, y, rx, ry, start, extent = payload.unpack(CURVE)
        data = [number(v) for v in (x, y, rx, ry)] + [start, extent]
    elif kind == 20:
        x, y, justify, align, direction, width, height, angle, _ = payload.unpack(TEXT)
        text = bytes(payload.take(len(payload.data) - payload.offset)).decode("cp437")
        data = [number(x), number(y), justify, align, width, height, angle, direction, text]
    else:
        raise ValueError("Unknown CAD object type")
    if payload.offset != len(payload.data):
        raise ValueError("Invalid CAD object length")
    return Shape(kind, color if color != 255 else -1, fill if fill != 255 else -1, pattern, desc, data), next_part


def read_drawing(contents):
    reader = Reader(contents)
    magic, count, sx, sy, ox, oy, dx, dy = reader.unpack(HEADER)
    if magic != MAGIC or count > 15 or not sx or not sy:
        raise ValueError("Invalid CAD drawing header")
    world = tuple(number(v) for v in (sx, sy, ox, oy)) + (dx or 1, dy or 1)
    layers = {}
    for index in range(1, count + 1):
        ngroups, color, status, _, _, _ = reader.unpack(LAYER)
        layer = Layer(color, status)
        for group_index in range(ngroups):
            shapes = []
            while True:
                shape, more = read_shape(reader)
                shapes.append(shape)
                if not more:
                    break
            layer.groups.append(Group(shapes))
        layers[index] = layer
    if reader.offset != len(contents):
        raise ValueError("Unconsumed CAD drawing data")
    return world, layers


def write_shape(shape, box, marked, child, next_group, next_part):
    # The original writes real-mode pointers. Its loader rebuilds pointers,
    # using the presence of the next component to delimit a grouped object.
    flags = 4 if child else 2 if marked else 0
    record = OBJECT.pack(shape.kind, shape.color & 255, shape.fill & 255, shape.pattern & 255,
                         flags, 1, int(bool(shape.description)), int(next_group or child),
                         int(next_part), *[min(32767, max(-32768, v)) for v in box])
    desc = shape.description.encode("cp437", errors="replace")
    d = shape.data
    if shape.kind in LINES:
        payload = b"".join(VERTEX.pack(int(cmd), x, y) for x, y, cmd in zip(d[::3], d[1::3], d[2::3]))
    elif shape.kind in CURVES:
        payload = CURVE.pack(*d[:4], *map(int, d[4:6]))
    else:
        string = d[8].encode("cp437", errors="replace")
        payload = TEXT.pack(d[0], d[1], int(d[2]), int(d[3]), int(d[7]), int(d[4]),
                            int(d[5]), int(d[6]), 1) + string
    return record + WORD.pack(len(desc)) + desc + WORD.pack(len(payload)) + payload


def write_drawing(layers, world, bounds):
    count = max(layers, default=0)
    data = bytearray(HEADER.pack(MAGIC, count, *world))
    for index in range(1, count + 1):
        layer = layers.get(index, Layer(status=0))
        populated = int(bool(layer.groups))
        data.extend(LAYER.pack(len(layer.groups), layer.color & 255, layer.status, 0, populated, populated))
        for i, group in enumerate(layer.groups):
            for j, shape in enumerate(group.shapes):
                data.extend(write_shape(shape, bounds(shape), group.marked, j > 0,
                                        i + 1 < len(layer.groups), j + 1 < len(group.shapes)))
    return bytes(data)
