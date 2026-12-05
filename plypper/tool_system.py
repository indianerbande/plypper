"""CA-Clipper Tools queries backed by the host operating system."""

import ctypes
from ctypes import wintypes
import locale
import os
from pathlib import Path
import platform
import re
from shutil import disk_usage
import sys

from .tool_fat import image_query, mapped_image
from .tool_drives import (
    FLOPPY_MEDIA, IOCTL_DISK_IS_WRITABLE, disk_errors_as_return_values, floppy_formats, inserted_floppy,
    volume_control,
)


DRIVE_LETTER = re.compile(r"[A-Za-z](?::.*)?", flags=re.DOTALL)
CAPACITY_DRIVE_LETTER = re.compile(r"[A-Za-z]:?")
FILE_READ_ONLY_VOLUME = 0x00080000
DRIVE_REMOVABLE, DRIVE_FIXED, DRIVE_REMOTE, DRIVE_RAMDISK = 2, 3, 4, 6

DOS_COUNTRIES = {
    "AT": 43, "AU": 61, "BE": 32, "BR": 55, "CA": 1, "CH": 41, "CZ": 42,
    "DE": 49, "DK": 45, "ES": 34, "FI": 358, "FR": 33, "GB": 44, "GR": 30,
    "HU": 36, "IE": 353, "IS": 354, "IT": 39, "JP": 81, "KR": 82,
    "MX": 52, "NL": 31, "NO": 47, "NZ": 64, "PL": 48, "PT": 351, "RU": 7,
    "SE": 46, "SK": 42, "TR": 90, "US": 1,
}


def drive_letter(value, *, exact=False):
    pattern = CAPACITY_DRIVE_LETTER if exact else DRIVE_LETTER
    return value[0].upper() if isinstance(value, str) and pattern.fullmatch(value) else ""


def disk_name():
    return drive_letter(Path.cwd().drive, exact=True)


def disk_path(value, *, exact=False):
    if value is None or (not exact and not isinstance(value, str)):
        current = Path.cwd()
        return Path(current.anchor) if os.name == "nt" else current
    letter = drive_letter(value, exact=exact)
    if os.name == "nt" and letter:
        return Path(letter + ":\\")
    return None


def change_disk(directories, value=None):
    letter = drive_letter(value)
    if not letter or os.name != "nt":
        return False
    if letter == disk_name():
        return True
    with disk_errors_as_return_values():
        return directories.change(letter + ":.") == 0


def disk_capacity(value=None, *, free=False, missing=0):
    if mapped_image(value) is not None:
        return image_query(value, "free" if free else "size", missing=missing)
    path = disk_path(value, exact=True)
    if path is None:
        return missing
    try:
        with disk_errors_as_return_values():
            space = disk_usage(path)
    except OSError:
        return missing
    return space.free if free else space.total


def volume_information(path):
    serial, flags = wintypes.DWORD(), wintypes.DWORD()
    with disk_errors_as_return_values():
        found = ctypes.windll.kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p(str(path)), None, 0, ctypes.byref(serial), None,
            ctypes.byref(flags), None, 0,
        )
    return (serial.value, flags.value) if found else None


def disk_ready(value=None, dos_mode=None, *, writable=False):
    if mapped_image(value) is not None:
        return image_query(value, "ready", writable=writable)
    path = disk_path(value)
    if path is None or dos_mode is False:
        return False
    if os.name == "nt":
        volume = volume_information(path)
        return volume is not None and (not writable or not volume[1] & FILE_READ_ONLY_VOLUME)
    try:
        filesystem = os.statvfs(path)
    except OSError:
        return False
    return not writable or not filesystem.f_flag & os.ST_RDONLY


def host_drive_type(path):
    if path is None:
        return 0
    if os.name != "nt":
        return DRIVE_FIXED if path.is_dir() else 0
    with disk_errors_as_return_values():
        return ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(str(path)))


def drive_type(value=None):
    if mapped_image(value) is not None:
        return image_query(value, "drive")
    kind = host_drive_type(disk_path(value))
    return {DRIVE_REMOVABLE: 2, DRIVE_FIXED: 3}.get(kind, 0)


