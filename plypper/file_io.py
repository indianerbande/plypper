"""Clipper's low-level file handles and DOS error codes."""

from dataclasses import dataclass
from datetime import datetime
import errno
from fnmatch import fnmatchcase
import os
from pathlib import Path, PureWindowsPath
from secrets import randbelow, token_bytes
import re
import stat

from .dates import ClipperDate, EMPTY_DATE
from .numeric import NUMERIC_TYPES
from .storage import FilePaths, data_path
from .tool_fat import find_label, mapped_image


DOS_ERRORS = {
    errno.ENOENT: 2, errno.ENOTDIR: 3, errno.EMFILE: 4, errno.ENFILE: 4, errno.EACCES: 5,
    errno.EPERM: 5, errno.EBADF: 6, errno.ENOMEM: 8, errno.EEXIST: 5, errno.ENOSPC: 112,
}
ACCESS = {0: os.O_RDONLY, 1: os.O_WRONLY, 2: os.O_RDWR}
BINARY = getattr(os, "O_BINARY", 0)
SEARCHABLE_ATTRIBUTES = 0x02 | 0x04 | 0x10  # hidden, system, directory
DIRECTORY_ATTRIBUTES = ((1, "R"), (2, "H"), (4, "S"), (8, "V"), (16, "D"), (32, "A"))


def dos_error_code(exc, path=None):
    path = path or (Path(exc.filename) if exc.filename else None)
    code = DOS_ERRORS.get(exc.errno, 5)
    if code == 2 and path is not None and not path.parent.is_dir():
        return 3
    return code


class FileHandles:
    FIRST_USER_HANDLE = 5

    def __init__(self, report_error=None):
        self.handles = {}
        self.index_handles = {}
        self.report_error = report_error
        self._error = 0

    @property
    def error(self):
        return self._error

    @error.setter
    def error(self, code):
        self._error = code
        if code and self.report_error:
            self.report_error(code, tools=False)

    def record_error(self, exc, path=None):
        self.error = dos_error_code(exc, path)

    def create(self, name, attributes=0):
        mode = 0o444 if int(attributes) & 1 else 0o666
        return self.open_descriptor(name, os.O_RDWR | os.O_CREAT | os.O_TRUNC, mode)

    def open(self, name, mode=0):
        access = ACCESS.get(int(mode) & 3)
        if access is None:
            self.error = 12
            return -1
        return self.open_descriptor(name, access)

    def open_descriptor(self, name, flags, mode=0o666):
        path = FilePaths.native(os.fspath(name))
        try:
            if path.is_dir():
                self.error = 5
                return -1
            descriptor = os.open(path, flags | BINARY, mode)
        except OSError as exc:
            self.record_error(exc, path)
            return -1
        handle = self.FIRST_USER_HANDLE
        while handle in self.handles:
            handle += 1
        self.handles[handle] = descriptor
        self.error = 0
        return handle

    def open_index(self, area, path, *, readable):
        for handle, (owner, filename, _) in self.index_handles.items():
            if owner is area and filename == path:
                return handle
        # The CDX driver exposes a handle whose low-level reads return EOF.
        handle = self.open_descriptor(path if readable else os.devnull, os.O_RDONLY)
        if handle >= 0:
            self.index_handles[handle] = (area, path, readable)
        return handle

    def release_indexes(self, area, remaining=()):
        for handle, (owner, path, _) in tuple(self.index_handles.items()):
            if owner is area and path not in remaining:
                self.index_handles.pop(handle)
                os.close(self.handles.pop(handle))

    def descriptor(self, handle):
        descriptor = self.handles.get(handle)
        index = self.index_handles.get(handle)
        if index is None:
            return descriptor
        _, path, readable = index
        if not readable:
            return descriptor
        # An atomic index rewrite changes the inode while the DOS handle stays valid.
        if not os.path.samestat(os.fstat(descriptor), path.stat()):
            position = os.lseek(descriptor, 0, os.SEEK_CUR)
            replacement = os.open(path, os.O_RDONLY | BINARY)
            try:
                os.lseek(replacement, position, os.SEEK_SET)
            except OSError:
                os.close(replacement)
                raise
            self.handles[handle] = replacement
            os.close(descriptor)
            return replacement
        return descriptor

    def close(self, handle):
        self.index_handles.pop(handle, None)
        descriptor = self.handles.pop(handle, None)
        if descriptor is None:
            self.error = 6
            return False
        try:
            os.close(descriptor)
        except OSError as exc:
            self.record_error(exc)
            return False
        self.error = 0
        return True

    def close_all(self):
        for handle in tuple(self.handles):
            self.close(handle)

    def read(self, handle, count):
        try:
            descriptor = self.descriptor(handle)
        except OSError as exc:
            self.record_error(exc)
            return b""
        if descriptor is None:
            self.error = 6
            return b""
        try:
            data = os.read(descriptor, int(count))
        except OSError as exc:
            self.record_error(exc)
            return b""
        self.error = 0
        return data

    def read_string(self, handle, count):
        return self.read(handle, count).partition(b"\0")[0].decode("cp437")

    def write(self, handle, content, count=None):
        descriptor = self.handles.get(handle)
        if descriptor is None:
            self.error = 6
            return 0
        if handle in self.index_handles:
            self.error = 5
            return 0
        data = content.encode("cp437")
        if count is not None:
            count = int(count)
            data = data[:max(0, count)]
        try:
            if count == 0:
                os.ftruncate(descriptor, os.lseek(descriptor, 0, os.SEEK_CUR))
            size = os.write(descriptor, data)
        except OSError as exc:
            self.record_error(exc)
            return 0
        self.error = 0
        return size

    def seek(self, handle, offset, origin=0):
        try:
            descriptor = self.descriptor(handle)
        except OSError as exc:
            self.record_error(exc)
            return 0
        if descriptor is None:
            self.error = 6
            return 0
        try:
            position = os.lseek(descriptor, int(offset), int(origin))
        except OSError as exc:
            self.record_error(exc)
            return 0
        self.error = 0
        return position

    def erase(self, name):
        self.error = erase_file(name)
        return -1 if self.error else 0

    def rename(self, name, destination):
        self.error = rename_file(name, destination)
        return -1 if self.error else 0


