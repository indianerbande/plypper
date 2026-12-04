"""Read OMF library members and their public symbols."""

from pathlib import PureWindowsPath


def records(data, *, page=1):
    offset = 0
    while offset + 3 <= len(data):
        kind = data[offset]
        end = offset + 3 + int.from_bytes(data[offset + 1:offset + 3], "little")
        if end > len(data):
            raise ValueError("Truncated OMF record")
        yield kind, offset, end
        offset = (end + page - 1) // page * page if kind == 0x8a else end
        if kind == 0xf1:
            return


def members(path):
    data = path.read_bytes()
    if data[:1] != b"\xf0":
        raise ValueError(f"{path} is not an OMF library")
    page = 3 + int.from_bytes(data[1:3], "little")
    for kind, start, end in records(data, page=page):
        if kind == 0xf1:
            return
        if kind == 0x80:
            name_size = data[start + 3]
            name = data[start + 4:start + 4 + name_size].decode("ascii")
            module = PureWindowsPath(name).stem.upper()
            module_start = start
        elif kind == 0x8a:
            yield module, data[module_start:end]
    raise ValueError(f"Missing library end record in {path}")


def read_index(data, position):
    value = data[position]
    if value & 0x80:
        return ((value & 0x7f) << 8) | data[position + 1], position + 2
    return value, position + 1


def exports(path):
    symbols = []
    for module, data in members(path):
        for kind, start, end in records(data):
            if kind not in (0x90, 0x91):
                continue
            record = data[start + 3:end - 1]
            _, pos = read_index(record, 0)
            segment, pos = read_index(record, pos)
            if not segment:
                pos += 2
            offset_size = 2 if kind == 0x90 else 4
            try:
                while pos < len(record):
                    size = record[pos]
                    name = record[pos + 1:pos + 1 + size].decode("ascii")
                    _, pos = read_index(record, pos + size + 1 + offset_size)
                    symbols.append(f"{module} {name}")
            except (IndexError, UnicodeDecodeError) as error:
                raise ValueError(f"Invalid PUBDEF in {module}") from error
    return sorted(symbols)
