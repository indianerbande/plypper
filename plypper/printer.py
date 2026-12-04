"""Route Clipper's printer device to a file for the host print workflow."""

import errno
from pathlib import Path

from .storage import FilePaths


class Printer:
    def __init__(self, program_path):
        self.default = Path(program_path.stem + ".PRN")
        self.path = self.default
        self.device = "SCREEN"
        self.row = self.col = 0
        self.margin = 0
        self.handle = None
        self.append = True
        self.error = 0
        self.translation = None
        self.bios = False
        self.screen_port = 1
        self.screen_replace = None

    def select(self, value=None):
        previous = self.device
        if isinstance(value, str):
            device = value.upper()
            if device == "SCREEN":
                self.device = device
            elif device in ("PRINT", "PRINTER"):
                self.device = "PRINTER"
        return previous

    def target(self, value=None, append=False):
        previous = str(self.path)
        if isinstance(value, str):
            self.close()
            self.path = FilePaths.native(value) if value.strip() else self.default
            self.append = append or not value.strip()
            self.position(0, 0)
        return previous

    def position(self, row, col):
        self.row, self.col = max(0, int(row)), max(0, int(col))

    def put(self, row, col, text):
        row, col = max(0, row), max(0, col) + self.margin
        data = bytearray()
        if row < self.row:
            data.extend(b"\x0c")
            self.position(0, 0)
        if row > self.row:
            data.extend(b"\r\n" * (row - self.row))
            self.col = 0
        if col < self.col:
            data.extend(b"\r")
            self.col = 0
        data.extend(b" " * (col - self.col))
        data.extend(text.encode("cp437"))
        self.write(data)
        if "\x0c" in text:
            self.position(0, len(text.rpartition("\x0c")[2]))
        else:
            self.position(row, col + len(text))

    def write(self, data):
        if self.translation is not None:
            data = data.translate(self.translation)
        try:
            if self.bios and self.path == self.default:
                self.write_port(data)
            else:
                self.write_target(data)
        except OSError as exc:
            self.error = 6 if exc.errno == errno.EBADF else 5
            raise
        self.error = 0

    def write_target(self, data):
        if self.handle is None:
            self.handle = self.path.open("ab" if self.append else "wb")
        self.handle.write(data)
        self.handle.flush()

    def write_port(self, data):
        if self.path == self.default:
            self.write_target(data)
        else:
            with self.default.open("ab") as port:
                port.write(data)

    def console_line(self):
        self.write(b"\r\n" + b" " * self.margin)
        self.position(self.row + 1, self.margin)

    def console_text(self, text):
        lines = text.split("\r\n")
        for index, line in enumerate(lines):
            if index:
                self.console_line()
            if line:
                self.write(line.encode("cp437"))
                if "\x0c" in line:
                    self.position(0, len(line.rpartition("\x0c")[2]))
                else:
                    self.col += len(line)

    def eject(self):
        self.write(b"\x0c\r")
        self.position(0, 0)

    def close(self):
        if self.handle is not None:
            self.handle.close()
            self.handle = None