def erase_file(name):
    path = FilePaths.native(os.fspath(name))
    try:
        path.unlink()
    except OSError as exc:
        return dos_error_code(exc, path)
    return 0


def rename_file(name, destination):
    path = data_path(name, "")
    target = data_path(destination, "")
    if target.exists():
        return 5
    try:
        path.rename(target)
    except OSError as exc:
        return dos_error_code(exc, path if not path.exists() else target)
    return 0


def file_exists(name):
    path = Path(name)
    if "*" in path.name or "?" in path.name:
        pattern = path.name.upper()
        if pattern == "*.*":
            pattern = "*"
        return path.parent.is_dir() and any(p.is_file() and fnmatchcase(p.name.upper(), pattern)
                                            for p in path.parent.iterdir())
    return data_path(path, "").is_file()


@dataclass(frozen=True)
class DirectoryEntry:
    name: str
    attributes: int
    size: int
    modified: datetime | None = None


class FileSearch:
    def __init__(self, report_error=None):
        self.report_error = report_error
        self.matches = iter(())
        self.current = DirectoryEntry("", 0, 0)
        self.bookmark = None
        self.saved = {}

    def save(self):
        if self.bookmark is None:
            self.bookmark = token_bytes(45).decode("cp437")
            self.saved[self.bookmark] = self.current, self.matches
        return self.bookmark

    def restore(self, bookmark=None):
        if isinstance(bookmark, str) and bookmark in self.saved:
            self.current, self.matches = self.saved[bookmark]
            self.bookmark = bookmark
        return ""

    def seek(self, mask=None, attributes=0, exact=False):
        if mask is not None:
            self.matches = iter(self.search(mask, int(attributes or 0), exact))
        self.current = next(self.matches, DirectoryEntry("", 0, -1))
        self.bookmark = None
        if self.report_error:
            self.report_error(0 if self.current.name else 18)
        return self.current.name

    def result(self, field, mask=None, attributes=0):
        if mask is not None:
            self.seek(mask, attributes)
        entry = self.current
        if field == "date":
            return ClipperDate.from_date(entry.modified.date()) if entry.modified else EMPTY_DATE
        if field == "time":
            if entry.modified:
                stamp = entry.modified
                return stamp.replace(second=stamp.second & ~1).strftime("%H:%M:%S")
            return "00:00:00" if entry.size == 0 else ""
        return getattr(entry, field)

    def directory(self, mask=None, attributes=None):
        mask = mask if isinstance(mask, str) and mask else "*.*"
        if any(char in mask for char in '\0"<>|'):
            return []
        requested = attributes.upper() if isinstance(attributes, str) else ""
        if "V" in requested:
            return []  # Host directories do not expose a DOS volume-label directory entry.
        flags = sum(bit for bit, letter in DIRECTORY_ATTRIBUTES if letter in requested)
        return [[
            entry.name, entry.size, ClipperDate.from_date(entry.modified.date()),
            entry.modified.replace(second=entry.modified.second & ~1).strftime("%H:%M:%S"),
            "".join(letter for bit, letter in DIRECTORY_ATTRIBUTES if entry.attributes & bit),
        ] for entry in self.search(mask, flags, False, dos_patterns=True)]

    def search(self, mask, attributes, exact, *, dos_patterns=False):
        if mapped_image(mask) is not None:
            label = find_label(mask) if attributes & 8 else None
            return [DirectoryEntry(*label)] if label and (not exact or attributes == 8) else []
        pattern = Path(mask.replace("\\", "/"))
        directory = pattern.parent
        if not directory.is_dir():
            return []
        file_mask = pattern.name.upper()
        if os.name == "nt" and file_mask.endswith(".") and file_mask not in (".", ".."):
            file_mask = file_mask[:-1]
        if file_mask == "*.*":
            file_mask = "*"
        resolved = directory.resolve()
        paths = [(path.name, path) for path in directory.iterdir()]
        if attributes & 16 and resolved.parent != resolved:
            paths[:0] = [(".", resolved), ("..", resolved.parent)]
        entries = []
        for name, path in paths:
            name = name.upper()
            match_name = name + "." if dos_patterns and file_mask.endswith(".*") and "." not in name else name
            if not fnmatchcase(match_name, file_mask):
                continue
            try:
                info = path.stat()
            except OSError:
                continue
            if stat.S_ISDIR(info.st_mode):
                flags, size = 16, 0
            elif stat.S_ISREG(info.st_mode):
                flags, size = 32, info.st_size
            else:
                continue
            flags = getattr(info, "st_file_attributes", flags) & 0x37
            if name not in (".", "..") and name.startswith("."):
                flags |= 2
            if not info.st_mode & stat.S_IWUSR:
                flags |= 1
            matches_attributes = (flags == attributes if exact
                                  else not flags & SEARCHABLE_ATTRIBUTES & ~attributes)
            if matches_attributes:
                entries.append(DirectoryEntry(name, flags, size, datetime.fromtimestamp(info.st_mtime)))
        return entries


