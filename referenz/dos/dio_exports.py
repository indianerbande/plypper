"""Read 16-bit OMF records and members from the DIO archives."""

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


def exports(path):
    symbols = []
    for module, data in members(path):
        for kind, start, end in records(data):
            if kind != 0x90:
                continue
            record = data[start + 3:end - 1]
            # DIO uses one-byte group, segment and type indices and 16-bit offsets.
            pos = 2 if record[1] else 4
            while pos < len(record):
                size = record[pos]
                name = record[pos + 1:pos + 1 + size].decode("ascii")
                symbols.append(f"{module} {name}")
                pos += size + 4
            if pos != len(record):
                raise ValueError(f"Invalid PUBDEF in {module}")
    return sorted(symbols)
