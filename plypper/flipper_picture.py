"""Read and update the planar PIC files used by Flipper's EGA and VGA modes."""

from dataclasses import dataclass
from pathlib import Path
from struct import Struct, pack_into, unpack_from

from .flipper_image import Raster, pcx_encode, pcx_image
from .storage import FilePaths, atomic_write, data_path


HEADER = Struct("<4H")
RECORD = Struct("<3H2B")
MAGIC = 0xE3A5
PLANES = {1: 1, 3: 4, 9: 1}


def picture_path(name, suffix=".PIC"):
    return data_path(FilePaths.native(name.strip()), suffix).resolve()


@dataclass
class PictureFile:
    path: Path
    kind: int
    reserved: int
    offsets: list[int]
    data: bytes

    @classmethod
    def read(cls, path):
        data = path.read_bytes()
        if len(data) < HEADER.size:
            raise ValueError("Truncated Flipper PIC header")
        magic, kind, reserved, capacity = HEADER.unpack_from(data)
        index_end = HEADER.size + 4 * capacity
        if magic != MAGIC or kind not in PLANES or index_end > len(data):
            raise ValueError("Unsupported Flipper PIC header")
        offsets = list(unpack_from(f"<{capacity}I", data, HEADER.size))
        for offset in offsets:
            if offset and not index_end <= offset <= len(data) - RECORD.size:
                raise ValueError("Invalid Flipper PIC index")
        return cls(path, kind, reserved, offsets, data)

    def commit(self, offsets, data):
        data = bytearray(data)
        HEADER.pack_into(data, 0, MAGIC, self.kind, self.reserved, len(offsets))
        pack_into(f"<{len(offsets)}I", data, HEADER.size, *offsets)
        data = bytes(data)
        atomic_write(self.path, data)
        self.offsets, self.data = offsets, data

    def occupied(self, index):
        return 1 <= index <= len(self.offsets) and bool(self.offsets[index - 1])

    def record(self, index):
        offset = self.offsets[index - 1]
        planes = PLANES[self.kind]
        row_bytes, height, width, left, right = RECORD.unpack_from(self.data, offset)
        end = offset + RECORD.size + row_bytes * height
        if (not 0 < width <= 4096 or not 0 < height <= 4096 or row_bytes % planes
                or left > 7 or (self.kind == 1 and left % 2)
                or row_bytes // planes * 8 != left + width * (2 if self.kind == 1 else 1) + right
                or end > len(self.data)):
            raise ValueError("Invalid Flipper PIC raster")
        return self.data[offset:end]

    def image(self, index):
        record = self.record(index)
        row_bytes, height, width, left, _ = RECORD.unpack_from(record)
        planes = PLANES[self.kind]
        stride = row_bytes // planes
        pixels = bytearray()
        for row in range(height):
            start = RECORD.size + row * row_bytes
            if self.kind == 1:
                for column in range(left, left + width * 2, 2):
                    byte, shift = divmod(column, 8)
                    pixels.append((record[start + byte] >> (6 - shift)) & 3)
                continue
            for column in range(left, left + width):
                byte, bit = divmod(column, 8)
                pixels.append(sum(((record[start + plane * stride + byte] >> (7 - bit)) & 1) << plane
                                  for plane in range(planes)))
        return Raster(width, height, bytes(pixels))

    def store(self, index, image):
        if index == 0:
            try:
                index = self.offsets.index(0) + 1
            except ValueError:
                return 0
        if not 1 <= index <= len(self.offsets) or not 0 < image.width <= 4096 or not 0 < image.height <= 4096:
            return -1
        planes = PLANES[self.kind]
        bits = 2 if self.kind == 1 else 1
        stride = (image.width * bits + 7) // 8 + 1
        row_bytes = stride * planes
        record = bytearray(RECORD.pack(row_bytes, image.height, image.width, 0, stride * 8 - image.width * bits))
        for row in range(image.height):
            destination = bytearray(row_bytes)
            start = row * image.width
            for column, color in enumerate(image.pixels[start:start + image.width]):
                byte, bit = divmod(column * bits, 8)
                if self.kind == 1:
                    destination[byte] |= (color & 3) << (6 - bit)
                    continue
                for plane in range(planes):
                    if color & (1 << plane):
                        destination[plane * stride + byte] |= 0x80 >> bit
            record.extend(destination)
        offsets = self.offsets.copy()
        data = self.data
        if self.occupied(index) and len(record) == len(self.record(index)):
            start = offsets[index - 1]
            data = data[:start] + record + data[start + len(record):]
        else:
            offsets[index - 1] = len(data)
            data += record
        self.commit(offsets, data)
        return index

    def delete(self, index):
        if not 1 <= index <= len(self.offsets):
            return -1
        if self.occupied(index):
            offsets = self.offsets.copy()
            offsets[index - 1] = 0
            self.commit(offsets, self.data)
        return index

    def packed(self):
        data = bytearray(HEADER.size + 4 * len(self.offsets))
        offsets = []
        for i, offset in enumerate(self.offsets, 1):
            offsets.append(len(data) if offset else 0)
            if offset:
                data.extend(self.record(i))
        return offsets, data