class DirectoryTools:
    def __init__(self):
        self.start = None

    def change(self, name):
        return self.modify(name, "change")

    def make(self, name):
        return self.modify(name, "make")

    def remove(self, name):
        return self.modify(name, "remove")

    def modify(self, name, action):
        if not isinstance(name, str) or not name or "*" in name or "?" in name:
            return -3
        path = FilePaths.native(name)
        try:
            if action == "change":
                previous = Path.cwd()
                os.chdir(path)
                if self.start is None:
                    self.start = previous
            elif action == "make":
                path.mkdir()
            else:
                if path.resolve() == Path.cwd():
                    return -16
                path.rmdir()
        except OSError as error:
            return -3 if error.errno in (errno.ENOENT, errno.ENOTDIR) else -DOS_ERRORS.get(error.errno, 5)
        return 0

    def restore(self):
        if self.start is not None:
            start, self.start = self.start, None
            os.chdir(start)

    @staticmethod
    def name(drive=None):
        path = Path.cwd()
        if drive:
            if os.name != "nt" or not isinstance(drive, str) or len(drive.rstrip(":")) != 1:
                return ""
            path = Path(drive.rstrip(":") + ":.").resolve()
            if not path.is_dir():
                return ""
        return os.path.splitdrive(str(path))[1].replace("/", "\\").upper()