def floppy_type(value=None):
    if mapped_image(value) is not None:
        return image_query(value, "floppy")
    path = disk_path(value)
    if path is None or host_drive_type(path) != DRIVE_REMOVABLE:
        return 0
    return max((FLOPPY_MEDIA.get(media, (0, 0))[0] for media in floppy_formats(path.drive)), default=0)


def disk_type(value=None):
    if mapped_image(value) is not None:
        return image_query(value, "media")
    path = disk_path(value)
    kind = host_drive_type(path)
    if kind == DRIVE_REMOVABLE:
        media, _ = inserted_floppy(path.drive)
        return FLOPPY_MEDIA.get(media, (0, 0))[1]
    return {DRIVE_FIXED: 248, DRIVE_RAMDISK: 254}.get(kind, 0)


def net_disk(value=None):
    return host_drive_type(disk_path(value)) == DRIVE_REMOTE


def logical_disks():
    return ctypes.windll.kernel32.GetLogicalDrives().bit_count() if os.name == "nt" else 1


def volume_serial(value=None):
    if mapped_image(value) is not None:
        return image_query(value, "serial")
    path = disk_path(value)
    if path is None:
        return -1
    if os.name != "nt":
        return 0 if disk_ready(value) else -1
    volume = volume_information(path)
    return volume[0] if volume is not None else -1


def file_handle_limit():
    if os.name == "nt":
        # The UCRT low-level descriptor table used by os.open().
        return 8192
    limit = os.sysconf("SC_OPEN_MAX")
    if limit > 0:
        return limit
    import resource

    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    return next((value for value in (soft, hard) if value >= 0), 2**31 - 1)


def get_country():
    language = locale.getlocale()[0] or ""
    region = language.split("_")[-1].upper()
    return DOS_COUNTRIES.get(region, 1)


def os_version():
    if os.name == "nt":
        version = sys.getwindowsversion()
        major, minor = version.major, version.minor
    else:
        release = platform.mac_ver()[0] or platform.release()
        version = re.match(r"(\d+)(?:\.(\d+))?", release)
        major, minor = (int(version[1]), int(version[2] or 0)) if version else (0, 0)
    return f"{major}.{minor:02d}"


def environment_text():
    return "\r\n".join(f"{name}={value}" for name, value in os.environ.items())


def get_environment(name=None):
    if not isinstance(name, str) or not name:
        return ""
    exact = os.environ.get(name)
    if exact is not None:
        return exact
    name = name.upper()
    return next((value for key, value in os.environ.items() if key.upper() == name), "")


# BIOS result codes for Win32 device errors beyond the generic unsupported status.
BIOS_DISK_ERRORS = {19: 3, 21: 0x80, 23: 0x10, 27: 4, 1117: 0x20, 1460: 0x80}


class SystemTools:
    def __init__(self):
        self.break_enabled = False
        self.verify_enabled = False
        self.disk_status = 0

    def ready(self, value=None, dos_mode=None, *, writable=False):
        if mapped_image(value) is not None:
            ready = image_query(value, "ready", writable=writable)
            if dos_mode is not True:
                self.disk_status = 0 if ready else 1
            return ready
        letter = drive_letter(value) if isinstance(value, str) else disk_name()
        if dos_mode is True or (dos_mode is not False and letter not in ("A", "B")):
            return disk_ready(value, writable=writable)
        path = disk_path(value)
        kind = host_drive_type(path)
        if dos_mode is not False and kind not in (0, 1, DRIVE_REMOVABLE):
            return disk_ready(value, writable=writable)
        if path is None and not letter:
            return False
        if kind != DRIVE_REMOVABLE:
            self.disk_status = 1
            return False
        media, error = inserted_floppy(path.drive)
        if media not in FLOPPY_MEDIA:
            self.disk_status = BIOS_DISK_ERRORS.get(error, 1)
            return False
        if writable:
            _, error = volume_control(path.drive, IOCTL_DISK_IS_WRITABLE)
        self.disk_status = BIOS_DISK_ERRORS.get(error, 1) if error else 0
        return not error

    def switch(self, name, value=None):
        previous = getattr(self, name)
        if type(value) is bool:
            setattr(self, name, value)
        return previous
