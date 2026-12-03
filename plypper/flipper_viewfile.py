"""Temporary viewport backing storage shared by saved and hidden views."""

from dataclasses import dataclass
import os

from .storage import FilePaths


@dataclass
class DiskImage:
    offset: int
    length: int


class ViewFile:
    def __init__(self, flipper):
        self.flipper = flipper
        self.stream = None
        self.path = None
        self.free = []

    def open(self, name):
        if self.stream is not None:
            return self.flipper.failure(58, 5, 0)
        path = FilePaths.native(name.strip()).absolute()
        try:
            self.stream = path.open("x+b")
        except OSError:
            return self.flipper.failure(16, 58, 0)
        self.path = path
        return 1

    def release(self, image):
        if not isinstance(image, DiskImage):
            return
        self.free.append((image.offset, image.offset + image.length))
        merged = []
        for start, end in sorted(self.free):
            if merged and merged[-1][1] == start:
                merged[-1] = merged[-1][0], end
            else:
                merged.append((start, end))
        if merged[-1][1] == self.stream.seek(0, 2):
            self.stream.truncate(merged.pop()[0])
        self.free = merged

    def save(self, image, previous=None):
        if self.stream is None:
            return image
        if isinstance(previous, DiskImage) and previous.length == len(image):
            offset = previous.offset
        else:
            offset = self.stream.seek(0, 2)
            for i, (start, end) in enumerate(self.free):
                if end - start >= len(image):
                    offset = start
                    self.free[i:i + 1] = [(start + len(image), end)] if end > start + len(image) else []
                    break
        self.stream.seek(offset)
        try:
            self.stream.write(image)
            self.stream.flush()
        except OSError:
            return self.flipper.failure(10, 58, image)
        return DiskImage(offset, len(image))

    def load(self, image):
        if isinstance(image, DiskImage):
            self.stream.seek(image.offset)
            data = self.stream.read(image.length)
            if len(data) != image.length:
                raise OSError("Truncated Flipper viewport backing file")
            return data
        return image

    def close(self):
        if self.stream is None:
            return self.flipper.failure(22, 43, 0)
        for view in self.flipper.views.values():
            view.hidden = self.load(view.hidden)
            view.backing = self.load(view.backing)
        self.dispose()
        return 1

    def dispose(self):
        if self.stream is None:
            return
        original = os.fstat(self.stream.fileno())
        path = self.path
        self.stream.close()
        self.stream = self.path = None
        self.free.clear()
        try:
            if os.path.samestat(path.stat(), original):
                path.unlink()
        except FileNotFoundError:
            pass