DOS_NAME = re.compile(r'[^\x00-\x20."/:<>\\|?*+,;=\[\]]{1,8}(?:\.[^\x00-\x20."/:<>\\|?*+,;=\[\]]{0,3})?')


def file_valid(name=None):
    if not isinstance(name, str):
        return False
    return DOS_NAME.fullmatch(name.strip().removeprefix("\\")) is not None


def set_file_datetime(name=None, day=None, clock=None):
    if not isinstance(name, str) or not name:
        return False
    if isinstance(day, str) and clock is None:
        day, clock = None, day
    now = datetime.now()
    date = now.date() if day is None else day.unwrap() if isinstance(day, ClipperDate) else None
    if date is None or not 1980 <= date.year <= 2107:
        return False
    path = data_path(name.replace("\\", "/"), "")
    try:
        time = now.time() if clock is None else datetime.strptime(clock, "%H:%M:%S").time()
        stamp = datetime.combine(date, time.replace(second=time.second & ~1, microsecond=0))
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            return False
        os.utime(path, ns=(info.st_atime_ns, int(stamp.timestamp()) * 1_000_000_000))
    except (OSError, OverflowError, TypeError, ValueError):
        return False
    return True


def set_file_attributes(name=None, attributes=None):
    if not isinstance(name, str) or not name:
        return -2
    flags = int(attributes) & 0x27 if type(attributes) in NUMERIC_TYPES else 32
    path = data_path(name.replace("\\", "/"), "")
    try:
        info = path.stat()
        if os.name == "nt":
            import ctypes
            setter = ctypes.windll.kernel32.SetFileAttributesW
            setter.argtypes = (ctypes.c_wchar_p, ctypes.c_uint32)
            if not setter(str(path), flags or 0x80):
                return -5
        else:
            if (flags & ~1) != (32 if stat.S_ISREG(info.st_mode) else 0):
                return -5
            mode = info.st_mode
            if flags & 1:
                mode &= ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH)
            else:
                mode |= stat.S_IWUSR
            path.chmod(stat.S_IMODE(mode))
    except OSError as error:
        if error.errno == errno.ENOENT and not path.parent.is_dir():
            return -3
        return -DOS_ERRORS.get(error.errno, 5)
    return 0


def copy_chunks(reader, writer, remaining):
    copied = 0
    while copied < remaining:
        chunk = reader.read(min(remaining - copied, 65536))
        if not chunk:
            break
        try:
            written = writer.write(chunk)
        except OSError as error:
            reader.seek(-len(chunk), os.SEEK_CUR)
            if error.errno != errno.ENOSPC:
                raise
            return copied, True
        copied += written
        if written < len(chunk):
            reader.seek(written - len(chunk), os.SEEK_CUR)
            return copied, True
    return copied, False


