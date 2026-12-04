"""Read the public definitions in the 16-bit OMF DIO4CL53 archive."""

from pathlib import PureWindowsPath


def exports(path):
    data = path.read_bytes()
    if data[:1] != b"\xf0":
        raise ValueError(f"{path} is not an OMF library")
    page = 3 + int.from_bytes(data[1:3], "little")
    offset = 0
    symbols = []
    while offset + 3 <= len(data):
        kind = data[offset]
        length = int.from_bytes(data[offset + 1:offset + 3], "little")
        record = data[offset + 3:offset + length + 2]
        offset += length + 3
        if offset > len(data):
            raise ValueError(f"Truncated OMF record in {path}")
        if kind == 0xf1:
            return sorted(symbols)
        if kind == 0x80:
            module = PureWindowsPath(record[1:1 + record[0]].decode("ascii")).stem.upper()
        elif kind == 0x90:
            # DIO uses one-byte group, segment and type indices and 16-bit offsets.
            pos = 2 if record[1] else 4
            while pos < len(record):
                size = record[pos]
                name = record[pos + 1:pos + 1 + size].decode("ascii")
                symbols.append(f"{module} {name}")
                pos += size + 4
            if pos != len(record):
                raise ValueError(f"Invalid PUBDEF in {module}")
        elif kind == 0x8a:
            offset = (offset + page - 1) // page * page
    raise ValueError(f"Missing library end record in {path}")