class PictureFiles:
    def __init__(self, flipper):
        self.flipper = flipper
        self.handles = {}

    def _open(self, picture):
        handle = 1
        while handle in self.handles:
            handle += 1
        self.handles[handle] = picture
        return handle

    def create(self, name, size):
        size = int(size)
        if not 1 <= size <= 32767:
            return 0
        try:
            path = picture_path(name)
            if any(file.path == path for file in self.handles.values()):
                return 0
            kind = {1: 9, 3: 1, 15: 3}[self.flipper.screen.color_mask]
            picture = PictureFile(path, kind, 7, [0] * size, b"")
            picture.commit(picture.offsets, bytes(HEADER.size + 4 * size))
            return self._open(picture)
        except (OSError, ValueError):
            return 0

    def open(self, name):
        try:
            path = picture_path(name)
            if any(file.path == path for file in self.handles.values()):
                return 0
            return self._open(PictureFile.read(path))
        except (OSError, ValueError):
            return 0

    def close(self, handle):
        return int(self.handles.pop(handle, None) is not None)

    def size(self, handle):
        file = self.handles.get(handle)
        return len(file.offsets) if file else 0

    def kind(self, handle):
        file = self.handles.get(handle)
        return file.kind if file else 0

    def occupied(self, handle, index):
        file = self.handles.get(handle)
        return int(file is not None and file.occupied(int(index)))

    def capture(self, x1, y1, x2, y2, index, handle):
        file = self.handles.get(handle)
        image = self.flipper._capture(x1, y1, x2, y2)
        if file is None:
            return self.flipper.failure(21, 45)
        if image is None:
            return -1
        try:
            return file.store(int(index), image)
        except (OSError, ValueError):
            return -1

    def display(self, x, y, index, handle):
        file = self.handles.get(handle)
        index = int(index)
        if file is None:
            return self.flipper.failure(21, 44)
        if not 1 <= index <= len(file.offsets):
            return -1
        if file.occupied(index):
            try:
                self.flipper._blit(x, y, file.image(index), 1)
            except ValueError:
                return -1
        return index

    def delete(self, index, handle):
        file = self.handles.get(handle)
        if file is None:
            return -1
        try:
            return file.delete(int(index))
        except OSError:
            return -1

    def pack(self, name, _temporary):
        try:
            path = picture_path(name)
            if any(file.path == path for file in self.handles.values()):
                return -1
            file = PictureFile.read(path)
            file.commit(*file.packed())
        except (OSError, ValueError):
            return -1
        return 1

    def import_pcx(self, handle, index, name):
        file = self.handles.get(handle)
        if file is None:
            return 0
        try:
            with picture_path(name, ".PCX").open("rb") as stream:
                image = pcx_image(stream)
            return max(0, file.store(int(index), image))
        except (OSError, ValueError):
            return 0

    def export_pcx(self, handle, index, name, planes, width, height):
        file = self.handles.get(handle)
        index = int(index)
        if file is None or not file.occupied(index):
            return 0
        try:
            data = pcx_encode(file.image(index), int(planes), int(width), int(height), self.flipper.screen.palette)
            atomic_write(picture_path(name, ".PCX"), data)
        except (OSError, ValueError):
            return 0
        return index