class FileCopies:
    def __init__(self, report_error=None):
        self.report_error = report_error
        self.reader = None
        self.source_info = None
        self.preserve_stamp = True
        self.protect_existing = False
        self.creation_flags = 32

    def safety(self, enabled=None):
        previous = self.protect_existing
        if type(enabled) is bool:
            self.protect_existing = enabled
        return previous

    def creation_attributes(self, flags=None):
        previous = self.creation_flags
        if type(flags) in NUMERIC_TYPES:
            self.creation_flags = int(flags) & 255
        return previous

    def set_created_attributes(self, target, *, allow_read_only):
        flags = self.creation_flags if allow_read_only else self.creation_flags & ~1
        if flags != 32:
            set_file_attributes(str(target), flags)

    def temporary_file(self, directory=None, extension=None, attributes=None):
        directory = directory if isinstance(directory, str) else ""
        extension = extension if isinstance(extension, str) else ""
        if (extension and not re.fullmatch(r"[A-Za-z0-9_$~!#%&'()@{}^-]{1,3}", extension)):
            return ""
        folder = data_path(directory.replace("\\", "/"), "")
        flags = self.creation_flags if type(attributes) not in NUMERIC_TYPES else int(attributes)
        for _ in range(100):
            name = f"{randbelow(100000000):08d}.{extension}"
            target = folder / name
            try:
                with target.open("xb"):
                    pass
            except FileExistsError:
                continue
            except OSError:
                return ""
            if flags != 32:
                set_file_attributes(str(target), flags)
            return directory.rstrip("\\/") + "\\" + name if directory else name
        return ""

    def timestamp(self, enabled=None):
        previous = self.preserve_stamp
        if type(enabled) is bool:
            self.preserve_stamp = enabled
        return previous

    def is_open(self):
        return self.reader is not None

    def close(self):
        if self.reader is None:
            return False
        reader, self.reader = self.reader, None
        self.source_info = None
        reader.close()
        return True

    def copy(self, source, destination, backup=False):
        self.close()
        if not isinstance(source, str) or not isinstance(destination, str):
            return 0
        try:
            self.reader = data_path(source.replace("\\", "/"), "").open("rb", buffering=0)
            self.source_info = os.fstat(self.reader.fileno())
            return self.copy_to(destination, keep_open=backup is True)
        except OSError as exc:
            if self.report_error:
                self.report_error(dos_error_code(exc))
            self.close()
            return 0

    def continue_to(self, destination):
        if self.reader is None or not isinstance(destination, str):
            return 0
        return self.copy_to(destination, keep_open=True)

    def copy_to(self, destination, *, keep_open):
        target = data_path(destination.replace("\\", "/"), "")
        exists = target.exists()
        info = self.source_info
        try:
            with target.open("xb" if self.protect_existing else "wb", buffering=0) as writer:
                copied, full = copy_chunks(self.reader, writer, info.st_size - self.reader.tell())
            if not exists:
                self.set_created_attributes(target, allow_read_only=False)
            if self.preserve_stamp:
                os.utime(target, ns=(info.st_atime_ns, info.st_mtime_ns))
        except OSError as exc:
            if self.report_error:
                self.report_error(dos_error_code(exc))
            if not keep_open:
                self.close()
            return 0
        if self.report_error:
            self.report_error(112 if full else 0)
        if not (full and keep_open):
            self.close()
        return copied

    def append(self, source, destination):
        if not isinstance(source, str) or not isinstance(destination, str):
            return 0
        source = data_path(source.replace("\\", "/"), "")
        target = data_path(destination.replace("\\", "/"), "")
        exists = target.exists()
        try:
            with source.open("rb", buffering=0) as reader, target.open("ab", buffering=0) as writer:
                copied, full = copy_chunks(reader, writer, os.fstat(reader.fileno()).st_size)
            if not exists:
                self.set_created_attributes(target, allow_read_only=False)
            if self.report_error:
                self.report_error(112 if full else 0)
            return 0 if full else copied
        except OSError as exc:
            if self.report_error:
                self.report_error(dos_error_code(exc))
            return 0

    def write_string(self, text, name, overwrite=False, offset=None, truncate=False):
        if not isinstance(text, str) or not isinstance(name, str):
            return 0
        target = data_path(name.replace("\\", "/"), "")
        exists = target.exists()
        edit = overwrite is True and exists
        mode = "r+b" if edit else "x+b" if self.protect_existing else "w+b"
        try:
            with target.open(mode) as stream:
                if type(offset) in NUMERIC_TYPES:
                    stream.seek(int(offset))
                elif edit:
                    stream.seek(0, os.SEEK_END)
                written = stream.write(text.encode("cp437"))
                if edit and truncate is True:
                    stream.truncate()
            if not exists:
                self.set_created_attributes(target, allow_read_only=True)
        except OSError:
            return 0
        return written


