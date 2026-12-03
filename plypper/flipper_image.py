"""Indexed raster storage and the PCX layouts used by EGA/VGA graphics."""

from dataclasses import dataclass
from struct import pack_into, unpack_from


@dataclass(frozen=True)
class Raster:
    width: int
    height: int
    pixels: bytes


def pcx_header(stream):
    header = stream.read(128)
    if len(header) != 128 or header[0] != 10:
        raise ValueError("Invalid PCX header")
    return (*unpack_from("<4B6H", header), header[65], unpack_from("<H", header, 66)[0])


def pcx_image(stream):
    _, _, encoding, bits, x1, y1, x2, y2, _, _, planes, stride = pcx_header(stream)
    width, height = x2 - x1 + 1, y2 - y1 + 1
    if (encoding not in (0, 1) or bits not in (1, 2, 4) or not 1 <= planes <= 4
            or bits * planes > 4 or stride < (width * bits + 7) // 8
            or not 0 < width <= 4096 or not 0 < height <= 4096 or stride * planes > 8192):
        raise ValueError("Unsupported indexed PCX layout")
    pixels = bytearray()
    mask = (1 << bits) - 1
    for _ in range(height):
        row_size = stride * planes
        if encoding:
            row = _pcx_row(stream, row_size)
        else:
            row = stream.read(row_size)
            if len(row) != row_size:
                raise ValueError("Truncated PCX row")
        for column in range(width):
            index, shift = divmod(column * bits, 8)
            shift = 8 - bits - shift
            pixels.append(sum(((row[plane * stride + index] >> shift) & mask) << (plane * bits)
                              for plane in range(planes)))
    return Raster(width, height, bytes(pixels))


def _pcx_row(stream, size):
    row = bytearray()
    while len(row) < size:
        value = stream.read(1)
        if not value:
            raise ValueError("Truncated PCX row")
        count = 1
        if value[0] & 0xC0 == 0xC0:
            count = value[0] & 0x3F
            value = stream.read(1)
        if not count or not value or len(row) + count > size:
            raise ValueError("Invalid PCX run")
        row.extend(value * count)
    return row


def pcx_encode(image, planes, width, height, palette):
    if planes not in (1, 4) or not 1 <= width <= 65535 or not 1 <= height <= 65535:
        raise ValueError("Invalid PCX mode")
    stride = ((image.width + 15) // 16) * 2
    header = bytearray(128)
    pack_into("<4B6H", header, 0, 10, 5, 1, 1, 0, 0, image.width - 1, image.height - 1, width, height)
    header[16:64] = b"".join(bytes.fromhex(color[1:]) for color in palette)
    header[65] = planes
    pack_into("<HH", header, 66, stride, 1)
    data = header
    for row in range(image.height):
        source = image.pixels[row * image.width:(row + 1) * image.width]
        for plane in range(planes):
            packed = bytearray(stride)
            for column, color in enumerate(source):
                if color & (1 << plane):
                    packed[column // 8] |= 0x80 >> (column % 8)
            index = 0
            while index < stride:
                value = packed[index]
                count = 1
                while count < 63 and index + count < stride and packed[index + count] == value:
                    count += 1
                if count > 1 or value >= 0xC0:
                    data.append(0xC0 | count)
                data.append(value)
                index += count
    return bytes(data)


def postscript_image(image, palette, page_width, page_height, width, height, left, top):
    """Encode an image and its placement on one PostScript page."""
    colors = [bytes.fromhex(color[1:]) for color in palette]
    rgb = bytearray(3 * len(image.pixels))
    for channel in range(3):
        lookup = bytes(color[channel] for color in colors).ljust(256, b"\0")
        rgb[channel::3] = image.pixels.translate(lookup)
    lines = [
        f"<< /PageSize [{page_width:g} {page_height:g}] >> setpagedevice",
        "gsave", f"{left:g} {page_height - top - height:g} translate", f"{width:g} {height:g} scale",
        f"/scanline {3 * image.width} string def",
        f"{image.width} {image.height} 8 [{image.width} 0 0 {-image.height} 0 {image.height}]",
        "{ currentfile scanline readhexstring pop } false 3 colorimage",
    ]
    lines.extend(rgb[offset:offset + 36].hex() for offset in range(0, len(rgb), 36))
    lines.extend(("grestore", "showpage", ""))
    return "\n".join(lines).encode("ascii")


def postscript_document(pages):
    header = f"%!PS-Adobe-3.0\n%%Pages: {len(pages)}\n%%LanguageLevel: 2\n%%EndComments\n"
    body = b"".join(f"%%Page: {index} {index}\n".encode("ascii") + page
                    for index, page in enumerate(pages, 1))
    return header.encode("ascii") + body + b"%%EOF\n"