def delete_files(mask=None, _attributes=32):
    if not isinstance(mask, str) or not mask:
        return False
    pattern = Path(mask.replace("\\", "/"))
    if "*" in pattern.name or "?" in pattern.name:
        # On FAT even a zero attribute argument removes hidden and system matches.
        entries = FileSearch().search(mask, 0x02 | 0x04, False)
        paths = (data_path(pattern.with_name(entry.name), "") for entry in entries)
    else:
        paths = iter((data_path(pattern, ""),))
    deleted = False
    for path in paths:
        if not path.is_file():
            continue
        mode = None
        try:
            if os.name == "nt" and not path.is_symlink() and not path.stat().st_mode & stat.S_IWUSR:
                mode = stat.S_IMODE(path.stat().st_mode)
                path.chmod(mode | stat.S_IWUSR)
            path.unlink()
            deleted = True
        except OSError:
            if mode is not None:
                try:
                    path.chmod(mode)
                except OSError:
                    pass
    return deleted


def true_name(name=None):
    name = name if isinstance(name, str) and name else "."
    if any(char in name for char in '\0<>|"*?'):
        return ""
    drive = PureWindowsPath(name).drive
    if drive and (os.name != "nt" or not Path(drive + "\\").is_dir()):
        return ""
    if ":" in name[len(drive):]:
        return ""
    try:
        canonical = os.path.abspath(name.replace("\\", "/"))
    except OSError:
        return ""
    return canonical.upper() if os.name == "nt" else canonical


def file_check(name=None):
    if not isinstance(name, str):
        return -1
    pattern = Path(name.replace("\\", "/"))
    if "*" in pattern.name or "?" in pattern.name:
        match = FileSearch().seek(name)
        if not match:
            return -1
        pattern = pattern.with_name(match)
    path = data_path(pattern, "")
    size = checksum = 0
    try:
        with path.open("rb") as stream:
            while (chunk := stream.read(512)):
                size = (size + len(chunk)) & 0xFFFF
                # Sum overlapping little-endian words and a final repeated byte.
                part = (sum(chunk[:-1]) + 256 * sum(chunk[1:]) + 257 * chunk[-1]
                        if len(chunk) > 1 else chunk[0])
                checksum = ((checksum + part) * (size + 1)) & 0xFFFF or 1
    except OSError:
        return -1
    return (size << 16) | checksum


def move_file(source, destination):
    source = data_path(source.replace("\\", "/"), "")
    destination = data_path(destination.replace("\\", "/"), "")
    if not source.is_file():
        return -2 if source.parent.is_dir() else -3
    if destination.exists() or not destination.parent.is_dir():
        return -5
    try:
        if os.name == "nt":
            source.rename(destination)
        else:
            destination.hardlink_to(source)
            try:
                source.unlink()
            except OSError:
                destination.unlink()
                raise
    except OSError as error:
        return -17 if error.errno == errno.EXDEV else -DOS_ERRORS.get(error.errno, 5)
    return 0


def integer_to_binary(value, width):
    return (int(value) % (1 << (width * 8))).to_bytes(width, "little").decode("cp437")


def binary_to_integer(value, width, *, signed):
    raw = value.encode("cp437")[:width]
    return int.from_bytes(raw.ljust(width, b"\0"), "little", signed=signed)
